"""内容采集服务 —— 对接第三方抖音数据 API"""

from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

import httpx

from app.config import settings


# ── 数据模型 ──
@dataclass
class AccountInfo:
    account_id: str
    account_name: str
    account_avatar: str = ""
    account_desc: str = ""
    follower_count: int = 0


@dataclass
class VideoRaw:
    video_id: str
    title: str
    description: str = ""
    asr_text: str = ""                 # 语音转写文本
    publish_time: Optional[datetime] = None
    likes: int = 0
    comments: int = 0
    shares: int = 0
    duration_seconds: int = 0
    is_ad: bool = False
    is_pinned: bool = False

    @property
    def full_text(self) -> str:
        """合并所有文本字段供分析用"""
        parts = [self.title, self.description, self.asr_text]
        return "\n".join(p for p in parts if p)


# ── 抽象采集器接口 ──
class BaseCollector(ABC):
    """采集器基类，子类实现具体API对接"""

    @abstractmethod
    async def resolve_account(self, raw_input: str) -> AccountInfo:
        """解析账号输入（分享链接/抖音号/昵称）为 AccountInfo"""
        ...

    @abstractmethod
    async def fetch_videos(self, account_id: str, max_count: int = 30) -> list[VideoRaw]:
        """
        采集指定账号的视频列表
        - 按发布时间倒序，取最新 max_count 条
        - 自动过滤置顶、广告合作、时长<15s 的内容
        - 每条包含 title + description + asr_text + 互动数据
        """
        ...


