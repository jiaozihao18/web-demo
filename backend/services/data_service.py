"""
数据服务 - 管理所有数据
"""
from typing import Dict, List, Optional
import polars as pl
from backend.utils.data_loader import (
    load_mapping_df, load_item_df, load_sequences_df,
    get_parent_asin_to_sid, get_sid_to_parent_asin,
    get_item_by_parent_asin, get_item_by_sid
)


class DataService:
    """数据服务类"""
    
    def __init__(self, config: Dict):
        self.config = config
        
        # 加载数据
        print("正在加载数据...")
        self.mapping_df = load_mapping_df(config["data"]["mapping_df_path"])
        self.item_df = load_item_df(config["data"]["item_df_path"])
        self.sequences_df = load_sequences_df(config["data"].get("sequences_df_path"))
        
        # 构建映射字典
        self.parent_asin_to_sid = get_parent_asin_to_sid(self.mapping_df)
        self.sid_to_parent_asin = get_sid_to_parent_asin(self.mapping_df)
        
        print(f"数据加载完成：{len(self.mapping_df)} 个映射，{len(self.item_df)} 个商品")
    
    def convert_parent_asin_to_sid(self, parent_asin: str) -> Optional[str]:
        """将parent_asin转换为semantic_id"""
        return self.parent_asin_to_sid.get(parent_asin)
    
    def convert_sid_to_parent_asin(self, semantic_id: str) -> Optional[str]:
        """将semantic_id转换为parent_asin"""
        return self.sid_to_parent_asin.get(semantic_id)
    
    def convert_parent_asin_list_to_sid_list(self, parent_asin_list: List[str]) -> List[str]:
        """将parent_asin列表转换为semantic_id列表"""
        sids = []
        for pa in parent_asin_list:
            sid = self.convert_parent_asin_to_sid(pa)
            if sid:
                sids.append(sid)
        return sids
    
    def convert_sid_list_to_parent_asin_list(self, sid_list: List[str]) -> List[str]:
        """将semantic_id列表转换为parent_asin列表"""
        pas = []
        for sid in sid_list:
            pa = self.convert_sid_to_parent_asin(sid)
            if pa:
                pas.append(pa)
        return pas
    
    def get_item_by_parent_asin(self, parent_asin: str) -> Optional[Dict]:
        """根据parent_asin获取商品信息"""
        return get_item_by_parent_asin(self.item_df, parent_asin)
    
    def get_item_by_sid(self, semantic_id: str) -> Optional[Dict]:
        """根据semantic_id获取商品信息"""
        return get_item_by_sid(self.item_df, semantic_id)
    
    def get_random_items(self, count: int = 16) -> List[Dict]:
        """
        获取随机商品列表（用于商品选择栏）
        
        如果提供了sequences_df，则从序列中出现的商品中随机选择（更真实）
        否则从所有商品中随机选择
        """
        if self.sequences_df is not None and len(self.sequences_df) > 0:
            # 从序列数据中提取所有出现过的semantic_id
            all_sids = set()
            for row in self.sequences_df.iter_rows(named=True):
                seq = row.get("semantic_id_sequence", [])
                if isinstance(seq, list):
                    all_sids.update(seq)
            
            # 转换为parent_asin并获取商品信息
            parent_asins = []
            for sid in list(all_sids)[:count * 2]:  # 多取一些以防有些商品不存在
                pa = self.convert_sid_to_parent_asin(sid)
                if pa:
                    parent_asins.append(pa)
            
            # 随机选择
            import random
            selected_asins = random.sample(parent_asins, min(count, len(parent_asins)))
        else:
            # 如果没有sequences_df，从所有商品中随机选择
            sampled = self.item_df.sample(n=min(count, len(self.item_df)), with_replacement=False)
            selected_asins = [row.get("parent_asin", "") for row in sampled.iter_rows(named=True)]
        
        # 获取商品详细信息
        items = []
        for parent_asin in selected_asins:
            item = self.get_item_by_parent_asin(parent_asin)
            if item:
                items.append(item)
        
        return items[:count]  # 确保返回的数量不超过请求的数量
    
    def get_items_by_sid_list(self, sid_list: List[str]) -> List[Dict]:
        """根据semantic_id列表获取商品信息列表"""
        items = []
        for sid in sid_list:
            item = self.get_item_by_sid(sid)
            if item:
                items.append(item)
        return items
    
    def get_items_by_parent_asin_list(self, parent_asin_list: List[str]) -> List[Dict]:
        """根据parent_asin列表获取商品信息列表"""
        items = []
        for pa in parent_asin_list:
            item = self.get_item_by_parent_asin(pa)
            if item:
                items.append(item)
        return items

