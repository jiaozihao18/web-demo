"""
RecBole 序列模型推荐服务
"""
from typing import List, Dict, Optional
import torch
import numpy as np
from recbole.data.interaction import Interaction
from recbole.quick_start import load_data_and_model


class RecBoleService:
    """RecBole 序列模型推荐服务"""
    
    def __init__(self, model_file: str):
        """初始化服务，加载模型和数据"""
        # 修复 PyTorch 2.6 兼容性问题：临时修改 torch.load 的默认行为
        original_load = torch.load
        def patched_load(*args, **kwargs):
            # 如果调用时没有指定 weights_only，设置为 False
            if 'weights_only' not in kwargs:
                kwargs['weights_only'] = False
            return original_load(*args, **kwargs)
        
        # 临时替换 torch.load
        torch.load = patched_load
        
        try:
            self.config, self.model, self.dataset, self.train_data, self.valid_data, self.test_data = \
                load_data_and_model(model_file=model_file)
        finally:
            # 恢复原始的 torch.load
            torch.load = original_load
        self.model.eval()
        self.max_seq_len = self.config["MAX_ITEM_LIST_LENGTH"]
        self.device = self.config["device"]
        
        # 从模型中获取字段名
        self.item_seq_field = self.model.ITEM_SEQ  # 例如: "item_id_list"
        self.item_seq_len_field = self.model.ITEM_SEQ_LEN  # 例如: "item_length"
        self.iid_field = self.dataset.iid_field  # item_id字段名
    
    def _convert_to_internal_ids(self, item_id_list: List[str]) -> List[int]:
        """将外部item_id（parent_asin）转换为内部token ID"""
        try:
            # token2id支持列表输入，会自动批量转换
            internal_ids = self.dataset.token2id(self.iid_field, item_id_list)
            if isinstance(internal_ids, np.ndarray):
                return internal_ids.tolist()
            return internal_ids if isinstance(internal_ids, list) else [internal_ids]
        except (ValueError, TypeError):
            # 如果批量转换失败，逐个转换并过滤无效项
            internal_ids = []
            for item_id in item_id_list:
                try:
                    internal_id = self.dataset.token2id(self.iid_field, item_id)
                    internal_ids.append(internal_id)
                except ValueError:
                    continue
            return internal_ids
    
    def _convert_to_external_ids(self, internal_ids: List[int]) -> List[str]:
        """将内部token ID转换为外部item_id（parent_asin）"""
        try:
            ids_array = np.array(internal_ids)
            external_ids = self.dataset.id2token(self.iid_field, ids_array)
            if isinstance(external_ids, np.ndarray):
                return external_ids.tolist()
            return external_ids if isinstance(external_ids, list) else [external_ids]
        except (KeyError, IndexError, ValueError):
            # 如果批量转换失败，逐个转换
            external_ids = []
            for idx in internal_ids:
                try:
                    external_id = self.dataset.id2token(self.iid_field, idx)
                    external_ids.append(external_id)
                except (KeyError, IndexError):
                    continue
            return external_ids
    
    def _prepare_sequence(self, internal_ids: List[int]) -> tuple:
        """准备序列：处理长度和padding"""
        if len(internal_ids) == 0:
            return [0] * self.max_seq_len, 1
        
        if len(internal_ids) > self.max_seq_len:
            internal_ids = internal_ids[-self.max_seq_len:]
            seq_len = self.max_seq_len
        else:
            seq_len = len(internal_ids)
        
        padded_seq = [0] * self.max_seq_len
        padded_seq[:seq_len] = internal_ids
        return padded_seq, seq_len
    
    def _create_interaction(self, sequences: List[List[int]], lengths: List[int]) -> Interaction:
        """创建Interaction对象"""
        interaction_dict = {
            self.item_seq_field: torch.tensor(sequences, dtype=torch.long),
            self.item_seq_len_field: torch.tensor(lengths, dtype=torch.long)
        }
        return Interaction(interaction_dict).to(self.device)
    
    def recommend(self, history: List[str], topk: int = 5) -> List[str]:
        """
        使用序列模型生成推荐
        
        Args:
            history: parent_asin列表（外部ID）
            topk: 返回top-k个推荐
        
        Returns:
            parent_asin列表（外部ID）
        """
        # 转换为内部ID
        internal_ids = self._convert_to_internal_ids(history)
        if len(internal_ids) == 0:
            return []
        
        # 准备序列
        padded_seq, seq_len = self._prepare_sequence(internal_ids)
        interaction = self._create_interaction([padded_seq], [seq_len])
        
        # 模型预测
        with torch.no_grad():
            scores = self.model.full_sort_predict(interaction).squeeze(0)
            scores[0] = -float('inf')  # mask padding
            topk_scores, topk_indices = torch.topk(scores, min(topk, len(scores)))
        
        # 转换为外部ID
        external_indices = topk_indices.cpu().numpy().tolist()
        external_items = self._convert_to_external_ids(external_indices)
        
        return external_items
