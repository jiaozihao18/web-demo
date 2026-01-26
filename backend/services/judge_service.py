"""
推荐结果评比服务
使用大模型评价不同推荐系统的推荐结果
"""
from typing import List, Dict, Optional
from openai import OpenAI
import json
from backend.services.data_service import DataService


def build_judge_prompt(history_items: List[Dict], llm4rec_item: Optional[Dict], recbole_item: Optional[Dict]) -> str:
    """
    构建评比prompt
    
    Args:
        history_items: 历史序列商品列表（包含title和story）
        llm4rec_item: LLM4Rec推荐的商品
        recbole_item: RecBole序列模型推荐的商品
    
    Returns:
        prompt字符串
    """
    # 构建历史序列描述
    history_text = ""
    for i, item in enumerate(history_items, 1):
        title = item.get("title", "未知商品")
        story = item.get("story", "暂无描述")
        history_text += f"{i}. 《{title}》\n   情节：{story}\n\n"
    
    # 构建推荐结果描述
    llm4rec_text = ""
    if llm4rec_item:
        llm4rec_title = llm4rec_item.get("title", "未知商品")
        llm4rec_story = llm4rec_item.get("story", "暂无描述")
        llm4rec_text = f"《{llm4rec_title}》\n情节：{llm4rec_story}"
    else:
        llm4rec_text = "无推荐结果"
    
    recbole_text = ""
    if recbole_item:
        recbole_title = recbole_item.get("title", "未知商品")
        recbole_story = recbole_item.get("story", "暂无描述")
        recbole_text = f"《{recbole_title}》\n情节：{recbole_story}"
    else:
        recbole_text = "无推荐结果"
    
    prompt = f"""你是一个专业的推荐系统评估专家。请根据用户的历史浏览序列，评估两个推荐系统给出的推荐结果。

## 用户历史浏览序列：
{history_text}

## 推荐结果对比：

### LLM4Rec（基于大语言模型的推荐系统）：
{llm4rec_text}

### 序列模型（基于序列模式的推荐系统）：
{recbole_text}

## 评估要求：

请从以下维度评估两个推荐结果：
1. **相关性**：推荐商品与用户历史兴趣的匹配程度
2. **多样性**：推荐商品是否带来新的体验或视角
3. **合理性**：推荐商品是否符合用户的观影逻辑和偏好
4. **吸引力**：推荐商品是否能够引起用户的观看兴趣

请以JSON格式返回评估结果，格式如下：
{{
    "llm4rec": {{
        "score": 0-10的评分,
        "reason": "详细的评估理由",
        "strengths": ["优势1", "优势2"],
        "weaknesses": ["不足1", "不足2"]
    }},
    "recbole": {{
        "score": 0-10的评分,
        "reason": "详细的评估理由",
        "strengths": ["优势1", "优势2"],
        "weaknesses": ["不足1", "不足2"]
    }},
    "winner": "llm4rec" 或 "recbole" 或 "tie",
    "summary": "总体评价和总结"
}}
"""
    return prompt


class JudgeService:
    """推荐结果评比服务"""
    
    def __init__(self, data_service: DataService, api_key: str, base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"):
        self.data_service = data_service
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
        )
        self.model = "qwen-plus"
    
    def judge_recommendations(
        self, 
        history: List[str], 
        llm4rec_item: Optional[Dict], 
        recbole_item: Optional[Dict]
    ) -> Dict:
        """
        评比推荐结果
        
        Args:
            history: parent_asin列表（历史序列）
            llm4rec_item: LLM4Rec推荐的商品信息
            recbole_item: RecBole序列模型推荐的商品信息
        
        Returns:
            评估结果字典
        """
        # 获取历史序列的商品详细信息（包含title和story）
        history_items = []
        for parent_asin in history:
            item = self.data_service.get_item_by_parent_asin(parent_asin)
            if item:
                history_items.append(item)
        
        if len(history_items) == 0:
            return {
                "error": "无法获取历史序列商品信息",
                "llm4rec": None,
                "recbole": None
            }
        
        # 构建prompt
        prompt = build_judge_prompt(history_items, llm4rec_item, recbole_item)
        
        try:
            # 调用大模型
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a professional recommender system evaluator."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.0
            )
            
            text = resp.choices[0].message.content.strip()
            
            # 尝试解析JSON
            try:
                result = json.loads(text)
                return result
            except json.JSONDecodeError:
                # 如果JSON解析失败，尝试提取JSON部分
                import re
                json_match = re.search(r'\{.*\}', text, re.DOTALL)
                if json_match:
                    result = json.loads(json_match.group(0))
                    return result
                else:
                    return {
                        "error": "无法解析模型返回的JSON",
                        "raw_response": text,
                        "llm4rec": None,
                        "recbole": None
                    }
        except Exception as e:
            return {
                "error": f"调用大模型失败: {str(e)}",
                "llm4rec": None,
                "recbole": None
            }
