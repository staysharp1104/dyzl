"""异步任务编排 —— 采集→预览→清洗→蒸馏 分阶段管理"""

from __future__ import annotations

import asyncio
import json
import logging
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session_factory
from app.models.task import Task, DistillResult
from app.services.collector import create_collector, BaseCollector, VideoRaw
from app.services.cleaner import cleaner
from app.services.distiller import Distiller

logger = logging.getLogger(__name__)


async def update_task_status(
    task_id: str,
    status: str,
    progress: float,
    stage: str = "",
    collected: int | None = None,
    error: str | None = None,
):
    """更新任务状态到数据库"""
    try:
        async with async_session_factory() as session:
            result = await session.execute(select(Task).where(Task.id == task_id))
            task = result.scalar_one_or_none()
            if not task:
                return
            task.status = status
            task.progress_percent = progress
            task.current_stage = stage
            if collected is not None:
                task.collected_count = collected
            if error:
                task.error_message = error
            if status == "completed":
                task.completed_at = datetime.utcnow()
            await session.commit()
    except Exception as e:
        logger.error(f"Failed to update task status: {e}")


# ── VideoRaw 序列化辅助 ──

def video_raw_to_dict(v: VideoRaw) -> dict:
    return {
        "video_id": v.video_id,
        "title": v.title,
        "description": v.description,
        "asr_text": v.asr_text,
        "publish_time": v.publish_time.isoformat() if v.publish_time else None,
        "likes": v.likes,
        "comments": v.comments,
        "shares": v.shares,
        "duration_seconds": v.duration_seconds,
        "is_ad": v.is_ad,
        "is_pinned": v.is_pinned,
    }


def video_raw_from_dict(d: dict) -> VideoRaw:
    return VideoRaw(
        video_id=d["video_id"],
        title=d.get("title", ""),
        description=d.get("description", ""),
        asr_text=d.get("asr_text", ""),
        publish_time=datetime.fromisoformat(d["publish_time"]) if d.get("publish_time") else None,
        likes=d.get("likes", 0),
        comments=d.get("comments", 0),
        shares=d.get("shares", 0),
        duration_seconds=d.get("duration_seconds", 0),
        is_ad=d.get("is_ad", False),
        is_pinned=d.get("is_pinned", False),
    )


# ── 阶段1：采集 ──

async def run_collection_pipeline(task_id: str):
    """
    采集阶段：解析账号 → 获取视频列表 → 保存预览快照
    完成后状态 = "preview"，等待用户确认开始蒸馏
    """
    logger.info(f"Starting collection pipeline for task {task_id}")
    collector: BaseCollector | None = None

    try:
        async with async_session_factory() as session:
            result = await session.execute(select(Task).where(Task.id == task_id))
            task = result.scalar_one_or_none()
            if not task:
                logger.error(f"Task {task_id} not found")
                return
            account_id = task.account_id
            max_videos = task.max_videos

        collector = create_collector()

        await update_task_status(task_id, "collecting", 10, "正在解析账号信息...")
        account_info = await collector.resolve_account(account_id)

        # 回填账号信息
        async with async_session_factory() as session:
            result = await session.execute(select(Task).where(Task.id == task_id))
            t = result.scalar_one()
            t.account_name = account_info.account_name
            t.account_avatar = account_info.account_avatar
            t.account_desc = account_info.account_desc
            await session.commit()

        await update_task_status(task_id, "collecting", 25, f"正在采集视频数据...", collected=0)
        videos = await collector.fetch_videos(account_info.account_id, max_videos)

        if not videos:
            await update_task_status(task_id, "failed", 0, "未采集到任何视频，请检查账号有效性", error="empty_videos")
            return

        # 保存到预览字段（含完整采集数据，供后续蒸馏阶段恢复）
        preview_data = [video_raw_to_dict(v) for v in videos]
        async with async_session_factory() as session:
            result = await session.execute(select(Task).where(Task.id == task_id))
            t = result.scalar_one()
            t.collected_count = len(videos)
            t.collected_videos_preview = preview_data
            await session.commit()

        await update_task_status(
            task_id, "preview", 45,
            f"已采集 {len(videos)} 条视频，请确认后开始分析",
            collected=len(videos),
        )

    except Exception as e:
        logger.exception(f"Collection pipeline failed for task {task_id}")
        await update_task_status(task_id, "failed", 0, str(e), error=str(e))
    finally:
        if collector and hasattr(collector, "close"):
            await collector.close()


