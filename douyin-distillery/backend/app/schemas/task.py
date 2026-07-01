"""Pydantic 请求/响应 Schema"""

from __future__ import annotations

import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ── 创建任务 ──
class TaskCreate(BaseModel):
    account_id: str = Field(..., min_length=1, max_length=200, description="抖音号/分享链接")
    max_videos: int = Field(default=30, ge=10, le=50, description="采集视频数量上限")
    analysis_template: str = Field(default="general", pattern=r"^(general|knowledge|viral)$")


# ── 任务摘要（列表用） ──
class TaskSummary(BaseModel):
    id: str
    account_id: str
    account_name: Optional[str] = None
    status: str
    progress_percent: float
    current_stage: str
    created_at: datetime.datetime

    model_config = {"from_attributes": True}


# ── 任务详情 ──
class TaskDetail(BaseModel):
    id: str
    account_id: str
    account_name: Optional[str] = None
    account_avatar: Optional[str] = None
    account_desc: Optional[str] = None
    max_videos: int
    analysis_template: str
    status: str
    progress_percent: float
    current_stage: str
    collected_count: int
    error_message: Optional[str] = None
    collected_videos_preview: Optional[list] = None
    created_at: datetime.datetime
    completed_at: Optional[datetime.datetime] = None

    model_config = {"from_attributes": True}


# ── 任务列表响应 ──
class TaskListResponse(BaseModel):
    tasks: list[TaskSummary]


# ── 创建任务响应 ──
class TaskCreateResponse(BaseModel):
    task_id: str
    status: str = "pending"
    created_at: datetime.datetime


# ── 蒸馏结果 ──
class PreviewVideoItem(BaseModel):
    video_id: str
    title: str
    likes: int
    comments: int
    shares: int
    publish_time: Optional[str] = None


class CollectionPreview(BaseModel):
    account_name: Optional[str] = None
    account_avatar: Optional[str] = None
    account_desc: Optional[str] = None
    videos: list[PreviewVideoItem]


class DistillResultResponse(BaseModel):
    task_id: str
    account_name: Optional[str] = None
    account_avatar: Optional[str] = None
    account_desc: Optional[str] = None
    profile: Optional[dict] = None
    content_framework: Optional[dict] = None
    knowledge_base: Optional[dict] = None
    viral_patterns: Optional[dict] = None
    strategy: Optional[dict] = None
    raw_video_count: int = 0

    model_config = {"from_attributes": True}
