"""
FastAPI主应用
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from backend.utils.data_loader import load_config
from backend.models.model_loader import ModelLoader
from backend.services.data_service import DataService
from backend.services.sequence_service import SequenceService
from backend.services.dialogue_service import DialogueService
from backend.services.category_service import CategoryService

from backend.api import sequence, dialogue, category, items


# 全局服务实例
data_service = None
sequence_service = None
dialogue_service = None
category_service = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    global data_service, sequence_service, dialogue_service, category_service
    
    # 启动时初始化
    print("正在初始化服务...")
    config = load_config("config.yaml")
    
    # 加载模型
    model_loader = ModelLoader()
    model_loader.load_model(
        config["model"]["model_name"],
        config["model"]["device"]
    )
    
    # 初始化数据服务
    data_service = DataService(config)
    
    # 初始化业务服务
    sequence_service = SequenceService(data_service, model_loader, config)
    dialogue_service = DialogueService(data_service, model_loader, config)
    category_service = CategoryService(data_service, model_loader, config)
    
    print("服务初始化完成")
    
    yield
    
    # 关闭时清理（如果需要）


app = FastAPI(
    title="商品推荐系统 Demo",
    description="基于大语言模型的商品推荐系统演示平台",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发环境允许所有来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="frontend"), name="static")


# 依赖注入函数
def get_data_service() -> DataService:
    return data_service


def get_sequence_service() -> SequenceService:
    return sequence_service


def get_dialogue_service() -> DialogueService:
    return dialogue_service


def get_category_service() -> CategoryService:
    return category_service


# 更新路由以使用全局服务实例
@app.get("/api/items/random")
async def get_random_items_endpoint(count: int = 16):
    return await items.get_random_items(count, data_service)


@app.get("/api/items/{parent_asin}")
async def get_item_endpoint(parent_asin: str):
    return await items.get_item(parent_asin, data_service)


@app.post("/api/sequence/recommend")
async def recommend_endpoint(request: sequence.RecommendRequest):
    return await sequence.recommend(request, sequence_service)


@app.post("/api/sequence/reason")
async def recommend_with_reason_endpoint(request: sequence.ReasonRequest):
    return await sequence.recommend_with_reason(request, sequence_service)


@app.post("/api/dialogue/message")
async def send_message_endpoint(request: dialogue.SendMessageRequest):
    return await dialogue.send_message(request, dialogue_service)


@app.post("/api/dialogue/init")
async def init_dialogue_endpoint(request: dialogue.InitDialogueRequest):
    return await dialogue.init_dialogue(request, dialogue_service)


@app.post("/api/dialogue/normalize")
async def normalize_input_endpoint(request: dialogue.NormalizeRequest):
    return await dialogue.normalize_input(request, dialogue_service)


@app.get("/api/category/types")
async def get_types_endpoint():
    return await category.get_types(category_service)


@app.post("/api/category/query")
async def query_endpoint(request: category.QueryRequest):
    return await category.query(request, category_service)


@app.post("/api/category/normalize")
async def normalize_category_input_endpoint(request: category.NormalizeRequest):
    return await category.normalize_input(request, category_service)


@app.get("/")
async def root():
    """重定向到前端页面"""
    from fastapi.responses import FileResponse
    import os
    frontend_path = os.path.join("frontend", "index.html")
    if os.path.exists(frontend_path):
        return FileResponse(frontend_path)
    return {"message": "请访问 /static/index.html"}


if __name__ == "__main__":
    import uvicorn
    config = load_config("config.yaml")
    uvicorn.run(
        "backend.main:app",
        host=config["server"]["host"],
        port=config["server"]["port"],
        reload=config["server"]["debug"]
    )