# ── 阶段2：蒸馏（清洗+AI分析） ──

async def run_distillation_pipeline(task_id: str):
    """
    蒸馏阶段：从预览快照恢复数据 → 逐条清洗(含进度) → 5维度并行蒸馏(含进度) → 保存结果
    由用户点击"确认蒸馏"后触发
    """
    logger.info(f"Starting distillation pipeline for task {task_id}")

    try:
        async with async_session_factory() as session:
            result = await session.execute(select(Task).where(Task.id == task_id))
            task = result.scalar_one_or_none()
            if not task:
                logger.error(f"Task {task_id} not found")
                return
            preview_data = task.collected_videos_preview
            template = task.analysis_template
            if not preview_data:
                await update_task_status(task_id, "failed", 0, "未找到采集数据，请重新创建任务", error="no_preview")
                return

        # 恢复 VideoRaw 对象
        videos = [video_raw_from_dict(d) for d in preview_data]
        n = len(videos)

        # ── Step 2: 清洗（逐条进度） ──
        await update_task_status(task_id, "cleaning", 50, f"正在清洗文本（0/{n}）...")
        cleaned_videos = []
        for i, v in enumerate(videos):
            cv = cleaner.clean_video_text(v)
            cleaned_videos.append(cv)
            if (i + 1) % 5 == 0 or i == n - 1:
                pct = 50 + (i + 1) / n * 20  # 50% → 70%
                await update_task_status(task_id, "cleaning", pct, f"正在清洗文本（{i+1}/{n}）...")
        await update_task_status(task_id, "cleaning", 70, f"清洗完成，共 {n} 条有效视频")

        # ── Step 3: 蒸馏（5维度逐一进度） ──
        distiller = Distiller()
        dims = [
            ("账号定位", distiller.distill_profile),
            ("内容体系", distiller.distill_framework),
            ("核心知识", distiller.distill_knowledge),
            ("爆款规律", distiller.distill_viral),
            ("运营策略", distiller.distill_strategy),
        ]
        results = {}
        for idx, (label, method) in enumerate(dims):
            pct = 72 + idx * 4  # 72% → 88%
            await update_task_status(task_id, "distilling", pct, f"AI 分析中（{label}）...")
            results[label] = await method(cleaned_videos, template)

        await update_task_status(task_id, "distilling", 90, "AI 分析完成，正在整合结果...")

        # ── Step 4: 保存结果 ──
        async with async_session_factory() as session:
            result = await session.execute(select(Task).where(Task.id == task_id))
            t = result.scalar_one()

            raw_videos_simple = [
                {
                    "video_id": v.video_id,
                    "title": v.title,
                    "likes": v.likes,
                    "comments": v.comments,
                    "shares": v.shares,
                    "publish_time": v.publish_time.isoformat() if v.publish_time else None,
                }
                for v in videos
            ]

            dr = DistillResult(
                task_id=task_id,
                profile=results["账号定位"],
                content_framework=results["内容体系"],
                knowledge_base=results["核心知识"],
                viral_patterns=results["爆款规律"],
                strategy=results["运营策略"],
                raw_videos=raw_videos_simple,
            )
            session.add(dr)
            await session.commit()

        await update_task_status(task_id, "completed", 100, "分析完成")

    except Exception as e:
        logger.exception(f"Distillation pipeline failed for task {task_id}")
        await update_task_status(task_id, "failed", 0, str(e), error=str(e))
