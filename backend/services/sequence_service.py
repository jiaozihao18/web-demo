"""
序列推荐服务（功能1）
"""
from typing import List, Dict, Optional
from backend.models.model_loader import ModelLoader
from backend.models.generator import generate_with_beam_search, generate_with_default_params, extract_sid_from_text, extract_sid_and_reason, clean_text
from backend.utils.prompt_builder import build_task3_prompt, build_task5_prompt
from backend.services.data_service import DataService
from backend.services.recbole_service import RecBoleService


class SequenceService:
    """序列推荐服务"""
    
    def __init__(self, data_service: DataService, model_loader: ModelLoader, config: Dict):
        self.data_service = data_service
        self.model_loader = model_loader
        self.config = config
        self.model = model_loader.get_model()
        self.tokenizer = model_loader.get_tokenizer()
        self.device = config["model"]["device"]
        self.max_new_tokens = config["model"]["max_new_tokens"]
        
        # 初始化 RecBole 序列模型服务（如果配置了）
        self.recbole_service = None
        if config.get("recbole") and config["recbole"].get("model_file"):
            try:
                self.recbole_service = RecBoleService(config["recbole"]["model_file"])
                print("RecBole 序列模型加载成功")
            except Exception as e:
                print(f"RecBole 序列模型加载失败: {e}")
                self.recbole_service = None
    
    def recommend(self, history: List[str], topk: int = 5) -> List[Dict]:
        """
        生成推荐（无理由，使用beam search）
        
        history: parent_asin列表
        返回: 推荐商品列表
        """
        # 转换为semantic_id
        sid_history = self.data_service.convert_parent_asin_list_to_sid_list(history)
        if not sid_history:
            return []
        
        # 构建prompt
        prompt = build_task3_prompt(sid_history)
        
        # 生成推荐
        generated_texts = generate_with_beam_search(
            self.model,
            self.tokenizer,
            prompt,
            max_new_tokens=self.max_new_tokens,
            topk=topk,
            device=self.device
        )
        
        # 提取semantic_id
        all_sids = []
        for text in generated_texts:
            sids = extract_sid_from_text(text)
            all_sids.extend(sids)
        
        # 去重并限制数量
        unique_sids = list(dict.fromkeys(all_sids))[:topk]  # 保持顺序
        
        # 转换为parent_asin并获取商品信息
        recommendations = []
        for sid in unique_sids:
            item = self.data_service.get_item_by_sid(sid)
            if item:
                recommendations.append(item)
        
        return recommendations
    
    def recommend_with_recbole(self, history: List[str], topk: int = 5) -> List[Dict]:
        """
        使用 RecBole 序列模型生成推荐
        
        history: parent_asin列表
        返回: 推荐商品列表
        """
        if self.recbole_service is None:
            return []
        
        try:
            # 使用序列模型预测
            recommended_asins = self.recbole_service.recommend(history, topk)
            
            # 获取商品信息
            recommendations = []
            for parent_asin in recommended_asins:
                item = self.data_service.get_item_by_parent_asin(parent_asin)
                if item:
                    recommendations.append(item)
            
            return recommendations
        except Exception as e:
            print(f"RecBole 推荐失败: {e}")
            return []
    
    def recommend_with_reason(self, history: List[str]) -> Dict:
        """
        生成推荐理由
        
        history: parent_asin列表
        返回: {"reason": "推荐理由文本", "recommended_item": {...}}
        """
        # 转换为semantic_id
        sid_history = self.data_service.convert_parent_asin_list_to_sid_list(history)
        if not sid_history:
            return {"reason": "", "recommended_item": None}
        
        # 构建prompt
        prompt = build_task5_prompt(sid_history)
        
        # 生成推荐理由
        generated_text = generate_with_default_params(
            self.model,
            self.tokenizer,
            prompt,
            max_new_tokens=self.max_new_tokens,
            device=self.device
        )
        
        # 提取semantic_id和推荐理由
        result = extract_sid_and_reason(generated_text)
        sid = result["sid"]
        reason = result["reason"]
        
        # 获取推荐商品信息
        recommended_item = None
        if sid:
            item = self.data_service.get_item_by_sid(sid)
            if item:
                recommended_item = item
        
        # 清理文本：替换semantic_id和title为统一格式，去掉特殊标记
        def sid_to_item(sid_str):
            return self.data_service.get_item_by_sid(sid_str)
        
        def title_to_item(title):
            return self.data_service.get_item_by_title(title)
        
        reason = clean_text(
            reason, 
            sid_to_title_func=None, 
            sid_to_item_func=sid_to_item,
            title_to_item_func=title_to_item,
            format_style='title_asin'
        )
        
        return {
            "reason": reason,
            "recommended_item": recommended_item
        }

