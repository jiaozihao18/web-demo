"""
对话式推荐服务（功能2）
"""
from typing import List, Dict, Optional
from backend.models.model_loader import ModelLoader
from backend.models.generator import generate_chat, extract_sid_from_text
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
        
        history: parent_asin列表
        返回: {"messages": [...], "recommendations": [...]}
        """
        # 转换为semantic_id并获取商品信息
        items = self.data_service.get_items_by_parent_asin_list(history[:3])  # 只取前3个
        if not items:
            return {"messages": [], "recommendations": []}
        
        sids = [item["semantic_id"] for item in items]
        titles = [item["title"] for item in items]
        
        # 构建用户消息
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
        messages.append({"role": "assistant", "content": assistant_response})
        
        # 提取推荐商品
        recommendations = self._extract_recommendations_from_response(assistant_response)
        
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
        
        # 提取推荐商品
        recommendations = self._extract_recommendations_from_response(assistant_response)
        
        return {
            "response": assistant_response,
            "recommendations": recommendations
        }
    
    def _extract_recommendations_from_response(self, response: str) -> List[Dict]:
        """从助手回复中提取推荐商品"""
        # 提取semantic_id
        sids = extract_sid_from_text(response)
        
        # 获取商品信息
        recommendations = []
        for sid in sids:
            item = self.data_service.get_item_by_sid(sid)
            if item:
                # 添加类型信息
                categories = item.get("categories", [])
                item["category"] = normalize_categories(categories)
                recommendations.append(item)
        
        return recommendations
    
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
            # 基于选择的商品生成规范化输入
            items = self.data_service.get_items_by_parent_asin_list(selected_items[:3])
            if items:
                sids = [item["semantic_id"] for item in items]
                titles = [item["title"] for item in items]
                normalized = build_task8_user_history_message(sids, titles)
                return {
                    "normalized_input": normalized,
                    "template_used": "user_history_templates",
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