# ── Mock 采集器（开发测试用） ──
class MockCollector(BaseCollector):
    """返回模拟数据，用于开发阶段前后端联调"""

    MOCK_ACCOUNTS = {
        "test123": AccountInfo(
            account_id="test123",
            account_name="测试账号",
            account_avatar="https://picsum.photos/seed/test123/200",
            account_desc="这是一个用于开发测试的模拟账号，专注职场干货分享",
            follower_count=50000,
        ),
    }

    MOCK_VIDEOS = [
        VideoRaw(
            video_id=f"v{i:03d}",
            title=t,
            description=d,
            asr_text=a,
            publish_time=datetime(2026, 6, 1 + i // 2, 10, 0, 0),
            likes=1000 + i * 200,
            comments=50 + i * 10,
            shares=20 + i * 5,
            duration_seconds=120 + i * 15,
        )
        for i, (t, d, a) in enumerate([
            (
                "职场人必学的三个时间管理技巧",
                "高效工作法分享，告别加班",
                "今天给大家分享三个我用了三年的时间管理技巧。第一个是番茄工作法，就是把时间分成25分钟一个单位。第二个是...这个方法我用了三年，效果非常好。第三个是任务优先级矩阵。",
            ),
            (
                "如何写出让老板满意的周报",
                "周报模板分享，升职加薪必备",
                "很多同学不知道怎么写给老板看的周报。今天我告诉你一个公式：成果+数据+下一步。先说你这周做了什么，用数据说话。再说你下周的计划。这样写既清晰又有重点。",
            ),
            (
                "面试被问到缺点怎么回答",
                "面试技巧，求职干货",
                "这个问题几乎每次面试都会被问到。我的建议是不要说自己没有缺点，也不要说和岗位无关的缺点。你要说一个真实的，但是在改进中的缺点。比如我以前不擅长公开演讲，但我参加了...",
            ),
            (
                "月薪3000到30000我只做了这一件事",
                "个人成长，职场进阶",
                "三年前我还是个月薪3000的普通员工。为什么现在能做到30000？核心就是一件事：主动学习。每个周末我用两个小时学习新技能，坚持三年。我从一个只会基础Excel的人，到现在会Python数据分析...",
            ),
            (
                "给刚入职新人的5个建议",
                "新人职场，职场经验",
                "第一点，前三个月多听少说。第二点，遇到不懂的及时问，不要自己瞎琢磨。第三点，主动汇报工作进度。第四点，和同事搞好关系但不要站队。第五点，每天用15分钟复盘当天的工作。",
            ),
            (
                "高效开会的5个技巧",
                "工作效率，沟通技巧",
                "很多人觉得开会是浪费时间。其实是你不会开会。第一，开会前一定要发议程。第二，严格控制时间，每个议题定好时限。第三，会议必须有结论和下一步行动。第四，会后24小时内发会议纪要。",
            ),
            (
                "如何建立个人知识体系",
                "知识管理，学习方法论",
                "我见过很多人收藏了很多文章，但真正用起来的很少。建立个人知识体系，我建议你这样做。第一，确定你的学习方向。第二，用工具记录你的学习笔记。第三，定期整理和回顾。",
            ),
            (
                "跨部门沟通的四个原则",
                "职场沟通，软技能",
                "跨部门协作是职场最大的痛点之一。第一个原则，先理解对方的KPI。第二个原则，用数据说话。第三个原则，承诺的事情一定要做到。第四个原则，定期同步进度。",
            ),
            (
                "做PPT的10个实用技巧",
                "办公技能，PPT技巧",
                "今天分享几个我做PPT的心得。第一个，能用图表就不用文字。第二个，一页只讲一个重点。第三个，字体不要超过三种。第四个，配色不要超过三种。第五个，学会用动画引导视线。",
            ),
            (
                "年底述职报告怎么写",
                "年终总结，述职技巧",
                "年底了，述职报告写好了吗？记住这个结构：第一部分，年度工作回顾，用数据说话。第二部分，重点项目展示，讲你的思考和贡献。第三部分，不足与改进，展示你的成长。第四部分，明年规划。",
            ),
        ][:30])  # 取前10条作为测试数据
    ]

    async def resolve_account(self, raw_input: str) -> AccountInfo:
        await asyncio.sleep(0.5)
        return self.MOCK_ACCOUNTS.get(raw_input, AccountInfo(
            account_id=raw_input,
            account_name=raw_input,
            account_desc="模拟账号",
        ))

    async def fetch_videos(self, account_id: str, max_count: int = 30) -> list[VideoRaw]:
        await asyncio.sleep(1)  # 模拟网络延迟
        return self.MOCK_VIDEOS[:min(max_count, len(self.MOCK_VIDEOS))]


# ── 第三方 API 采集器 ──
class ThirdPartyCollector(BaseCollector):
    """对接第三方抖音数据服务商"""

    def __init__(self):
        self.api_key = settings.COLLECTOR_API_KEY
        self.base_url = settings.COLLECTOR_BASE_URL.rstrip("/")
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=30.0,
        )

    async def resolve_account(self, raw_input: str) -> AccountInfo:
        # TODO: 对接第三方API 解析账号
        resp = await self.client.get(f"/account/resolve", params={"input": raw_input})
        resp.raise_for_status()
        data = resp.json()
        return AccountInfo(
            account_id=data["id"],
            account_name=data["name"],
            account_avatar=data.get("avatar", ""),
            account_desc=data.get("description", ""),
            follower_count=data.get("follower_count", 0),
        )

    async def fetch_videos(self, account_id: str, max_count: int = 30) -> list[VideoRaw]:
        # TODO: 对接第三方API 获取视频列表 + ASR
        resp = await self.client.get(
            f"/account/{account_id}/videos",
            params={"count": max_count, "with_asr": True},
        )
        resp.raise_for_status()
        raw_list = resp.json().get("videos", [])

        videos = []
        for item in raw_list:
            if item.get("is_ad") or item.get("is_pinned"):
                continue
            if item.get("duration", 0) < 15:
                continue
            videos.append(VideoRaw(
                video_id=item["id"],
                title=item.get("title", ""),
                description=item.get("description", ""),
                asr_text=item.get("asr_text", ""),
                publish_time=datetime.fromisoformat(item["publish_time"]) if "publish_time" in item else None,
                likes=item.get("likes", 0),
                comments=item.get("comments", 0),
                shares=item.get("shares", 0),
                duration_seconds=item.get("duration", 0),
                is_ad=item.get("is_ad", False),
                is_pinned=item.get("is_pinned", False),
            ))
        return videos[:max_count]

    async def close(self):
        await self.client.aclose()


