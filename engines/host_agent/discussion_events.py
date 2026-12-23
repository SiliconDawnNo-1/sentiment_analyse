from engines.common.events import HostDiscussionMessageEvent
from engines.contracts.judgement import SectionJudgement
from engines.host_agent.models import AgentSectionOutput

def build_agent_discussion_event(
        task_id: str,
        output: AgentSectionOutput,
) -> HostDiscussionMessageEvent:
    return HostDiscussionMessageEvent(
        task_id=task_id,
        source=output.source,
        content=output.body[:2000],
        section_key=output.section_key,
    )

def build_judgement_discussion_event(
        task_id: str,
        judgement: SectionJudgement,
) -> HostDiscussionMessageEvent:
    return HostDiscussionMessageEvent(
        task_id=task_id,
        source="host",
        content=judgement.content,
        section_key=judgement.section_key,
    )
