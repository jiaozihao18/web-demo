"""
商品相关API路由
"""
from fastapi import APIRouter, HTTPException
from backend.services.data_service import DataService


router = APIRouter(prefix="/api/items", tags=["items"])


# 这些函数将被 main.py 调用，服务实例会作为参数传递
async def get_random_items(count: int, data_service: DataService):
    """获取随机商品列表"""
    try:
        items = data_service.get_random_items(count)
        return {"items": items}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def get_item(parent_asin: str, data_service: DataService):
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

