"""
对话式推荐API路由（功能2）
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from backend.services.dialogue_service import DialogueService


router = APIRouter(prefix="/api/dialogue", tags=["dialogue"])


class Message(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class SendMessageRequest(BaseModel):
    messages: List[Message]
    new_message: Optional[str] = None


class InitDialogueRequest(BaseModel):
    history: List[str]  # parent_asin列表
    use_template: bool = True


class NormalizeRequest(BaseModel):
    user_input: str
    selected_items: Optional[List[str]] = None
    input_type: str = "history"  # "history" | "feedback_like" | "feedback_dislike"


@router.post("/message")
async def send_message(request: SendMessageRequest, dialogue_service: DialogueService):
    """发送消息"""
    try:
        messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]
        result = dialogue_service.send_message(messages, request.new_message)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/init")
async def init_dialogue(request: InitDialogueRequest, dialogue_service: DialogueService):
    """初始化对话"""
    try:
        result = dialogue_service.init_dialogue(request.history)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/normalize")
async def normalize_input(request: NormalizeRequest, dialogue_service: DialogueService):
    """规范化用户输入"""
    try:
        result = dialogue_service.normalize_user_input(
            request.user_input,
            request.selected_items,
            request.input_type
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

