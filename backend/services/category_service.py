"""
基于用户兴趣的推荐服务（功能3）
"""
from typing import List, Dict, Optional
from backend.models.model_loader import ModelLoader
from backend.models.generator import generate_chat, clean_text, extract_recommendations_from_response
from backend.utils.prompt_builder import (
    build_task9_user_query_message,
    build_task9_user_more_message,
    build_task9_user_change_message,
    TYPE_DICT,
    normalize_categories
)
from backend.services.data_service import DataService


class CategoryService:
    """基于用户兴趣的推荐服务"""
    
    def __init__(self, data_service: DataService, model_loader: ModelLoader, config: Dict):
        self.data_service = data_service
        self.model_loader = model_loader
        self.config = config
        self.model = model_loader.get_model()
        self.tokenizer = model_loader.get_tokenizer()
        self.device = config["model"]["device"]
        self.max_new_tokens = config["model"]["max_new_tokens"]
    
    def get_types(self) -> Dict:
        """获取电影类型列表"""
        return {
            "types": list(TYPE_DICT.keys()),
            "type_dict": TYPE_DICT
        }
    
    def query(self, messages: List[Dict[str, str]], new_message: Optional[str] = None, category: Optional[str] = None) -> Dict:
        """
        发送类型查询
        
        messages: 历史对话消息
        new_message: 新的用户消息（可选）
        category: 类型名称（可选，用于规范化）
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
    
    def normalize_category_input(self, user_input: str, input_type: str = "query") -> Dict:
        """
        规范化类型输入
        
        input_type: "query" | "more" | "change"
        返回: {"normalized_input": "...", "matched_category": "...", "template_used": "...", "suggestions": [...]}
        """
        # 对于 "more" 类型，直接返回模板
        if input_type == "more":
            normalized = build_task9_user_more_message()
            return {
                "normalized_input": normalized,
                "matched_category": None,
                "template_used": "user_more_templates",
                "suggestions": []
            }
        
        # 对于 "change" 类型，如果 user_input 是类型名称，直接使用
        if input_type == "change" and user_input:
            # user_input 可能是类型名称
            matched_category = None
            # 先检查是否直接匹配类型名称
            if user_input in TYPE_DICT.keys():
                matched_category = user_input
            else:
                # 尝试从输入中匹配类型
                for cat_name in TYPE_DICT.keys():
                    if cat_name in user_input:
                        matched_category = cat_name
                        break
            
            if matched_category:
                normalized = build_task9_user_change_message(matched_category)
                return {
                    "normalized_input": normalized,
                    "matched_category": matched_category,
                    "template_used": "user_change_templates",
                    "suggestions": []
                }
        
        # 对于 "query" 类型，尝试匹配类型
        if input_type == "query":
            matched_category = None
            for cat_name in TYPE_DICT.keys():
                if cat_name in user_input:
                    matched_category = cat_name
                    break
            
            if matched_category:
                normalized = build_task9_user_query_message(matched_category)
                return {
                    "normalized_input": normalized,
                    "matched_category": matched_category,
                    "template_used": "user_query_templates",
                    "suggestions": []
                }
        
        # 如果无法匹配，返回建议
        suggestions = [
            "我想看动作与冒险类型的电影。",
            "请给我推荐一些喜剧类型的作品。",
            "我对科幻与奇幻类型的电影很感兴趣。"
        ]
        
        return {
            "normalized_input": user_input,
            "matched_category": None,
            "template_used": None,
            "suggestions": suggestions
        }

