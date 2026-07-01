"""文件导出服务 —— Markdown + Excel"""

from __future__ import annotations

import io
from datetime import datetime

from openpyxl import Workbook

from app.models.task import DistillResult


class Exporter:

    @staticmethod
    def to_markdown(result: DistillResult, account_name: str) -> str:
        """生成结构化 Markdown 报告"""
        lines = [f"# {account_name} 内容蒸馏分析报告", f"*生成时间：{datetime.utcnow().isoformat()}*", ""]

        # 维度1: 账号定位
        lines.append("## 一、账号定位")
        if result.profile:
            p = result.profile
            lines.append(f"- **人设标签**：{', '.join(p.get('persona_tags', []) or ['无'])}")
            lines.append(f"- **目标受众**：{p.get('target_audience', '无')}")
            lines.append(f"- **核心价值主张**：{p.get('value_proposition', '无')}")
            lines.append(f"- **垂直赛道**：{p.get('niche', '无')}")
            lines.append(f"- **变现路径**：{p.get('monetization_path', '无')}")
        lines.append("")

        # 维度2: 内容体系
        lines.append("## 二、内容体系框架")
        if result.content_framework:
            categories = result.content_framework.get("categories", []) or []
            for cat in categories:
                name = cat.get("name", "未分类")
                pct = cat.get("percentage", "")
                lines.append(f"### {name} ({pct}%)")
                sub = cat.get("sub_topics", [])
                if sub:
                    lines.append(f"- 选题方向：{'、'.join(sub)}")
                tmpl = cat.get("template", "")
                if tmpl:
                    lines.append(f"- 内容模板：{tmpl}")
        lines.append("")

        # 维度3: 核心知识
        lines.append("## 三、核心知识库")
        if result.knowledge_base:
            topics = result.knowledge_base.get("topics", []) or []
            for i, topic in enumerate(topics, 1):
                lines.append(f"### {i}. {topic.get('name', '未分类')}")
                for point in topic.get("points", []) or []:
                    lines.append(f"- {point.get('text', '')}")
            quotes = result.knowledge_base.get("quotes", []) or []
            if quotes:
                lines.append("\n### 金句摘录")
                for q in quotes:
                    lines.append(f"> {q.get('text', '')}")
        lines.append("")

        # 维度4: 爆款规律
        lines.append("## 四、爆款规律")
        if result.viral_patterns:
            vp = result.viral_patterns
            prefs = vp.get("topic_preferences", []) or []
            if prefs:
                lines.append(f"- **选题偏好**：{'、'.join(prefs)}")
            formulas = vp.get("title_formulas", []) or []
            for f in formulas:
                lines.append(f"- **标题公式**：{f.get('pattern', '')}（示例：{f.get('example', '无')}）")
        lines.append("")

        # 维度5: 运营策略
        lines.append("## 五、运营策略")
        if result.strategy:
            s = result.strategy
            lines.append(f"- **更新频率**：{s.get('frequency', '无')}")
            lines.append(f"- **发布时间**：{s.get('posting_time', '无')}")
            lines.append(f"- **互动策略**：{s.get('interaction_strategy', '无')}")
            lines.append(f"- **变现路径**：{s.get('monetization', '无')}")
        lines.append("")

        lines.append("---")
        lines.append(f"*共采集 {len(result.raw_videos) if result.raw_videos else 0} 条视频进行分析*")
        return "\n".join(lines)

    @staticmethod
    def to_excel(result: DistillResult) -> io.BytesIO:
        """生成知识点清单 Excel 文件"""
        wb = Workbook()
        ws = wb.active
        ws.title = "知识点清单"
        ws.append(["分类", "知识点", "来源视频", "出现频次"])

        if result.knowledge_base:
            topics = result.knowledge_base.get("topics", []) or []
            for topic in topics:
                for point in topic.get("points", []) or []:
                    video_refs = point.get("video_refs", []) or []
                    ref_str = ", ".join(f"#{v + 1}" for v in video_refs) if video_refs else ""
                    ws.append([
                        topic.get("name", ""),
                        point.get("text", ""),
                        ref_str,
                        point.get("frequency", 1),
                    ])

        # 设置列宽
        ws.column_dimensions["A"].width = 20
        ws.column_dimensions["B"].width = 60
        ws.column_dimensions["C"].width = 20
        ws.column_dimensions["D"].width = 12

        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        return output
