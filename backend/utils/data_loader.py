"""
数据加载工具
"""
import yaml
from pathlib import Path
import polars as pl
import pandas as pd
from typing import Dict, Optional


def load_config(config_path: str = "config.yaml") -> Dict:
    """加载配置文件"""
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    return config


def load_mapping_df(path: str) -> pl.DataFrame:
    """加载mapping_df（parent_asin <-> semantic_id映射）"""
    return pl.read_parquet(path)


def load_item_df(path: str) -> pl.DataFrame:
    """加载item_df（商品详细信息）"""
    return pl.read_parquet(path)


def load_sequences_df(path: Optional[str] = None) -> Optional[pl.DataFrame]:
    """加载sequences_df（序列数据，用于随机商品）"""
    if path:
        return pl.read_parquet(path)
    return None


def get_parent_asin_to_sid(mapping_df: pl.DataFrame) -> Dict[str, str]:
    """构建parent_asin到semantic_id的映射字典"""
    return dict(zip(
        mapping_df["parent_asin"].to_list(),
        mapping_df["semantic_id"].to_list()
    ))


def get_sid_to_parent_asin(mapping_df: pl.DataFrame) -> Dict[str, str]:
    """构建semantic_id到parent_asin的映射字典"""
    return dict(zip(
        mapping_df["semantic_id"].to_list(),
        mapping_df["parent_asin"].to_list()
    ))


def get_item_by_parent_asin(item_df: pl.DataFrame, parent_asin: str) -> Optional[Dict]:
    """根据parent_asin获取商品信息"""
    result = item_df.filter(pl.col("parent_asin") == parent_asin)
    if len(result) == 0:
        return None
    
    row = result.row(0, named=True)
    return {
        "parent_asin": row.get("parent_asin", ""),
        "semantic_id": row.get("semantic_id", ""),
        "title": row.get("标题", ""),
        "categories": row.get("类型", []),
        "story": row.get("故事情节", ""),
        "image_url": row.get("图片URL", "") if "图片URL" in row else ""
    }


def get_item_by_sid(item_df: pl.DataFrame, semantic_id: str) -> Optional[Dict]:
    """根据semantic_id获取商品信息"""
    result = item_df.filter(pl.col("semantic_id") == semantic_id)
    if len(result) == 0:
        return None
    
    row = result.row(0, named=True)
    return {
        "parent_asin": row.get("parent_asin", ""),
        "semantic_id": row.get("semantic_id", ""),
        "title": row.get("标题", ""),
        "categories": row.get("类型", []),
        "story": row.get("故事情节", ""),
        "image_url": row.get("图片URL", "") if "图片URL" in row else ""
    }

