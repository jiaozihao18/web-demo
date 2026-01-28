"""
模型生成逻辑
"""
from transformers import GenerationConfig
import torch
from typing import List, Dict
import logging
import os
from datetime import datetime

# 系统提示词（与训练数据对齐）
# 注意：需要与 convert_sft_to_conversation.py 中的 SYSTEM_PROMPT 保持一致
SYSTEM_PROMPT = "你是一个专业的电影商品推荐助手。"

# 配置日志记录
def _setup_logger():
    """设置日志记录器"""
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    LOG_DIR = os.path.join(BASE_DIR, "logs")
    os.makedirs(LOG_DIR, exist_ok=True)
    LOG_FILE = os.path.join(LOG_DIR, f"model_io_{datetime.now().strftime('%Y%m%d')}.log")
    
    logger = logging.getLogger("model_io")
    logger.setLevel(logging.INFO)
    
    if logger.handlers:
        logger.handlers.clear()
    
    file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(
        logging.Formatter('%(asctime)s | %(name)s | %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
    )
    logger.addHandler(file_handler)
    logger.propagate = False
    return logger

logger = _setup_logger()


def _log_io(function_name: str, input_text: str, output_text: str = None):
    """记录模型输入输出"""
    logger.info("=" * 80)
    logger.info(f"FUNCTION: {function_name}")
    logger.info(f"INPUT (before tokenize):")
    logger.info(input_text)
    logger.info("-" * 80)
    if output_text is not None:
        if isinstance(output_text, list):
            for i, text in enumerate(output_text):
                logger.info(f"OUTPUT #{i+1} (after decode):")
                logger.info(text.strip())
        else:
            logger.info(f"OUTPUT (after decode):")
            logger.info(output_text.strip())
        logger.info("=" * 80)
        logger.info("")


def build_conversation_format(instruction: str) -> List[Dict[str, str]]:
    """
    构建对话格式（与训练数据对齐）
    
    单轮任务格式：
    [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": instruction},
        {"role": "assistant", "content": ""}  # 待生成
    ]
    """
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": instruction},
        {"role": "assistant", "content": ""}
    ]


def format_messages_for_model(messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """
    格式化messages，确保包含system message（与训练数据对齐）
    
    如果messages中没有system message，则在开头添加
    """
    # 检查是否已有system message
    if messages and messages[0].get("role") == "system":
        return messages
    
    # 如果没有，添加system message
    formatted = [{"role": "system", "content": SYSTEM_PROMPT}]
    formatted.extend(messages)
    return formatted


def _format_prompt_for_model(tokenizer, conversations: List[Dict[str, str]]) -> str:
    """格式化对话为模型输入格式"""
    try:
        return tokenizer.apply_chat_template(
            conversations[:-1],  # 不包括最后一个空的assistant消息
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False
        )
    except (AttributeError, TypeError):
        # 如果不支持，手动构建格式
        user_content = next((msg["content"] for msg in conversations if msg["role"] == "user"), "")
        return f"{SYSTEM_PROMPT}\n\n用户：{user_content}\n助手："


def generate_with_beam_search(
    model,
    tokenizer,
    prompt: str,
    max_new_tokens: int = 512,
    topk: int = 5,
    device: str = "cuda"
) -> List[str]:
    """
    使用beam search生成推荐（用于功能1无理由推荐）
    
    返回：semantic_id列表
    """
    # 构建对话格式
    conversations = build_conversation_format(prompt)
    formatted_prompt = _format_prompt_for_model(tokenizer, conversations)
    
    # 编码输入
    inputs = tokenizer(formatted_prompt, return_tensors="pt").to(device)
    
    # 配置生成参数
    gen_cfg = GenerationConfig(
        do_sample=False,
        temperature=None,
        top_p=None,
        top_k=None,
    )
    
    # 生成
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            num_beams=topk,
            num_return_sequences=topk,
            generation_config=gen_cfg,
            early_stopping=True,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id,
        )
    
    # 解码输出
    generated_texts = [
        tokenizer.decode(output[inputs['input_ids'].shape[1]:], skip_special_tokens=False).strip()
        for output in outputs
    ]
    
    # 记录输入输出
    _log_io("generate_with_beam_search", formatted_prompt, generated_texts)
    
    return generated_texts


def generate_with_default_params(
    model,
    tokenizer,
    prompt: str,
    max_new_tokens: int = 512,
    device: str = "cuda"
) -> str:
    """
    使用默认参数生成（用于功能1有理由推荐、功能2、功能3）
    
    返回：生成的文本
    """
    # 构建对话格式
    conversations = build_conversation_format(prompt)
    formatted_prompt = _format_prompt_for_model(tokenizer, conversations)
    
    # 编码输入
    inputs = tokenizer(formatted_prompt, return_tensors="pt").to(device)
    
    # 生成（使用默认参数）
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id,
        )
    
    # 解码输出
    generated = tokenizer.decode(
        outputs[0][inputs['input_ids'].shape[1]:],
        skip_special_tokens=False
    ).strip()
    
    # 记录输入输出
    _log_io("generate_with_default_params", formatted_prompt, generated)
    
    return generated


