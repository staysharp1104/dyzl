"""任务 CRUD 路由"""

from __future__ import annotations

import datetime
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.task import Task, DistillResult
from app.schemas.task import (
    TaskCreate,
    TaskCreateResponse,
    TaskDetail,
    TaskListResponse,
    TaskSummary,
)
from app.tasks.pipeline import run_collection_pipeline, run_distillation_pipeline

router = APIRouter(tags=["tasks"])


@router.post("/tasks", response_model=TaskCreateResponse, status_code=201)
async def create_task(
    body: TaskCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """创建分析任务（后台启动采集流程，完成后等待确认再蒸馏）"""
    task = Task(
        id=uuid4().hex,
        account_id=body.account_id,
        max_videos=body.max_videos,
        analysis_template=body.analysis_template,
        status="pending",
        progress_percent=0.0,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    # 后台启动采集流程
    background_tasks.add_task(run_collection_pipeline, task.id)
    return TaskCreateResponse(
        task_id=task.id,
        status=task.status,
        created_at=task.created_at,
    )


@router.get("/tasks", response_model=TaskListResponse)
async def list_tasks(db: AsyncSession = Depends(get_db)):
    """获取所有任务列表（按创建时间倒序）"""
    result = await db.execute(select(Task).order_by(Task.created_at.desc()))
    tasks = result.scalars().all()
    return TaskListResponse(tasks=[TaskSummary.model_validate(t) for t in tasks])


@router.get("/tasks/{task_id}", response_model=TaskDetail)
async def get_task(task_id: str, db: AsyncSession = Depends(get_db)):
    """获取单个任务详情"""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return TaskDetail.model_validate(task)


@router.post("/tasks/{task_id}/distill", response_model=TaskCreateResponse)
async def start_distill(
    task_id: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """确认采集预览后，启动蒸馏流程"""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    if task.status != "preview":
        raise HTTPException(status_code=400, detail=f"当前状态不可蒸馏（{task.status}）")
    if not task.collected_videos_preview:
        raise HTTPException(status_code=400, detail="无采集数据，请重新创建任务")
    task.status = "distilling"
    task.progress_percent = 50.0
    task.current_stage = "准备开始分析..."
    await db.commit()
    background_tasks.add_task(run_distillation_pipeline, task_id)
    return TaskCreateResponse(
        task_id=task.id,
        status="distilling",
        created_at=task.created_at,
    )


@router.delete("/tasks/{task_id}", status_code=204)
async def delete_task(task_id: str, db: AsyncSession = Depends(get_db)):
    """删除任务及关联结果"""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    await db.delete(task)


@router.post("/tasks/{task_id}/retry", response_model=TaskCreateResponse)
async def retry_task(
    task_id: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """重置为待处理状态并重新启动采集"""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    task.status = "pending"
    task.progress_percent = 0.0
    task.current_stage = ""
    task.collected_count = 0
    task.collected_videos_preview = None
    task.error_message = None
    task.completed_at = None
    await db.commit()
    background_tasks.add_task(run_collection_pipeline, task_id)
    return TaskCreateResponse(
        task_id=task.id,
        status=task.status,
        created_at=task.created_at,
    )
