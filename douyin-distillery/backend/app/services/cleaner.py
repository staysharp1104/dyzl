"""文本清洗管线 —— 去除噪声，分段落，为AI蒸馏做预处理"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import jieba

from app.services.collector import VideoRaw


# ── 清洗后的数据结构 ──
@dataclass
class CleanedVideo:
    video_id: str
    title: str
    cleaned_text: str                # 清洗合并后的正文
    paragraphs: list[str] = field(default_factory=list)  # 按语义分的段落
    chunks: list[str] = field(default_factory=list)      # 知识片段 (3-5句)
    likes: int = 0
    comments: int = 0
    shares: int = 0
    publish_time: str = ""

    @property
    def engagement_score(self) -> float:
        """互动热度评分，用于爆款分析排序"""
        return self.likes * 1.0 + self.comments * 2.0 + self.shares * 3.0


# ── 停用词表（常用中文语气词/无意义词） ──
STOP_WORDS: set[str] = {
    "的", "了", "是", "在", "我", "有", "和", "就", "不", "人", "都", "一",
    "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会", "着",
    "没有", "看", "好", "自己", "这", "他", "她", "它", "们", "那", "这个",
    "那个", "什么", "怎么", "为什么", "因为", "所以", "但是", "而且",
    "然后", "那么", "就是", "真的", "其实", "当然", "可能", "可以",
    "那个", "嗯", "啊", "哦", "嘛", "吧", "呢", "呀", "啦", "哈",
    "然后", "这样", "那样", "这种", "那种", "一个", "这个", "那个",
    "非常", "特别", "比较", "一些", "有点", "什么", "怎么", "还是",
    "或者", "如果", "虽然", "因为", "所以", "但是", "而且", "并且",
    "不是", "就是", "但是", "可以", "没有", "还有", "之后", "之前",
    "比如", "例如", "还有", "包括", "这些", "那些", "一些",
}


class TextCleaner:
    """文本清洗器"""

    # 引流话术正则
    DRAIN_PATTERNS: list[re.Pattern] = [
        re.compile(r"关注.*?获取.*?(资料|模板|工具)"),
        re.compile(r"私信.*?(领取|获取|回复)\s*\d+"),
        re.compile(r"(微信|QQ|公众号|抖音号|快手号).*?\d+"),
        re.compile(r"直播间.*?福袋|优惠|秒杀"),
        re.compile(r"点击.*?(小黄车|购物车|链接)"),
        re.compile(r"(点赞|收藏|转发|关注).*?支持"),
        re.compile(r"左下角|右下角|上方|下方"),
    ]

    # 重复开场白/结束语检测
    REPEATED_INTROS: list[str] = [
        "大家好", "哈喽大家好", "hello大家好", "朋友们大家好",
        "欢迎来到我的频道", "今天给大家分享",
    ]

    REPEATED_OUTROS: list[str] = [
        "感谢观看", "谢谢大家", "我们下期再见", "下期见",
        "记得点赞关注", "别忘了关注我",
    ]

    def clean_video_text(self, video: VideoRaw) -> CleanedVideo:
        """清洗单条视频文本"""
        raw = video.full_text

        # 1. 去除引流话术
        for pattern in self.DRAIN_PATTERNS:
            raw = pattern.sub("", raw)

        # 2. 去除重复开场白
        for intro in self.REPEATED_INTROS:
            if raw.startswith(intro):
                raw = raw[len(intro):].lstrip()
                break

        # 3. 去除结束语
        for outro in self.REPEATED_OUTROS:
            idx = raw.find(outro)
            if idx >= 0:
                raw = raw[:idx]
                break

        # 4. 去除停用词（保留单字实词，不过度裁剪）
        words = jieba.lcut(raw)
        useful = [w for w in words if w.strip() and w not in STOP_WORDS]
        raw = "".join(useful)

        # 5. 合并多余空白
        raw = re.sub(r"\s+", " ", raw).strip()

        # 6. 按句子分割段落（基于句号/问号/感叹号/换行）
        sentences = re.split(r"[。！？\n]+", raw)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 5]

        # 7. 按语义聚合为段落（每3-5句一组）
        paragraphs = []
        chunk_size = max(3, len(sentences) // 3) if len(sentences) > 6 else len(sentences)
        for i in range(0, len(sentences), chunk_size):
            para = "。".join(sentences[i:i + chunk_size])
            if para:
                paragraphs.append(para + "。")

        chunks = []
        for i in range(0, len(sentences), 3):
            chunk = "。".join(sentences[i:i + 3])
            if len(chunk) > 10:
                chunks.append(chunk)

        return CleanedVideo(
            video_id=video.video_id,
            title=video.title,
            cleaned_text=raw,
            paragraphs=paragraphs,
            chunks=chunks,
            likes=video.likes,
            comments=video.comments,
            shares=video.shares,
            publish_time=video.publish_time.isoformat() if video.publish_time else "",
        )

    def clean_batch(self, videos: list[VideoRaw]) -> list[CleanedVideo]:
        """批量清洗"""
        return [self.clean_video_text(v) for v in videos]


# 全局单例
cleaner = TextCleaner()