def generate_chat(
    model,
    tokenizer,
    messages: List[Dict[str, str]],
    max_new_tokens: int = 512,
    device: str = "cuda"
) -> str:
    """
    生成对话回复（用于功能2和功能3）
    
    messages格式：[{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}, ...]
    需要转换为对话格式（包含system message）
    """
    # 格式化messages，确保包含system message
    formatted_messages = format_messages_for_model(messages)
    
    # 使用tokenizer的apply_chat_template转换为模型输入格式
    try:
        formatted_prompt = tokenizer.apply_chat_template(
            formatted_messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False
        )
    except (AttributeError, TypeError):
        # 如果不支持apply_chat_template，手动构建格式
        role_map = {"system": "系统", "user": "用户", "assistant": "助手"}
        prompt_parts = [
            f"{role_map.get(msg.get('role', ''), '')}：{msg.get('content', '')}"
            for msg in formatted_messages
        ]
        prompt_parts.append("助手：")
        formatted_prompt = "\n".join(prompt_parts)
    
    # 编码输入
    inputs = tokenizer(formatted_prompt, return_tensors="pt").to(device)
    
    # 生成（使用默认参数）
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id,
        )
    
    # 解码输出
    generated = tokenizer.decode(
        outputs[0][inputs['input_ids'].shape[1]:],
        skip_special_tokens=False
    ).strip()
    
    # 记录输入输出
    _log_io("generate_chat", formatted_prompt, generated)
    
    return generated


def extract_sid_from_text(text: str) -> List[str]:
    """
    从文本中提取semantic_id
    
    可能的格式：
    - "<|sid_start|><|sid_237|><|sid_306|><|sid_725|><|sid_768|><|sid_end|>" (完整格式)
    - "商品12345"
    - "商品12345《电影名》"
    - 直接是"12345"
    """
    import re
    sids = []
    
    # 优先匹配完整的语义ID格式：<|sid_start|><|sid_...|>...<|sid_end|>
    # 使用非贪婪匹配，确保匹配到第一个 <|sid_end|> 就停止
    pattern_full = r'<\|sid_start\|>.*?<\|sid_end\|>'
    matches_full = re.findall(pattern_full, text, re.DOTALL)
    for match in matches_full:
        # 直接使用匹配到的完整语义ID字符串
        if match not in sids:
            sids.append(match)
    
    # 如果已经找到完整格式，直接返回
    if sids:
        return sids
    
    # 匹配"商品{数字}"格式
    pattern1 = r'商品(\d+)'
    matches1 = re.findall(pattern1, text)
    sids.extend(matches1)
    
    # 匹配独立的数字（可能是semantic_id）
    # 这里需要根据实际情况调整，避免提取到其他数字
    pattern2 = r'\b(\d{4,})\b'  # 至少4位数字
    matches2 = re.findall(pattern2, text)
    for m in matches2:
        if m not in sids:
            sids.append(m)
    
    return list(set(sids))  # 去重


def _format_item_text(item: Dict[str, str], format_style: str) -> str:
    """格式化商品文本"""
    title = item.get("title", "")
    parent_asin = item.get("parent_asin", "")
    if title and parent_asin:
        return f"{parent_asin} ({title})" if format_style == 'asin_title' else f"{title} ({parent_asin})"
    return title or parent_asin or ""


def _try_get_item(sid_to_item_func, sid_formats: List[str], format_style: str) -> str:
    """尝试从多个sid格式中获取商品信息"""
    for sid_format in sid_formats:
        item = sid_to_item_func(sid_format)
        if item:
            result = _format_item_text(item, format_style)
            if result:
                return result
    return ""


