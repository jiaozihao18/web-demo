"""
对话式推荐服务（功能2）
"""
from typing import List, Dict, Optional
from backend.models.model_loader import ModelLoader
from backend.models.generator import generate_chat, clean_text, extract_recommendations_from_response
from backend.utils.prompt_builder import (
    build_task8_user_history_message,
    build_task8_user_feedback_like,
    build_task8_user_feedback_dislike,
    normalize_categories
)
from backend.services.data_service import DataService


class DialogueService:
    """对话式推荐服务"""
    
    def __init__(self, data_service: DataService, model_loader: ModelLoader, config: Dict):
        self.data_service = data_service
        self.model_loader = model_loader
        self.config = config
        self.model = model_loader.get_model()
        self.tokenizer = model_loader.get_tokenizer()
        self.device = config["model"]["device"]
        self.max_new_tokens = config["model"]["max_new_tokens"]
    
    def init_dialogue(self, history: List[str]) -> Dict:
        """
        初始化对话（基于历史序列）
        
        history: parent_asin列表（不限制数量）
        返回: {"messages": [...], "recommendations": [...]}
        """
        # 转换为semantic_id并获取商品信息
        items = self.data_service.get_items_by_parent_asin_list(history)  # 不限制数量
        if not items:
            return {"messages": [], "recommendations": []}
        
        # 使用所有商品构建消息（不限制数量）
        sids = [item["semantic_id"] for item in items]
        titles = [item["title"] for item in items]
        
        # 构建包含所有商品的消息（使用模板函数）
        user_message = build_task8_user_history_message(sids, titles)
        
        # 生成助手回复
        messages = [{"role": "user", "content": user_message}]
        assistant_response = generate_chat(
            self.model,
            self.tokenizer,
            messages,
            max_new_tokens=self.max_new_tokens,
            device=self.device
        )
        
        # 清理文本：替换semantic_id和title为统一格式，去掉特殊标记
        def sid_to_item(sid_str):
            return self.data_service.get_item_by_sid(sid_str)
        
        def title_to_item(title):
            return self.data_service.get_item_by_title(title)
        
        cleaned_response = clean_text(
            assistant_response, 
            sid_to_title_func=None, 
            sid_to_item_func=sid_to_item,
            title_to_item_func=title_to_item,
            format_style='title_asin'
        )
        messages.append({"role": "assistant", "content": cleaned_response})
        
        # 提取推荐商品（使用原始响应，因为提取需要sid）
        recommendations = extract_recommendations_from_response(
            assistant_response, 
            self.data_service, 
            normalize_categories
        )
        
        return {
            "messages": messages,
            "recommendations": recommendations
        }
    
    def send_message(self, messages: List[Dict[str, str]], new_message: Optional[str] = None) -> Dict:
        """
        发送消息（继续对话）
        
        messages: 历史对话消息
        new_message: 新的用户消息（可选）
        返回: {"response": "...", "recommendations": [...]}
        """
        # 如果有新消息，添加到messages
        if new_message:
            messages.append({"role": "user", "content": new_message})
        
        # 生成助手回复
        assistant_response = generate_chat(
            self.model,
            self.tokenizer,
            messages,
            max_new_tokens=self.max_new_tokens,
            device=self.device
        )
        
        # 清理文本：替换semantic_id和title为统一格式，去掉特殊标记
        # 能解析的sid就解析，能解析的title也解析，不能解析的保持原样
        def sid_to_item(sid_str):
            return self.data_service.get_item_by_sid(sid_str)
        
        def title_to_item(title):
            return self.data_service.get_item_by_title(title)
        
        # 清理和替换能解析的sid和title
        cleaned_response = clean_text(
            assistant_response, 
            sid_to_title_func=None, 
            sid_to_item_func=sid_to_item,
            title_to_item_func=title_to_item,
            format_style='title_asin'
        )
        
        # 提取推荐商品（使用原始响应，因为提取需要sid）
        recommendations = extract_recommendations_from_response(
            assistant_response, 
            self.data_service, 
            normalize_categories
        )
        
        return {
            "response": cleaned_response,
            "recommendations": recommendations
        }
    
    def normalize_user_input(
        self,
        user_input: str,
        selected_items: Optional[List[str]] = None,
        input_type: str = "history"
    ) -> Dict:
        """
        规范化用户输入
        
        input_type: "history" | "feedback_like" | "feedback_dislike"
        返回: {"normalized_input": "...", "template_used": "...", "suggestions": [...]}
        """
        if input_type == "history" and selected_items:
            # 基于选择的商品生成规范化输入（使用所有商品，不限制数量）
            items = self.data_service.get_items_by_parent_asin_list(selected_items)
            if items:
                sids = [item["semantic_id"] for item in items]
                titles = [item["title"] for item in items]
                normalized = build_task8_user_history_message(sids, titles)
                return {
                    "normalized_input": normalized,
                    "template_used": "user_history_templates",
                    "suggestions": []
                }
        elif input_type == "feedback_like":
            # 从用户输入中提取商品标题，生成喜欢反馈模板
            # 尝试从输入中提取商品标题（可能在《》中）
            import re
            title_match = re.search(r'《([^》]+)》', user_input)
            if title_match:
                title = title_match.group(1)
                normalized = build_task8_user_feedback_like(title)
                return {
                    "normalized_input": normalized,
                    "template_used": "user_feedback_like_templates",
                    "suggestions": []
                }
            else:
                # 如果没有找到标题，使用默认模板（不传title参数）
                normalized = build_task8_user_feedback_like("")
                return {
                    "normalized_input": normalized,
                    "template_used": "user_feedback_like_templates",
                    "suggestions": []
                }
        elif input_type == "feedback_dislike":
            # 从用户输入中提取商品标题，生成不喜欢反馈模板
            import re
            title_match = re.search(r'《([^》]+)》', user_input)
            if title_match:
                title = title_match.group(1)
                normalized = build_task8_user_feedback_dislike(title)
                return {
                    "normalized_input": normalized,
                    "template_used": "user_feedback_dislike_templates",
                    "suggestions": []
                }
            else:
                # 如果没有找到标题，使用默认模板（不传title参数）
                normalized = build_task8_user_feedback_dislike("")
                return {
                    "normalized_input": normalized,
                    "template_used": "user_feedback_dislike_templates",
                    "suggestions": []
                }
        
        # 如果无法自动转换，返回建议
        suggestions = [
            "我最近看了商品123《电影A》、商品456《电影B》、商品789《电影C》，能给我推荐一些类似的吗？",
            "我最近看了《电影A》《电影B》《电影C》，有什么推荐的吗？",
            "我最近看了商品123、商品456、商品789，帮我推荐一下吧。"
        ]
        
        return {
            "normalized_input": user_input,
            "template_used": None,
            "suggestions": suggestions
        }

