"""
Prompt构建工具 - 与训练数据对齐
从generate_sft_train_data.py中提取的模板
"""
import random
from typing import List


# ========== Task3: 序列预测模板 ==========
TASK3_INPUT_TEMPLATES = [
    lambda history: f"根据以下电影商品浏览序列，预测用户接下来最可能查看的电影商品：\n{', '.join(history)}",
    lambda history: f"用户的历史浏览为：{', '.join(history)}，请给出下一个商品。",
    lambda history: f"已知用户依次看过：{', '.join(history)}，请推测接下来会浏览什么电影。",
    lambda history: f"考虑到以下的电影商品序列：\n{', '.join(history)}\n下一个最可能出现的电影商品是？",
    lambda history: f"基于这些商品：{', '.join(history)}，预测用户下一步会点开哪一个。",
    lambda history: f"用户已经依次浏览了：{', '.join(history)}，请推荐接下来的电影商品。",
    lambda history: f"给定电影浏览序列 {', '.join(history)}，补全下一个最合理的商品。",
    lambda history: f"从用户的历史行为（{', '.join(history)}）来看，下一个可能感兴趣的商品是？"
]


def build_task3_prompt(history: List[str]) -> str:
    """构建task3的prompt（序列预测）"""
    template = random.choice(TASK3_INPUT_TEMPLATES)
    return template(history)


# ========== Task5: 推荐理由模板 ==========
TASK5_INPUT_TEMPLATES = [
    lambda history: f"用户历史浏览：{', '.join(history)}。请推荐一个电影商品并说明推荐理由。",
    lambda history: f"根据用户的历史序列（{', '.join(history)}），请推荐一个合适的电影商品，并解释原因。",
    lambda history: f"已知用户浏览记录：{', '.join(history)}，请给出推荐并说明理由。",
    lambda history: f"基于用户的浏览历史（{', '.join(history)}），请推荐电影商品并解释推荐理由。",
    lambda history: f"用户最近浏览了：{', '.join(history)}，请推荐一个商品并说明原因。",
]


def build_task5_prompt(history: List[str]) -> str:
    """构建task5的prompt（推荐理由）"""
    template = random.choice(TASK5_INPUT_TEMPLATES)
    return template(history)


# ========== Task8: 对话式推荐模板 ==========
def format_history_item(sid: str, title: str) -> str:
    """格式化历史商品（随机选择显示sid或title）"""
    if random.random() < 0.5:
        return f"商品{sid}"
    else:
        return f"《{title}》"


TASK8_USER_HISTORY_TEMPLATES = [
    lambda sids, titles: f"我最近看了{', '.join([format_history_item(sid, title) for sid, title in zip(sids, titles)])}，能给我推荐一些类似的吗？",
    lambda sids, titles: f"我最近看了{', '.join([format_history_item(sid, title) for sid, title in zip(sids, titles)])}，有什么推荐的吗？",
    lambda sids, titles: f"我最近看了{', '.join([format_history_item(sid, title) for sid, title in zip(sids, titles)])}，帮我推荐一下吧。",
    lambda sids, titles: f"我最近看了{', '.join([format_history_item(sid, title) for sid, title in zip(sids, titles)])}，还想看类似的，有推荐吗？",
    lambda sids, titles: f"我最近看了{', '.join([format_history_item(sid, title) for sid, title in zip(sids, titles)])}，有什么好的推荐？",
]


TASK8_USER_FEEDBACK_LIKE_TEMPLATES = [
    lambda title: f"我喜欢《{title}》，还有类似的吗？" if title else "不错，再推荐一些类似的。",
    lambda title: f"不错，再推荐一些类似的。",
    lambda title: f"这个很好，还有更多推荐吗？",
]


TASK8_USER_FEEDBACK_DISLIKE_TEMPLATES = [
    lambda title: f"我不太喜欢，换一个吧。",
    lambda title: f"《{title}》不太合我口味，推荐别的。" if title else "我不太喜欢，换一个吧。",
    lambda title: f"这个不太适合我，换一个。",
]


TASK8_ASSISTANT_RECOMMEND_TEMPLATES = [
    lambda sid, title, category: f"我推荐商品{sid}《{title}》给你，这是一部{category}类型的电影。",
    lambda sid, title, category: f"根据你的浏览历史，我推荐商品{sid}《{title}》，它属于{category}类型。",
    lambda sid, title, category: f"我建议你看看商品{sid}，这是一部{category}类型的电影。",
    lambda sid, title, category: f"我为你推荐商品{sid}，这是一部{category}类型的优秀作品。",
    lambda sid, title, category: f"基于你的兴趣，我推荐商品{sid}，它属于{category}类型。",
]


def build_task8_user_history_message(sids: List[str], titles: List[str]) -> str:
    """构建task8的用户历史消息"""
    template = random.choice(TASK8_USER_HISTORY_TEMPLATES)
    return template(sids, titles)


def build_task8_user_feedback_like(title: str) -> str:
    """构建task8的用户喜欢反馈"""
    template = random.choice(TASK8_USER_FEEDBACK_LIKE_TEMPLATES)
    return template(title)


def build_task8_user_feedback_dislike(title: str) -> str:
    """构建task8的用户不喜欢反馈"""
    template = random.choice(TASK8_USER_FEEDBACK_DISLIKE_TEMPLATES)
    return template(title)


