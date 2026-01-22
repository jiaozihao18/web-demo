"""
模型生成逻辑
"""
from transformers import GenerationConfig
import torch
from typing import List, Dict

# 系统提示词（与训练数据对齐）
# 注意：需要与 convert_sft_to_conversation.py 中的 SYSTEM_PROMPT 保持一致
SYSTEM_PROMPT = "你是一个专业的电影商品推荐助手。"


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
    
    # 使用tokenizer的apply_chat_template转换为模型输入格式
    # 如果tokenizer不支持apply_chat_template，则手动构建
    try:
        # 尝试使用apply_chat_template（适用于ChatML等格式）
        formatted_prompt = tokenizer.apply_chat_template(
            conversations[:-1],  # 不包括最后一个空的assistant消息
            tokenize=False,
            add_generation_prompt=True
        )
    except (AttributeError, TypeError):
        # 如果不支持，手动构建格式
        # 格式：system + user + assistant（待生成）
        formatted_prompt = f"{SYSTEM_PROMPT}\n\n用户：{prompt}\n助手："
    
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
    generated_texts = []
    for output in outputs:
        # 只取新生成的部分
        generated = tokenizer.decode(
            output[inputs['input_ids'].shape[1]:],
            skip_special_tokens=True
        )
        generated_texts.append(generated.strip())
    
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
    
    # 使用tokenizer的apply_chat_template转换为模型输入格式
    try:
        formatted_prompt = tokenizer.apply_chat_template(
            conversations[:-1],  # 不包括最后一个空的assistant消息
            tokenize=False,
            add_generation_prompt=True
        )
    except (AttributeError, TypeError):
        # 如果不支持，手动构建格式
        formatted_prompt = f"{SYSTEM_PROMPT}\n\n用户：{prompt}\n助手："
    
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
        skip_special_tokens=True
    )
    
    return generated.strip()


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
        # 构建完整的对话（包括历史消息和待生成的assistant回复）
        formatted_prompt = tokenizer.apply_chat_template(
            formatted_messages,
            tokenize=False,
            add_generation_prompt=True
        )
    except (AttributeError, TypeError):
        # 如果不支持apply_chat_template，手动构建格式
        prompt_parts = []
        for msg in formatted_messages:
            role = msg.get("role", "")
            content = msg.get("content", "")
            if role == "system":
                prompt_parts.append(f"系统：{content}")
            elif role == "user":
                prompt_parts.append(f"用户：{content}")
            elif role == "assistant":
                prompt_parts.append(f"助手：{content}")
        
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
        skip_special_tokens=True
    )
    
    return generated.strip()


def extract_sid_from_text(text: str) -> List[str]:
    """
    从文本中提取semantic_id
    
    可能的格式：
    - "商品12345"
    - "商品12345《电影名》"
    - 直接是"12345"
    """
    import re
    sids = []
    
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
        reason = text.replace(f"商品{sid}", "").replace(f"《", "").replace(f"》", "").strip()
        # 移除常见的推荐格式前缀
        for prefix in ["推荐：", "我推荐", "推荐商品：", "为您推荐：", "根据您的浏览历史，我推荐"]:
            if reason.startswith(prefix):
                reason = reason[len(prefix):].strip()
        # 移除"理由："、"原因："等前缀
        for prefix in ["理由：", "原因：", "\n理由：", "\n原因："]:
            if prefix in reason:
                reason = reason.split(prefix, 1)[-1].strip()
    
    return {"sid": sid, "reason": reason}

