from typing import Any

from engines.common.section_summary import BaseSectionSummaryNode
from engines.prompts.media import MEDIA_SECTION_SUMMARY_SYSTEM_PROMPT

MEDIA_FALLBACK_BODY = (
    "【数据缺口】该章节未在公域网页数据源检索到相关公开信息，"
    "受限于网页检索结果，本章节暂无有效分析结论。"
)

class SectionSummaryNode(BaseSectionSummaryNode):
    system_prompt = MEDIA_SECTION_SUMMARY_SYSTEM_PROMPT
    fallback_body = MEDIA_FALLBACK_BODY
    max_rendered_evidence: int = 8

    def _retrieval_text(self, state: dict[str, Any], cursor: int) -> str:
        chapter_actual_search_log: str = state["section_queries"][cursor]
        return chapter_actual_search_log
