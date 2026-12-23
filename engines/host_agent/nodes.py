import json
from typing import Any, List

from loguru import logger

from engines.common.events import HostDiscussionMessageEvent
from engines.common.reports import get_output_dir, save_report
from engines.contracts.agent_rules import role_display_name
from engines.contracts.judgement import SectionJudgement
from engines.host_agent.models import AgentSectionOutput, AgentSectionPair
from engines.host_agent.section_judge import HostSectionJudge
from engines.host_agent.section_pair_store import SectionPairStore
from engines.host_agent.discussion_events import (
    build_agent_discussion_event,
    build_judgement_discussion_event
)
from engines.host_agent.state import HostState

class HostNodes:

    def __init__(self,section_judge:HostSectionJudge):
        self._section_judge = section_judge

    async def collect_agent_output(self,state:HostState)->dict[str,Any]:
        agent_output:AgentSectionOutput = AgentSectionOutput.from_section_ready_event(event_payload=state['event_payload'])
        state['section_pair_store'].store_output(agent_output)
        discussion_events = [
            build_agent_discussion_event(state['task_id'],agent_output)
        ]
        host_name  = role_display_name("host")
        logger.info(
            f"【{host_name}】收到章节就绪事件 "
            f"章节={agent_output.section_key} 来源={agent_output.source}"
        )
        return {
            "section_pair_store": state["section_pair_store"],
            "discussion_events": discussion_events,
        }

    async def generate_section_judgement(self,state:HostState)->dict[str,Any]:
        section_pair:AgentSectionPair = state['section_pair_store'].get_ready_pair()
        host_name = role_display_name("host")
        logger.info(
            f"【{host_name}】双 Agent 章节已齐备，开始研判 "
            f"章节={section_pair.section_key}"
        )
        section_judgement:SectionJudgement = await self._section_judge.judge_section(section_pair)

        return {"section_judgement": section_judgement}

    async def apply_section_judgement(
            self,
            state: HostState,
    ) -> dict[str, Any]:
        section_judgement:SectionJudgement = state['section_judgement']
        state['section_pair_store'].mark_judged(section_judgement.section_key)
        judgements = [*state["judgements"], section_judgement]

        discussion_events = [
            *state["discussion_events"],
            build_judgement_discussion_event(
                state["task_id"],
                section_judgement,
            ),
        ]
        logger.info(
            f"【{role_display_name('host')}】章节研判完成 "
            f"章节={section_judgement.section_key}"
        )
        return {
            "section_pair_store": state["section_pair_store"],
            "judgements": judgements,
            "discussion_events": discussion_events,
        }

    async def save_judgements(self, state: HostState) -> dict[str, Any]:
        output_dir = get_output_dir(state["task_id"], "host")

        structured_content = json.dumps(
            [judgement.model_dump() for judgement in state["judgements"]],
            ensure_ascii=False,
            indent=2,
        )
        json_path = save_report(
            output_dir,
            "judgements.json",
            structured_content,
        )
        logger.info(f"Host 结构化研判已保存 {json_path}")
        return {}