# ── 开源 API 采集器（自部署 Douyin_TikTok_Download_API） ──
class OpenSourceCollector(BaseCollector):
    """对接自部署的 Douyin_TikTok_Download_API 开源服务"""

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.client = httpx.AsyncClient(base_url=self.base_url, timeout=30.0)

    async def resolve_account(self, raw_input: str) -> AccountInfo:
        """调用开源API获取用户主页信息"""
        # 1. 先尝试解析输入（支持链接/抖音号/sec_user_id）
        sec_user_id = await self._resolve_sec_user_id(raw_input)
        # 2. 获取用户主页信息
        resp = await self.client.get("/api/douyin/web/handler_user_profile", params={"sec_user_id": sec_user_id})
        resp.raise_for_status()
        body = resp.json()
        data = body.get("data", {}) or body
        user = data.get("user", {})
        return AccountInfo(
            account_id=sec_user_id,
            account_name=user.get("nickname", raw_input),
            account_avatar=user.get("avatar_larger", {}).get("url_list", [""])[0]
                          or user.get("avatar_thumb", {}).get("url_list", [""])[0]
                          or "",
            account_desc=user.get("signature", "") or user.get("desc", ""),
            follower_count=user.get("follower_count", 0),
        )

    async def fetch_videos(self, account_id: str, max_count: int = 30) -> list[VideoRaw]:
        """获取用户主页作品列表"""
        videos = []
        max_cursor = 0
        has_more = True

        while has_more and len(videos) < max_count:
            resp = await self.client.get(
                "/api/douyin/web/fetch_user_post_videos",
                params={"sec_user_id": account_id, "count": min(30, max_count - len(videos)), "max_cursor": max_cursor},
            )
            resp.raise_for_status()
            body = resp.json()
            data = body.get("data", {}) or body
            aweme_list = data.get("aweme_list", []) or []

            for item in aweme_list:
                if len(videos) >= max_count:
                    break
                video = self._parse_aweme(item)
                if video:
                    videos.append(video)

            max_cursor = data.get("max_cursor", 0)
            has_more = data.get("has_more", False)

        # 并行获取每条视频的ASR文本
        await self._enrich_asr_texts(videos)
        return videos

    def _parse_aweme(self, item: dict) -> VideoRaw | None:
        """解析单条视频数据结构"""
        if item.get("is_ad") or item.get("status", {}).get("is_delete"):
            return None

        video_id = item.get("aweme_id", "") or item.get("id", "")
        if not video_id:
            return None

        return VideoRaw(
            video_id=video_id,
            title=item.get("desc", "") or item.get("title", ""),
            description="",
            asr_text="",  # 后面单独获取
            publish_time=datetime.fromtimestamp(item.get("create_time", 0)) if item.get("create_time") else None,
            likes=item.get("statistics", {}).get("digg_count", 0),
            comments=item.get("statistics", {}).get("comment_count", 0),
            shares=item.get("statistics", {}).get("share_count", 0),
            duration_seconds=item.get("video", {}).get("duration", 0) or 0,
            is_ad=item.get("is_ad", False),
            is_pinned=item.get("is_top", False),
        )

    async def _enrich_asr_texts(self, videos: list[VideoRaw]):
        """批量获取视频ASR文本（混合解析接口）"""
        sem = asyncio.Semaphore(5)  # 控制并发

        async def fetch_asr(v: VideoRaw):
            async with sem:
                try:
                    url = f"https://www.douyin.com/video/{v.video_id}"
                    resp = await self.client.get(
                        "/api/hybrid/video_data",
                        params={"url": url, "minimal": True},
                    )
                    resp.raise_for_status()
                    body = resp.json()
                    result = body.get("data", {}) or body
                    hybrid_text = result.get("hybrid_text", {})
                    if hybrid_text:
                        v.asr_text = hybrid_text.get("text", "") or hybrid_text.get("desc", "")
                    if not v.asr_text:
                        v.asr_text = result.get("desc", "")
                except Exception:
                    pass

        await asyncio.gather(*[fetch_asr(v) for v in videos])

    async def _resolve_sec_user_id(self, raw_input: str) -> str:
        """解析输入为 sec_user_id（支持链接/抖音号）"""
        if "douyin.com" in raw_input or "tiktok.com" in raw_input:
            resp = await self.client.get(
                "/api/douyin/web/get_sec_user_id",
                params={"url": raw_input},
            )
            resp.raise_for_status()
            body = resp.json()
            data = body.get("data", raw_input)
            return data if isinstance(data, str) else raw_input

        # 纯抖音号（unique_id）→ 构造搜索链接解析
        import re
        if re.match(r"^[\w\u4e00-\u9fff]+$", raw_input):
            search_url = f"https://www.douyin.com/search/{raw_input}?type=user"
            try:
                resp = await self.client.get(
                    "/api/douyin/web/get_sec_user_id",
                    params={"url": search_url},
                )
                resp.raise_for_status()
                body = resp.json()
                data = body.get("data", raw_input)
                if isinstance(data, str) and len(data) > 10:
                    return data
            except Exception:
                pass

        return raw_input  # 兜底：假设直接输入的是 sec_user_id

    async def close(self):
        await self.client.aclose()


# ── 工厂函数 ──
def create_collector() -> BaseCollector:
    """根据配置创建采集器实例

    优先级：
    1. COLLECTOR_API_KEY + COLLECTOR_BASE_URL 有值 → ThirdPartyCollector（第三方商业API）
    2. OPENSOURCE_COLLECTOR_URL 有值 → OpenSourceCollector（自部署开源API）
    3. 都为空 → MockCollector（开发测试）
    """
    if settings.COLLECTOR_API_KEY and settings.COLLECTOR_BASE_URL:
        return ThirdPartyCollector()
    if settings.OPENSOURCE_COLLECTOR_URL:
        return OpenSourceCollector(settings.OPENSOURCE_COLLECTOR_URL)
    return MockCollector()
