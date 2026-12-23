import json
from typing import Any

from langchain_core.prompts import PromptTemplate
from loguru import logger

from engines.common.research_graph_runtime import ResearchNode
from engines.contracts.agent_rules import ROLE_INFOS
from engines.contracts.section_definitions import (
    SECTION_DEFINITIONS,
    get_section_definitions_for_role,
)
from engines.media_agent.search_plan_schema import MediaSearchPlanOutput
from engines.media_agent.state import MediaAgentState, MediaSectionState
from engines.media_agent.web_search import SEARCH_TOOL_DESCRIPTIONS
from engines.prompts.media import (
    MEDIA_SEARCH_PLAN_SYSTEM_PROMPT,
    MEDIA_SEARCH_PLAN_USER_PROMPT,
)

class SearchPlanningNode(ResearchNode):

    async def __call__(self, state: MediaAgentState) -> dict[str, Any]:
        role = state["role"]
        role_info = ROLE_INFOS[role]
        research_topic = state["query"]
        logger.info(f"【{role_info.agent_name}】搜索规划节点开始执行，研究主题={research_topic}")

        plan_output = await self._generate_search_plan(research_topic)

        sections: list[MediaSectionState] = [
            {
                "section_key": section_def.key,
                "title": section_def.title,
                "search_tool": plan_item.search_tool,
                "search_keywords": [kw.strip() for kw in plan_item.search_keywords],
            }
            for section_def, plan_item in zip(
                list(SECTION_DEFINITIONS.values()),
                plan_output.sections
            )
        ]

        logger.info(f"【{role_info.agent_name}】搜索规划完成，共生成{len(sections)}个章节搜索策略配置")
        return {"sections": sections}

    async def _generate_search_plan(self, research_topic: str) -> MediaSearchPlanOutput:
        tool_desc_list = [
            {"name": tool_name, "description": desc}
            for tool_name, desc in SEARCH_TOOL_DESCRIPTIONS.items()
        ]
        media_section_defs = get_section_definitions_for_role("media")

        user_prompt = PromptTemplate.from_template(MEDIA_SEARCH_PLAN_USER_PROMPT).format(
            research_topic=research_topic,
            section_contexts=json.dumps(media_section_defs, ensure_ascii=False, indent=2),
            search_tools=json.dumps(tool_desc_list, ensure_ascii=False, indent=2)
        )

        structured_result = await self.context.llm_client.generate_object(
            system_prompt=MEDIA_SEARCH_PLAN_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            object_model=MediaSearchPlanOutput
        )
        return structured_result
