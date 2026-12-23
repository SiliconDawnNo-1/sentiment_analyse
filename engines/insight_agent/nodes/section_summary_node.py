import json
from typing import Any

from langchain_core.prompts import PromptTemplate
from loguru import logger

from engines.common.research_graph_runtime import ResearchNode
from engines.contracts.agent_rules import ROLE_INFOS
from engines.contracts.evidence import EvidenceRecord
from engines.prompts.shared import SECTION_SUMMARY_USER_PROMPT
from engines.contracts.section_definitions import find_section_definition
from engines.contracts.evidence import build_evidence_context, EvidenceContext

class BaseSectionSummaryNode(ResearchNode):
    system_prompt: str = ""
    user_prompt_template: str = SECTION_SUMMARY_USER_PROMPT
    max_rendered_evidence: int = 10
    fallback_body: str = ""

    async def __call__(self, state: dict[str, Any]) -> dict[str, Any]:
        role = state['role']
        role_info = ROLE_INFOS[role]
        logger.info(f"{role_info.agent_name} 开始按游标取章节证据包生成章节正文。")

        cursor = state.get("cursor", 0)
        sections = list(state.get("sections", []))
        if cursor >= len(sections):
            return {"sections": sections}

        section = sections[cursor]

        section_records = self._section_records(state, cursor)
        if not section_records:
            logger.info(f"【章节 {section.get('section_key')}】证据上下文为空,跳过生成。")
            section["body"] = self.fallback_body
        else:
            evidence_context = build_evidence_context(
                retrieval_text=self._retrieval_text(state),
                records=section_records,
                max_rendered=self.max_rendered_evidence,
            )
            section["body"] = await self._generate_section_body(
                state,
                section,
                evidence_context,
            )
        sections[cursor] = section

        logger.info(f"{role_info.agent_name} 按游标取章节证据包生成章节正文完成。")
        return {"sections": sections, "cursor": cursor + 1}

    def _section_records(self, state: dict[str, Any], cursor: int) -> list[EvidenceRecord]:
        section_records = state.get("section_evidence_records", [])
        if cursor >= len(section_records):
            return []
        return section_records[cursor]

    def _retrieval_text(self, state: dict[str, Any]) -> str:
        return state["query"]

    async def _generate_section_body(
            self,
            state: dict[str, Any],
            section: dict[str, Any],
            evidence_context: EvidenceContext,
    ) -> str:
        section_key = section["section_key"]
        section_definition = find_section_definition(section_key)

        section_context = {
            "title": section.get("title"),
            "section_key": section_key,
            "section_guidance": section_definition.section_guidance_for(state["role"])
        }

        user_prompt = PromptTemplate.from_template(template=self.user_prompt_template).format(
            retrieval_text=evidence_context.retrieval_text,
            section_context=json.dumps(section_context, ensure_ascii=False, indent=2),
            evidence_text=evidence_context.evidence_text,
        )

        body = await self.context.llm_client.generate_text(self.system_prompt, user_prompt)

        return body
