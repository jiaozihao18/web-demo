"""
序列推荐API路由（功能1）
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from backend.services.sequence_service import SequenceService


router = APIRouter(prefix="/api/sequence", tags=["sequence"])


class RecommendRequest(BaseModel):
    history: List[str]  # parent_asin列表
    topk: int = 5


class ReasonRequest(BaseModel):
    history: List[str]  # parent_asin列表


@router.post("/recommend")
async def recommend(request: RecommendRequest, sequence_service: SequenceService):
    """生成推荐（无理由）"""
    try:
        recommendations = sequence_service.recommend(request.history, request.topk)
        return {"recommendations": recommendations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reason")
async def recommend_with_reason(request: ReasonRequest, sequence_service: SequenceService):
    """生成推荐理由"""
    try:
        result = sequence_service.recommend_with_reason(request.history)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