# ========== Task9: 基于兴趣的推荐模板 ==========
TASK9_USER_QUERY_TEMPLATES = [
    lambda cat: f"我想看{cat}类型的电影。",
    lambda cat: f"请给我推荐一些{cat}类型的作品。",
    lambda cat: f"我对{cat}类型的电影很感兴趣。",
]


TASK9_USER_MORE_TEMPLATES = [
    "还有更多推荐吗？",
    "再推荐一些吧。",
    "我还想看更多类似的。",
    "能再推荐几个吗？",
]


TASK9_USER_CHANGE_TEMPLATES = [
    lambda new_cat: f"我想换一个类型，看看{new_cat}。",
    lambda new_cat: f"换一个类型吧，我想看{new_cat}。",
    lambda new_cat: f"我想试试{new_cat}类型的。",
]


TASK9_ASSISTANT_RECOMMEND_TEMPLATES = [
    lambda sids, titles, cat: f"我为你推荐{', '.join([f'商品{sid}《{title}》' for sid, title in zip(sids[:3], titles[:3])])}，这些都是{cat}类型的优秀作品。",
    lambda sids, titles, cat: f"根据你的需求，我推荐{', '.join([f'商品{sid}《{title}》' for sid, title in zip(sids[:3], titles[:3])])}，它们都属于{cat}类型。",
    lambda sids, titles, cat: f"我为你推荐{', '.join([f'商品{sid}' for sid in sids[:3]])}，这些都是{cat}类型的优秀电影。",
    lambda sids, titles, cat: f"根据你的需求，我推荐{', '.join([f'商品{sid}' for sid in sids[:3]])}，它们都属于{cat}类型。",
    lambda sids, titles, cat: f"我推荐{', '.join([f'商品{sid}' for sid in sids[:3]])}，这些都是{cat}类型的经典电影。",
]


def build_task9_user_query_message(category: str) -> str:
    """构建task9的用户查询消息"""
    template = random.choice(TASK9_USER_QUERY_TEMPLATES)
    return template(category)


def build_task9_user_more_message() -> str:
    """构建task9的用户要求更多推荐消息"""
    return random.choice(TASK9_USER_MORE_TEMPLATES)


def build_task9_user_change_message(new_category: str) -> str:
    """构建task9的用户换类型消息"""
    template = random.choice(TASK9_USER_CHANGE_TEMPLATES)
    return template(new_category)


# ========== 类型字典（从generate_sft_train_data.py复制） ==========
TYPE_DICT = {
    "主流爱情片": ["剧情", "爱情"],
    "犯罪剧情片": ["剧情", "犯罪与推理"],
    "科幻动作大片": ["动作与冒险", "科幻与奇幻"],
    "推理 / 犯罪悬疑": ["悬疑与惊悚", "犯罪与推理"],
    "爱情喜剧": ["喜剧", "爱情"],
    "合家欢动画": ["动画与动漫", "家庭与儿童"],
    "人物 / 历史纪录": ["纪录片", "传记与历史"],
    "剧情": ["剧情"],
    "动作与冒险": ["动作与冒险"],
    "悬疑与惊悚": ["悬疑与惊悚"],
    "喜剧": ["喜剧"],
    "犯罪与推理": ["犯罪与推理"],
    "科幻与奇幻": ["科幻与奇幻"],
    "家庭与儿童": ["家庭与儿童"],
    "纪录片": ["纪录片"],
    "爱情": ["爱情"],
    "传记与历史": ["传记与历史"],
    "恐怖": ["恐怖"],
    "动画与动漫": ["动画与动漫"],
    "音乐与表演": ["音乐与表演"],
    "体育": ["体育"],
    "教育与教程": ["教育与教程"],
    "西部": ["西部"],
    "艺术与文化": ["艺术与文化"],
    "战争": ["战争"],
    "真人秀与生活方式": ["真人秀与生活方式"],
    "宗教与心灵": ["宗教与心灵"],
    "成人向": ["成人向"],
    "自然": ["自然"],
    "生活方式": ["生活方式"],
    "健康": ["健康"],
    "社会": ["社会"],
    "社会议题": ["社会议题"],
    "科学": ["科学"],
    "励志": ["励志"],
    "宗教": ["宗教"],
    "成长": ["成长"],
    "政治": ["政治"],
    "旅行": ["旅行"],
    "电视": ["电视"],
    "美食": ["美食"],
    "校园": ["校园"],
    "医疗": ["医疗"],
    "社会评论": ["社会评论"],
    "动物": ["动物"],
    "医疗剧": ["医疗剧"],
    "武侠": ["武侠"],
    "青春": ["青春"],
    "灾难": ["灾难"],
    "怀旧": ["怀旧"],
    "商业": ["商业"],
    "悲剧": ["悲剧"],
    "旅游": ["旅游"],
    "青春成长": ["青春成长"],
    "节日": ["节日"],
    "科技": ["科技"],
    "职场": ["职场"],
    "哲学": ["哲学"],
    "经典": ["经典"],
    "社会讽刺": ["社会讽刺"],
    "生活": ["生活"],
    "古典": ["古典"],
    "公路片": ["公路片"],
    "肥皂剧": ["肥皂剧"],
}


def normalize_categories(categories: List[str]) -> str:
    """将类型列表转换为字符串"""
    categories = [x for x in categories if x and isinstance(x, str)]
    
    if len(categories) == 0:
        return ""
    if len(categories) == 1:
        return categories[0]
    if len(categories) == 2:
        return f"{categories[0]}和{categories[1]}"
    
    return "、".join(categories) + "等"

