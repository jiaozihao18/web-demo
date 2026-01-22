"""
基于用户兴趣的推荐API路由（功能3）
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from backend.services.category_service import CategoryService


router = APIRouter(prefix="/api/category", tags=["category"])


class Message(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class QueryRequest(BaseModel):
    messages: List[Message]
    new_message: Optional[str] = None
    category: Optional[str] = None


class NormalizeRequest(BaseModel):
    user_input: str
    input_type: str = "query"  # "query" | "more" | "change"


@router.get("/types")
async def get_types(category_service: CategoryService):
    """获取电影类型列表"""
    try:
        return category_service.get_types()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query")
async def query(request: QueryRequest, category_service: CategoryService):
    """发送类型查询"""
    try:
        messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]
        result = category_service.query(messages, request.new_message, request.category)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/normalize")
async def normalize_input(request: NormalizeRequest, category_service: CategoryService):
    """规范化类型输入"""
    try:
        result = category_service.normalize_category_input(request.user_input, request.input_type)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

