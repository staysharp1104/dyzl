"""结果查询与导出路由"""

from __future__ import annotations
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response, StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.task import Task, DistillResult
from app.schemas.task import CollectionPreview, DistillResultResponse, PreviewVideoItem
from app.services.exporter import Exporter

router = APIRouter(tags=["results"])


@router.get("/tasks/{task_id}/preview", response_model=CollectionPreview)
async def get_collection_preview(task_id: str, db: AsyncSession = Depends(get_db)):
    """获取采集预览数据"""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    if task.status not in ("preview", "distilling", "cleaning"):
        raise HTTPException(status_code=400, detail="当前状态无可预览的采集数据")
    if not task.collected_videos_preview:
        raise HTTPException(status_code=404, detail="无采集预览数据")

    videos = [
        PreviewVideoItem(
            video_id=d.get("video_id", ""),
            title=d.get("title", ""),
            likes=d.get("likes", 0),
            comments=d.get("comments", 0),
            shares=d.get("shares", 0),
            publish_time=d.get("publish_time", None),
        )
        for d in task.collected_videos_preview
    ]
    return CollectionPreview(
        account_name=task.account_name,
        account_avatar=task.account_avatar,
        account_desc=task.account_desc,
        videos=videos,
    )


@router.get("/results/{task_id}", response_model=DistillResultResponse)
async def get_result(task_id: str, db: AsyncSession = Depends(get_db)):
    """获取任务蒸馏结果"""
    result = await db.execute(
        select(Task).where(Task.id == task_id).options(selectinload(Task.result))
    )
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    if task.status != "completed":
        raise HTTPException(status_code=400, detail="任务尚未完成")
    if not task.result:
        raise HTTPException(status_code=404, detail="蒸馏结果不存在")

    dr = task.result
    return DistillResultResponse(
        task_id=task.id,
        account_name=task.account_name,
        account_avatar=task.account_avatar,
        account_desc=task.account_desc,
        profile=dr.profile,
        content_framework=dr.content_framework,
        knowledge_base=dr.knowledge_base,
        viral_patterns=dr.viral_patterns,
        strategy=dr.strategy,
        raw_video_count=len(dr.raw_videos) if dr.raw_videos else 0,
    )


@router.get("/export/{task_id}")
async def export_result(task_id: str, format: str = "md", db: AsyncSession = Depends(get_db)):
    """导出蒸馏结果（Markdown / Excel）"""
    result = await db.execute(
        select(Task).where(Task.id == task_id).options(selectinload(Task.result))
    )
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    if task.status != "completed" or not task.result:
        raise HTTPException(status_code=400, detail="任务尚未完成或无结果")

    account_name = task.account_name or task.account_id
    safe_filename = quote(account_name)

    if format == "md":
        content = Exporter.to_markdown(task.result, account_name)
        filename = f"{account_name}_蒸馏分析报告.md"
        return Response(
            content=content,
            media_type="text/markdown; charset=utf-8",
            headers={"Content-Disposition": f"attachment; filename*=UTF-8''{safe_filename}_%E8%92%B8%E9%A6%8F%E5%88%86%E6%9E%90%E6%8A%A5%E5%91%8A.md"},
        )
    elif format == "xlsx":
        content = Exporter.to_excel(task.result)
        filename = f"{account_name}_知识点清单.xlsx"
        return StreamingResponse(
            content,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename*=UTF-8''{safe_filename}_%E7%9F%A5%E8%AF%86%E7%82%B9%E6%B8%85%E5%8D%95.xlsx"},
        )
    else:
        raise HTTPException(status_code=400, detail="不支持的导出格式，仅支持 md / xlsx")