def clean_text(text: str, sid_to_title_func=None, sid_to_item_func=None, title_to_item_func=None, format_style='title_asin') -> str:
    """
    清理文本：替换semantic_id和title为统一格式，去掉特殊标记
    
    Args:
        text: 需要清理的文本
        sid_to_title_func: 可选的函数，接受sid返回title，如果为None则只清理标记
        sid_to_item_func: 可选的函数，接受sid返回item字典（包含title和parent_asin）
        title_to_item_func: 可选的函数，接受title返回item字典（包含title和parent_asin），用于处理《xxx》格式
        format_style: 显示格式，'title_asin' 表示 "title (parent_asin)"，'asin_title' 表示 "parent_asin (title)"
    
    Returns:
        清理后的文本
    """
    import re
    
    cleaned = text.replace('<|im_end|>', '').replace('<|im_end|', '')
    
    if sid_to_item_func:
        # 处理完整序列格式：<|sid_start|>...<|sid_end|>
        pattern_full = r'<\|sid_start\|>.*?<\|sid_end\|>'
        def replace_full(match):
            full_match = match.group(0)
            sid_matches = re.findall(r'<\|sid_(\d+)\|>', full_match)
            if sid_matches:
                # 尝试用单个商品ID查找
                for sid_num in sid_matches:
                    sid = f"<|sid_start|><|sid_{sid_num}|><|sid_end|>"
                    result = _try_get_item(sid_to_item_func, [sid], format_style)
                    if result:
                        return result
            # 尝试用整个序列查找
            result = _try_get_item(sid_to_item_func, [full_match], format_style)
            return result if result else full_match
        cleaned = re.sub(pattern_full, replace_full, cleaned, flags=re.DOTALL)
        
        # 匹配单个商品格式：<|sid_start|><|sid_xxx|><|sid_end|>
        pattern_single = r'<\|sid_start\|><\|sid_\d+\|><\|sid_end\|>'
        def replace_single(match):
            sid = match.group(0)
            result = _try_get_item(sid_to_item_func, [sid], format_style)
            return result if result else sid
        cleaned = re.sub(pattern_single, replace_single, cleaned)
        
        # 匹配"商品{sid}"格式
        pattern_goods = r'商品([^《\s<>]+)'
        def replace_goods(m):
            sid_str = m.group(1)
            result = _try_get_item(sid_to_item_func, [
                f"<|sid_start|><|sid_{sid_str}|><|sid_end|>",
                sid_str,
                f"商品{sid_str}"
            ], format_style)
            return result if result else m.group(0)
        cleaned = re.sub(pattern_goods, replace_goods, cleaned)
    
    elif sid_to_title_func:
        # 处理完整序列格式
        pattern_full = r'<\|sid_start\|>.*?<\|sid_end\|>'
        def replace_full(match):
            full_match = match.group(0)
            sid_matches = re.findall(r'<\|sid_(\d+)\|>', full_match)
            if sid_matches:
                for sid_num in sid_matches:
                    sid = f"<|sid_start|><|sid_{sid_num}|><|sid_end|>"
                    title = sid_to_title_func(sid)
                    if title:
                        return title
            title = sid_to_title_func(full_match)
            return title if title else full_match
        cleaned = re.sub(pattern_full, replace_full, cleaned, flags=re.DOTALL)
        
        # 匹配单个商品格式
        pattern_single = r'<\|sid_start\|><\|sid_\d+\|><\|sid_end\|>'
        def replace_single(match):
            title = sid_to_title_func(match.group(0))
            return title if title else match.group(0)
        cleaned = re.sub(pattern_single, replace_single, cleaned)
        
        # 匹配"商品{sid}"格式
        pattern_goods = r'商品([^《\s<>]+)'
        def replace_goods(m):
            sid_str = m.group(1)
            for sid_format in [
                f"<|sid_start|><|sid_{sid_str}|><|sid_end|>",
                sid_str,
                f"商品{sid_str}"
            ]:
                title = sid_to_title_func(sid_format)
                if title:
                    return title
            return m.group(0)
        cleaned = re.sub(pattern_goods, replace_goods, cleaned)
    
    # 处理《xxx》格式的title，替换为 title (parent_asin) 格式
    if title_to_item_func:
        pattern_title = r'《([^》]+)》'
        def replace_title(match):
            title = match.group(1)
            item = title_to_item_func(title)
            if item:
                result = _format_item_text(item, format_style)
                if result:
                    return result
            return match.group(0)  # 如果找不到，保持原样
        cleaned = re.sub(pattern_title, replace_title, cleaned)
    
    return cleaned.strip()


def extract_sid_and_reason(text: str) -> Dict[str, str]:
    """
    从推荐理由文本中提取semantic_id和推荐理由
    
    返回：{"sid": "...", "reason": "..."}
    """
    sids = extract_sid_from_text(text)
    sid = sids[0] if sids else ""
    
    # 尝试提取理由部分
    reason = text
    if sid:
        # 移除sid部分，保留理由
        reason = text.replace(f"商品{sid}", "").replace("《", "").replace("》", "").strip()
        # 移除常见的推荐格式前缀
        prefixes = ["推荐：", "我推荐", "推荐商品：", "为您推荐：", "根据您的浏览历史，我推荐"]
        for prefix in prefixes:
            if reason.startswith(prefix):
                reason = reason[len(prefix):].strip()
                break
        # 移除"理由："、"原因："等前缀
        reason_prefixes = ["理由：", "原因：", "\n理由：", "\n原因："]
        for prefix in reason_prefixes:
            if prefix in reason:
                reason = reason.split(prefix, 1)[-1].strip()
                break
    
    return {"sid": sid, "reason": reason}


def extract_recommendations_from_response(response: str, data_service, normalize_categories_func=None) -> List[Dict]:
    """
    从助手回复中提取推荐商品（公共工具函数）
    
    Args:
        response: 助手回复文本
        data_service: 数据服务实例
        normalize_categories_func: 可选的类型规范化函数
    
    Returns:
        推荐商品列表
    """
    sids = extract_sid_from_text(response)
    recommendations = []
    for sid in sids:
        item = data_service.get_item_by_sid(sid)
        if item:
            if normalize_categories_func:
                categories = item.get("categories", [])
                item["category"] = normalize_categories_func(categories)
            recommendations.append(item)
    return recommendations

