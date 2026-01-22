# sequences_df.parquet 说明

## 📋 用途

`sequences_df.parquet` 是**可选**的数据文件，用于存储用户浏览序列数据。

## 🎯 主要作用

### 1. **提供更真实的随机商品选择**

当提供 `sequences_df` 时，系统会从**实际用户浏览过的商品**中随机选择，而不是从所有商品中随机选择。这样可以：

- ✅ 展示更符合真实使用场景的商品
- ✅ 避免展示一些冷门或从未被浏览过的商品
- ✅ 提高用户体验，商品选择更贴近实际

### 2. **数据来源**

`sequences_df` 包含用户的历史浏览序列，每行代表一个用户的浏览序列：

```
semantic_id_sequence: ["12345", "12346", "12347", ...]
```

## 📊 文件格式

### 必需列

- `semantic_id_sequence` (List[str]) - 语义ID序列列表

### 示例数据

```python
# 第一行：用户A的浏览序列
semantic_id_sequence: ["12345", "12346", "12347"]

# 第二行：用户B的浏览序列  
semantic_id_sequence: ["12348", "12345", "12349", "12350"]
```

## 🔄 使用逻辑

### 有 sequences_df 时

1. 从所有序列中提取出现过的所有 `semantic_id`
2. 转换为 `parent_asin`
3. 从这些商品中随机选择
4. 返回商品详细信息

### 没有 sequences_df 时

1. 直接从 `item_df` 中随机选择商品
2. 返回商品详细信息

## ⚙️ 配置

在 `config.yaml` 中配置（可选）：

```yaml
data:
  sequences_df_path: "path/to/sequences_df.parquet"  # 可选，不配置则从item_df随机选择
```

如果不配置或文件不存在，系统会自动从 `item_df` 中随机选择商品，功能完全正常。

## 💡 建议

- **有序列数据时**：建议提供 `sequences_df`，商品选择更真实
- **没有序列数据时**：可以不提供，系统会从所有商品中随机选择

## 🔍 代码位置

相关代码在：
- `backend/utils/data_loader.py` - 加载sequences_df
- `backend/services/data_service.py` - 使用sequences_df获取随机商品

