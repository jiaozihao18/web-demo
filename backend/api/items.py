"""
商品相关API路由
"""
from fastapi import APIRouter, HTTPException
from backend.services.data_service import DataService


router = APIRouter(prefix="/api/items", tags=["items"])


@router.get("/random")
async def get_random_items(count: int = 16, data_service: DataService = None):
    """获取随机商品列表"""
    try:
        items = data_service.get_random_items(count)
        return {"items": items}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{parent_asin}")
async def get_item(parent_asin: str, data_service: DataService = None):
    """获取商品详情"""
    try:
        item = data_service.get_item_by_parent_asin(parent_asin)
        if not item:
            raise HTTPException(status_code=404, detail="商品不存在")
        return item
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

