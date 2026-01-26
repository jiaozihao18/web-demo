"""
序列推荐API路由（功能1）
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict
from backend.services.sequence_service import SequenceService
from backend.services.data_service import DataService
from backend.services.judge_service import JudgeService


router = APIRouter(prefix="/api/sequence", tags=["sequence"])


class RecommendRequest(BaseModel):
    history: List[str]  # parent_asin列表
    topk: int = 5


class ReasonRequest(BaseModel):
    history: List[str]  # parent_asin列表


class JudgeRequest(BaseModel):
    history: List[str]  # parent_asin列表
    llm4rec_item: Optional[Dict] = None  # LLM4Rec推荐的商品
    recbole_item: Optional[Dict] = None  # RecBole序列模型推荐的商品


# 这些函数将被 main.py 调用，服务实例会作为参数传递
async def recommend(request: RecommendRequest, sequence_service: SequenceService):
    """生成推荐（无理由）"""
    try:
        # LLM4Rec 推荐
        llm_recommendations = sequence_service.recommend(request.history, request.topk)
        
        # RecBole 序列模型推荐
        recbole_recommendations = sequence_service.recommend_with_recbole(request.history, request.topk)
        
        return {
            "llm_recommendations": llm_recommendations,
            "recbole_recommendations": recbole_recommendations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def recommend_with_reason(request: ReasonRequest, sequence_service: SequenceService):
    """生成推荐理由"""
    try:
        result = sequence_service.recommend_with_reason(request.history)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def get_sample_sequences(count: int = 10, data_service: DataService = None):
    """获取示例序列"""
    try:
        sequences = data_service.get_sample_sequences(count=count, min_length=3, max_length=10)
        return {"sequences": sequences}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def judge_recommendations(request: JudgeRequest, judge_service: JudgeService = None):
    """评比推荐结果"""
    if judge_service is None:
        raise HTTPException(status_code=500, detail="Judge service not initialized")
    try:
        result = judge_service.judge_recommendations(
            request.history,
            request.llm4rec_item,
            request.recbole_item
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

