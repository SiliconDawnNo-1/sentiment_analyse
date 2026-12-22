from typing import Any, Dict

from engines.common.research_graph_runtime import ResearchNode

class BaseSectionSummaryNode(ResearchNode):
    system_prompt: str = ""
    user_prompt_template: str = ""
    fallback_body: str = "【本章内容生成失败：大模型调用异常，无法产出章节正文】"
    max_rendered_evidence: int = 8

    async def __call__(self, state: dict[str, Any]) -> Dict[str, Any]:
        pass
