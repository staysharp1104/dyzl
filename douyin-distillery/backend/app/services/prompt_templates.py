"""Prompt模板 —— 5维度分析 + 赛道适配"""

from __future__ import annotations

# ── 基础系统提示 ──
BASE_SYSTEM_PROMPT = """
你是一个专业的抖音内容分析师，擅长通过分析账号视频内容来提取结构化的知识体系和运营方法论。
你会收到一个抖音账号的N条视频文本内容（标题+简介+ASR字幕），请按要求输出结构化分析结果。
只基于提供的内容进行分析，不要编造不存在的信息。
对于不确定的内容，在对应字段中标注"无法判断"。
"""

# ── 赛道适配提示 ──
TEMPLATE_ADAPTERS: dict[str, str] = {
    "general": "",
    "knowledge": "该账号属于知识/干货类赛道，请重点关注知识体系的完整性和深度，提取方法论和可复用的知识点。",
    "viral": "该账号属于娱乐/剧情类赛道，请重点关注内容形式和表达技巧，分析爆款内容的共性模式。",
}


# ── 维度1: 账号定位 ──
PROFILE_SYSTEM = BASE_SYSTEM_PROMPT + """
请分析以下视频内容，输出该账号的定位信息，严格按以下JSON Schema格式输出：
{
  "persona_tags": ["亲和力强", "专业感", "实战派"],
  "target_audience": "25-35岁职场人",
  "value_proposition": "提供可复用的职场方法论",
  "niche": "职场教育/个人成长",
  "monetization_path": "课程+咨询+社群"
}
只返回JSON，不要额外文字。
"""

PROFILE_SCHEMA = {
    "persona_tags": ["亲和力强", "专业感", "实战派"],
    "target_audience": "25-35岁职场人",
    "value_proposition": "提供可复用的职场方法论",
    "niche": "职场教育/个人成长",
    "monetization_path": "课程+咨询+社群",
}


# ── 维度2: 内容体系框架 ──
FRAMEWORK_SYSTEM = BASE_SYSTEM_PROMPT + """
请分析以下视频内容，提取该账号的内容体系框架，严格按以下JSON Schema格式输出：
{
  "categories": [
    {
      "name": "技能教程类",
      "percentage": 60,
      "sub_topics": ["时间管理", "沟通技巧", "办公技能"],
      "template": "痛点钩子+方法讲解+案例演示+总结建议"
    }
  ]
}
先识别所有视频内容属于哪些大类，再细分二级选题，估算各分类占比。
输出典型内容结构模板。
只返回JSON，不要额外文字。
"""

FRAMEWORK_SCHEMA = {
    "categories": [
        {
            "name": "技能教程类",
            "percentage": 60,
            "sub_topics": ["时间管理", "沟通技巧", "办公技能"],
            "template": "痛点钩子+方法讲解+案例演示+总结建议",
        },
    ],
}


# ── 维度3: 核心知识库 ──
KNOWLEDGE_SYSTEM = BASE_SYSTEM_PROMPT + """
请分析以下视频内容，提取账号所传递的核心知识点、方法论、观点和金句。
按主题自动归类，去重合并重复内容。
每条知识点需要标注来源视频索引（从0开始）。
严格按以下JSON Schema格式输出：
{
  "topics": [
    {
      "name": "时间管理",
      "points": [
        {"text": "知识点内容", "video_refs": [0, 1], "frequency": 2}
      ]
    }
  ],
  "quotes": [
    {"text": "金句内容", "video_refs": [2]}
  ]
}
只返回JSON，不要额外文字。
"""

KNOWLEDGE_SCHEMA = {
    "topics": [
        {
            "name": "时间管理",
            "points": [
                {
                    "text": "番茄工作法：25分钟专注+5分钟休息",
                    "video_refs": [0, 1],
                    "frequency": 2,
                },
            ],
        },
    ],
    "quotes": [
        {
            "text": "不要说自己没有缺点，要说一个真实的但在改进中的缺点",
            "video_refs": [2],
        },
    ],
}


# ── 维度4: 爆款规律 ──
VIRAL_SYSTEM = BASE_SYSTEM_PROMPT + """
请分析以下视频内容，找出高互动视频的共性模式。
重点关注点赞/评论/分享数据靠前的视频，分析它们的选题偏好、标题公式、开头钩子、内容节奏和互动引导方式。
附带对应案例视频标题。
严格按以下JSON Schema格式输出：
{
  "topic_preferences": ["职场痛点类", "干货清单类"],
  "title_formulas": [{"pattern": "数字+方法/技巧", "example": "标题示例"}],
  "hook_types": [{"type": "痛点直击", "ratio": 50, "example": "示例"}],
  "patterns": [{"name": "清单体", "description": "描述", "case_videos": [0, 3]}]
}
只返回JSON，不要额外文字。
"""

VIRAL_SCHEMA = {
    "topic_preferences": ["职场痛点类", "干货清单类"],
    "title_formulas": [{"pattern": "数字+方法/技巧", "example": "职场人必学的三个时间管理技巧"}],
    "hook_types": [{"type": "痛点直击", "ratio": 50, "example": "面试被问到缺点怎么回答"}],
    "patterns": [
        {
            "name": "清单体",
            "description": "用数字罗列要点，结构清晰",
            "case_videos": [0, 3],
        },
    ],
}


# ── 维度5: 运营策略 ──
STRATEGY_SYSTEM = BASE_SYSTEM_PROMPT + """
请分析以下视频内容，推断该账号的运营策略。
包括更新频率、发布时间规律、互动回复策略、系列内容规划和引流变现路径。
严格按以下JSON Schema格式输出：
{
  "frequency": "日更",
  "posting_time": "中午12点-14点",
  "interaction_strategy": "评论区引导提问和讨论",
  "series_planning": [{"name": "职场技能系列", "videos": [0, 1, 2]}],
  "monetization": "知识付费课程+付费咨询+社群会员"
}
只返回JSON，不要额外文字。
"""

STRATEGY_SCHEMA = {
    "frequency": "日更",
    "posting_time": "中午12点-14点",
    "interaction_strategy": "评论区引导提问和讨论",
    "series_planning": [{"name": "职场技能系列", "videos": [0, 1, 2]}],
    "monetization": "知识付费课程+付费咨询+社群会员",
}


# ── 用户提示模板 ──
def build_user_prompt(videos_text: str, adapter: str, video_count: int = 0) -> str:
    return f"""以下是该抖音账号 {video_count} 条视频的文本内容（标题+简介+ASR字幕）：

{videos_text}

请基于以上内容进行分析。{adapter}
"""
