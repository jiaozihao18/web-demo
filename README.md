# 商品推荐系统 Web Demo

基于大语言模型的商品推荐系统演示平台，支持序列推荐、对话式推荐和基于兴趣的推荐三种功能。

## 🚀 快速开始

### 1. 安装依赖

```bash
cd web_demo
pip install -r requirements.txt
```

### 2. 配置config.yaml

编辑 `config.yaml`，设置模型和数据文件路径：

```yaml
model:
  model_name: "/path/to/your/model"  # HuggingFace格式的模型路径
  device: "cuda"  # 或 "cpu"

data:
  mapping_df_path: "/path/to/mapping_df.parquet"  # parent_asin <-> semantic_id映射
  item_df_path: "/path/to/item_df.parquet"  # 商品详细信息
  sequences_df_path: "/path/to/sequences_df.parquet"  # 序列数据（可选）
```

### 3. 运行应用

```bash
# 方式1：使用启动脚本
./run.sh

# 方式2：直接运行
python -m backend.main

# 方式3：使用uvicorn
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. 访问应用

打开浏览器访问：`http://localhost:8000`

## 📋 功能说明

### 功能1：序列推荐
- 选择商品构建历史序列
- 生成推荐结果（LLM4Rec + RecBole序列模型）
- 生成推荐理由
- 大模型评比推荐结果

### 功能2：对话式推荐
- 选择商品或输入文字开始对话
- 支持应用对话模板
- 支持喜欢/不喜欢反馈
- 模型输出统一格式化为 `title (parent_asin)`

### 功能3：基于兴趣的推荐
- 选择电影类型
- 获取该类型的推荐
- 支持更多推荐和换类型
- 模型输出统一格式化为 `title (parent_asin)`

## 📁 项目结构

```
web_demo/
├── backend/              # 后端代码
│   ├── main.py          # FastAPI主应用
│   ├── models/          # 模型加载和生成逻辑
│   ├── services/        # 业务服务层
│   ├── api/             # API路由
│   └── utils/           # 工具函数
├── frontend/            # 前端代码
│   ├── index.html       # 主页面
│   ├── css/             # 样式文件
│   └── js/              # JavaScript逻辑
├── config.yaml          # 配置文件
└── requirements.txt     # Python依赖
```

## ⚠️ 常见问题

1. **模块导入错误**：使用 `python -m backend.main` 而不是 `python backend/main.py`
2. **模型加载失败**：检查模型路径和CUDA可用性
3. **数据加载失败**：检查数据文件路径和格式（parquet）
4. **前端无法访问**：检查后端是否运行，端口8000是否被占用

## 📝 所需文件

### 必需文件
- **模型文件**：HuggingFace格式（包含config.json、pytorch_model.bin、tokenizer文件等）
- **mapping_df.parquet**：包含 `parent_asin` 和 `semantic_id` 列
- **item_df.parquet**：包含 `parent_asin`、`semantic_id`、`标题`、`类型`、`故事情节` 列

### 可选文件
- **sequences_df.parquet**：用于随机商品展示，包含 `semantic_id_sequence` 列

## 🔍 调试

- 后端日志输出到控制台
- 访问 `http://localhost:8000/docs` 查看API文档
- 查看浏览器控制台（F12）获取前端错误信息
