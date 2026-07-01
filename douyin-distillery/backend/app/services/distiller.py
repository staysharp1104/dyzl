"""AI 蒸馏引擎 —— 调用大模型 API，执行5维度结构化分析"""

from __future__ import annotations

import json
import logging
from typing import Optional

from openai import AsyncOpenAI

from app.config import settings
from app.services.cleaner import CleanedVideo
from app.services.prompt_templates import (
    PROFILE_SYSTEM,
    FRAMEWORK_SYSTEM,
    KNOWLEDGE_SYSTEM,
    VIRAL_SYSTEM,
    STRATEGY_SYSTEM,
    TEMPLATE_ADAPTERS,
    build_user_prompt,
)

logger = logging.getLogger(__name__)


class Distiller:
    """蒸馏引擎，负责调用 LLM API 进行5维度结构化分析"""

    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.LLM_API_KEY or "sk-placeholder",
            base_url=settings.LLM_BASE_URL,
        )
        self.model = settings.LLM_MODEL

    # ── 工具方法 ──
    def _aggregate_texts(self, videos: list[CleanedVideo], max_chars: int = 80000) -> str:
        """将所有视频文本聚合为一个大字符串，限制长度避免超出上下文"""
        parts = []
        for i, v in enumerate(videos):
            text = v.cleaned_text
            if len(text) > 3000:
                text = text[:3000] + "...[截断]"
            parts.append(f"[视频{i}] 标题：{v.title}\n内容：{text}\n")
        result = "\n".join(parts)
        return result[:max_chars]

    async def _call_llm(self, system: str, user_content: str, max_retries: int = 2) -> dict:
        """调用LLM并解析JSON结果，带重试机制"""
        for attempt in range(max_retries + 1):
            try:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user_content},
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.3,
                    max_tokens=4096,
                )
                content = response.choices[0].message.content
                if not content:
                    raise ValueError("Empty response from LLM")
                return json.loads(content)
            except Exception as e:
                logger.warning(f"LLM call failed (attempt {attempt + 1}): {e}")
                if attempt == max_retries:
                    return self._fallback_result(system)
        return self._fallback_result(system)

    def _fallback_result(self, system: str) -> dict:
        """LLM调用失败时的降级结果"""
        return {
            "_error": "LLM 分析失败，请检查 API 配置",
            "_note": "请设置有效的 LLM_API_KEY",
        }

    @staticmethod
    def _normalize_dimension(dimension: str, raw: dict) -> dict:
        """标准化LLM输出key名（兼容中文key → 前端期望的英文key）"""
        if not raw or "_error" in raw:
            return raw

        # 维度1: 账号定位
        if dimension == "profile":
            cn_to_en = {
                "人设标签": "persona_tags",
                "目标受众": "target_audience",
                "核心价值主张": "value_proposition",
                "垂直赛道": "niche",
                "变现路径": "monetization_path",
            }
            return {cn_to_en.get(k, k): v for k, v in raw.items()}

        # 维度2: 内容体系
        if dimension == "content_framework":
            # LLM有时会在外层包裹 content_framework
            data = raw.get("content_framework", raw)
            return data

        # 维度3: 核心知识库
        if dimension == "knowledge_base":
            result = {}
            topics = raw.get("topics", raw.get("core_knowledge", []))
            if topics:
                normalized = []
                for t in topics:
                    points = t.get("points", t.get("knowledge_points", []))
                    normalized.append({
                        "name": t.get("name", t.get("topic", "未分类")),
                        "points": points,
                    })
                result["topics"] = normalized
            quotes = raw.get("quotes", raw.get("golden_sentences", []))
            if quotes:
                result["quotes"] = quotes
            return result

        # 维度4: 爆款规律
        if dimension == "viral_patterns":
            data = raw.get("高互动视频共性模式", raw)
            cn_to_en = {
                "选题偏好": "topic_preferences",
                "标题公式": "title_formulas",
                "开头钩子类型": "hook_types",
                "内容节奏规律": "patterns",
                "案例视频标题": "case_videos",
            }
            return {cn_to_en.get(k, k): v for k, v in data.items()}

        # 维度5: 运营策略
        if dimension == "strategy":
            cn_to_en = {
                "更新频率": "frequency",
                "发布时间规律": "posting_time",
                "互动策略": "interaction_strategy",
                "系列内容规划": "series_planning",
                "变现路径": "monetization",
            }
            return {cn_to_en.get(k, k): v for k, v in raw.items()}

        return raw

    # ── 公共方法（供 pipeline 调用） ──
    def _build_prompt(self, videos: list[CleanedVideo], template: str, instruction: str) -> str:
        texts = self._aggregate_texts(videos)
        adapter = TEMPLATE_ADAPTERS.get(template, "")
        prompt = build_user_prompt(texts, adapter, video_count=len(videos))
        return prompt + "\n\n" + instruction

    async def distill_profile(self, videos: list[CleanedVideo], template: str) -> dict:
        """维度1：账号定位蒸馏"""
        prompt = self._build_prompt(videos, template,
            "请分析该账号的定位信息，包含：人设标签、目标受众、核心价值主张、垂直赛道、变现路径。")
        raw = await self._call_llm(PROFILE_SYSTEM, prompt)
        return self._normalize_dimension("profile", raw)

    async def distill_framework(self, videos: list[CleanedVideo], template: str) -> dict:
        """维度2：内容体系框架蒸馏"""
        prompt = self._build_prompt(videos, template,
            "请提取该账号的内容体系框架，包含：一级分类、二级选题、各分类占比、典型内容结构模板。")
        raw = await self._call_llm(FRAMEWORK_SYSTEM, prompt)
        return self._normalize_dimension("content_framework", raw)

    async def distill_knowledge(self, videos: list[CleanedVideo], template: str) -> dict:
        """维度3：核心知识库蒸馏"""
        prompt = self._build_prompt(videos, template,
            "请提取该账号的核心知识点，按主题归类，包含：知识点文本、来源视频索引、出现频次。同时提取金句。")
        raw = await self._call_llm(KNOWLEDGE_SYSTEM, prompt)
        return self._normalize_dimension("knowledge_base", raw)

    async def distill_viral(self, videos: list[CleanedVideo], template: str) -> dict:
        """维度4：爆款规律蒸馏"""
        prompt = self._build_prompt(videos, template,
            "请分析高互动视频的共性模式，包含：选题偏好、标题公式、开头钩子类型、内容节奏规律、互动引导方式。附带案例视频。")
        raw = await self._call_llm(VIRAL_SYSTEM, prompt)
        return self._normalize_dimension("viral_patterns", raw)

    async def distill_strategy(self, videos: list[CleanedVideo], template: str) -> dict:
        """维度5：运营策略蒸馏"""
        prompt = self._build_prompt(videos, template,
            "请推断该账号的运营策略，包含：更新频率、发布时间规律、互动策略、系列内容规划、变现路径。")
        raw = await self._call_llm(STRATEGY_SYSTEM, prompt)
        return self._normalize_dimension("strategy", raw)
