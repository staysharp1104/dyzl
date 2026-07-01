"""数据模型 —— Task & DistillResult"""

from __future__ import annotations

import datetime
from uuid import uuid4

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.sqlite import JSON
from sqlalchemy.orm import relationship

from app.database import Base


class Task(Base):
    __tablename__ = "tasks"

    id: str = Column(String(36), primary_key=True, default=lambda: uuid4().hex)
    account_id: str = Column(String(200), nullable=False, index=True)
    account_name: str = Column(String(100), nullable=True)
    account_avatar: str = Column(String(500), nullable=True)
    account_desc: str = Column(String(1000), nullable=True)
    max_videos: int = Column(Integer, default=30)
    analysis_template: str = Column(String(50), default="general")  # general / knowledge / viral

    # 状态机: pending -> collecting -> cleaning -> distilling -> completed / failed
    status: str = Column(String(20), default="pending", index=True)
    progress_percent: float = Column(Float, default=0.0)
    current_stage: str = Column(String(100), default="")
    collected_count: int = Column(Integer, default=0)
    error_message: str = Column(Text, nullable=True)
    collected_videos_preview: list = Column(JSON, nullable=True)  # 采集预览快照

    created_at: datetime.datetime = Column(DateTime, default=datetime.datetime.utcnow)
    completed_at: datetime.datetime = Column(DateTime, nullable=True)

    result: DistillResult = relationship(
        "DistillResult", back_populates="task", uselist=False, cascade="all, delete-orphan",
    )


class DistillResult(Base):
    """5维度蒸馏结果"""
    __tablename__ = "distill_results"

    id: str = Column(String(36), primary_key=True, default=lambda: uuid4().hex)
    task_id: str = Column(String(36), ForeignKey("tasks.id", ondelete="CASCADE"), unique=True, nullable=False)
    task: Task = relationship("Task", back_populates="result")

    # 5个维度的结构化 JSON
    profile: dict = Column(JSON, nullable=True)              # 账号定位
    content_framework: dict = Column(JSON, nullable=True)    # 内容体系框架
    knowledge_base: dict = Column(JSON, nullable=True)       # 核心知识库
    viral_patterns: dict = Column(JSON, nullable=True)       # 爆款规律
    strategy: dict = Column(JSON, nullable=True)             # 运营策略

    raw_videos: list = Column(JSON, nullable=True)           # 原始采集数据快照

    created_at: datetime.datetime = Column(DateTime, default=datetime.datetime.utcnow)
