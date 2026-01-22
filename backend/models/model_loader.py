"""
模型加载和管理
"""
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
from typing import Optional


class ModelLoader:
    """模型加载器（单例模式）"""
    _instance = None
    _model = None
    _tokenizer = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelLoader, cls).__new__(cls)
        return cls._instance
    
    def load_model(self, model_name: str, device: str = "cuda"):
        """加载模型和tokenizer"""
        if self._model is None or self._tokenizer is None:
            print(f"正在加载模型: {model_name}")
            self._tokenizer = AutoTokenizer.from_pretrained(model_name)
            self._model = AutoModelForCausalLM.from_pretrained(model_name)
            self._model = self._model.to(device)
            self._model.eval()
            print("模型加载完成")
        return self._model, self._tokenizer
    
    def get_model(self):
        """获取模型"""
        if self._model is None:
            raise ValueError("模型未加载，请先调用load_model")
        return self._model
    
    def get_tokenizer(self):
        """获取tokenizer"""
        if self._tokenizer is None:
            raise ValueError("Tokenizer未加载，请先调用load_model")
        return self._tokenizer

