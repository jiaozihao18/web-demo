# 商品推荐系统 Web Demo

基于FastAPI和现代前端技术的商品推荐系统演示平台。

## 📁 项目结构

```
web_demo/
├── backend/                 # 后端代码
│   ├── __init__.py
│   ├── main.py             # FastAPI主应用
│   ├── models/             # 模型相关
│   │   ├── __init__.py
│   │   ├── model_loader.py # 模型加载
│   │   └── generator.py    # 生成逻辑
│   ├── services/           # 业务服务
│   │   ├── __init__.py
│   │   ├── data_service.py      # 数据服务
│   │   ├── sequence_service.py  # 序列推荐服务（功能1）
│   │   ├── dialogue_service.py  # 对话推荐服务（功能2）
│   │   └── category_service.py  # 类型推荐服务（功能3）
│   ├── api/                # API路由
│   │   ├── __init__.py
│   │   ├── sequence.py     # 序列推荐API
│   │   ├── dialogue.py     # 对话推荐API
│   │   ├── category.py     # 类型推荐API
│   │   └── items.py        # 商品API
│   └── utils/              # 工具函数
│       ├── __init__.py
│       ├── data_loader.py  # 数据加载工具
│       └── prompt_builder.py # Prompt构建工具
│
├── frontend/               # 前端代码
│   ├── index.html         # 主页面
│   ├── css/
│   │   └── style.css      # 样式文件
│   └── js/
│       ├── api.js         # API调用封装
│       ├── sequence.js    # 功能1逻辑
│       ├── dialogue.js    # 功能2逻辑
│       ├── category.js    # 功能3逻辑
│       └── main.js        # 主逻辑
│
├── requirements.txt       # Python依赖
├── config.yaml           # 配置文件
└── README.md            # 本文档
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.8+
- CUDA（如果使用GPU）
- 足够的磁盘空间存储模型和数据

### 2. 安装依赖

```bash
cd web_demo
pip install -r requirements.txt
```

### 3. 准备数据文件

需要准备以下数据文件：

1. **mapping_df.parquet** - parent_asin和semantic_id的映射表
   - 必须包含列：`parent_asin`, `semantic_id`

2. **item_df.parquet** - 商品详细信息表
   - 必须包含列：`parent_asin`, `semantic_id`, `标题`, `类型`, `故事情节`
   - 可选列：`图片URL`

3. **sequences_df.parquet**（可选）- 序列数据，用于随机商品展示
   - 包含列：`semantic_id_sequence`

### 4. 配置config.yaml

编辑 `config.yaml` 文件，设置正确的路径：

```yaml
model:
  model_name: "path/to/your/model"  # 替换为实际的模型路径（HuggingFace格式）
  device: "cuda"  # 或 "cpu"
  max_new_tokens: 512
  default_topk: 5

data:
  mapping_df_path: "path/to/mapping_df.parquet"
  item_df_path: "path/to/item_df.parquet"
  sequences_df_path: "path/to/sequences_df.parquet"  # 可选

server:
  host: "0.0.0.0"
  port: 8000
  debug: true

frontend:
  static_path: "./frontend"
```

### 5. 运行应用

```bash
# 方式1：直接运行
python -m backend.main

# 方式2：使用uvicorn
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

### 6. 访问应用

打开浏览器访问：`http://localhost:8000`

## 📋 功能说明

### 功能1：序列推荐
- 用户从商品选择栏选择商品
- 生成基于历史序列的推荐（使用beam search）
- 生成推荐理由（使用默认参数）

### 功能2：对话式推荐
- 用户选择3个商品或输入历史记录
- 助手推荐商品
- 用户反馈（喜欢/不喜欢）
- 助手调整推荐

### 功能3：基于用户兴趣的推荐
- 用户选择电影类型
- 助手推荐该类型的电影
- 用户要求更多推荐或换类型
- 助手调整推荐

## 🔧 调试说明

### 常见问题

1. **模型加载失败**
   - 检查模型路径是否正确
   - 确认模型格式为HuggingFace格式
   - 检查CUDA是否可用（如果使用GPU）

2. **数据加载失败**
   - 检查数据文件路径是否正确
   - 确认数据文件格式为parquet
   - 检查数据文件列名是否匹配

3. **前端无法访问后端**
   - 检查后端是否正常运行
   - 检查CORS配置
   - 查看浏览器控制台错误信息

4. **推荐结果为空**
   - 检查模型输出格式是否正确
   - 检查semantic_id提取逻辑
   - 查看后端日志

### 日志查看

后端日志会输出到控制台，包括：
- 模型加载状态
- 数据加载状态
- API请求信息
- 错误信息

## 📝 代码说明

### 后端架构

- **main.py**: FastAPI应用入口，管理服务生命周期
- **models/**: 模型加载和生成逻辑
- **services/**: 业务逻辑层，处理具体功能
- **api/**: API路由层，处理HTTP请求
- **utils/**: 工具函数，数据加载和prompt构建

### 前端架构

- **index.html**: 主页面结构
- **css/style.css**: 样式文件（现代化设计）
- **js/api.js**: API调用封装
- **js/sequence.js**: 功能1逻辑
- **js/dialogue.js**: 功能2逻辑
- **js/category.js**: 功能3逻辑
- **js/main.js**: 页面切换和初始化

### Prompt对齐

所有prompt模板都在 `backend/utils/prompt_builder.py` 中定义，与训练数据对齐：
- Task3: 序列预测
- Task5: 推荐理由
- Task8: 对话式推荐
- Task9: 基于兴趣的推荐

## 🎨 界面特点

- 现代化渐变设计
- 响应式布局
- 流畅的动画效果
- 友好的用户交互
- 清晰的视觉层次

## 📦 所需文件清单

### 必需文件

1. **模型文件**（HuggingFace格式）
   - `config.json`
   - `pytorch_model.bin` 或 `model.safetensors`
   - `tokenizer.json` 和相关文件

2. **数据文件**
   - `mapping_df.parquet` - 映射表
   - `item_df.parquet` - 商品信息表

### 可选文件

3. **序列数据文件**
   - `sequences_df.parquet` - 用于随机商品展示

### 代码文件

所有代码文件已包含在项目中，无需额外下载。

## 🔍 文件检查清单

在运行前，请确认以下文件存在：

- [ ] `config.yaml` - 配置文件已正确设置
- [ ] `requirements.txt` - 依赖已安装
- [ ] 模型文件 - 路径正确且可访问
- [ ] `mapping_df.parquet` - 存在且格式正确
- [ ] `item_df.parquet` - 存在且格式正确
- [ ] `sequences_df.parquet` - 可选，如果配置了路径则必须存在

## 📞 技术支持

如有问题，请检查：
1. 后端日志输出
2. 浏览器控制台错误
3. 数据文件格式
4. 模型路径配置

## 📄 许可证

本项目仅供演示使用。

