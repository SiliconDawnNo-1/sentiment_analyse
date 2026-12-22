from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable, Any

from engines.common.llm import LLMClient
from engines.contracts.agent_rules import ROLE_KEY

@dataclass(slots=True)
class ProgressUpdate:

    status: str
    message: str
    progress_pct: int

ProgressCallback = Callable[[ProgressUpdate], None]

@dataclass(slots=True)
class ResearchRunContext:

    task_id: str
    role: ROLE_KEY
    llm_client: LLMClient
    output_dir: str
    progress_callback: (
        ProgressCallback | None
    )

    def report_progress(self, status: str, message: str, pct: int) -> None:
        if self.progress_callback:
            self.progress_callback(ProgressUpdate(status, message, pct))

async def handle_research_graph(
    context: ResearchRunContext,
    graph: Any,
    query: str,
):
    initial_state = {"task_id": context.task_id, "query": query, "role": context.role}
    await graph.ainvoke(initial_state)

def route_after_section_summary(state: dict[str, Any]) -> str:
    cursor = state.get("cursor", 0)
    sections = state.get("sections")
    return "next_section" if cursor < len(sections) else "all_done"

SECTION_SUMMARY_LOOP_MAPPING = {
    "next_section": "summarize_sections",
    "all_done": "generate_agent_report",
}

class ResearchNode(ABC):
    def __init__(self, context: ResearchRunContext) -> None:
        self.context = context

    @abstractmethod
    async def __call__(self, state: dict[str, Any]) -> dict[str, Any]:
        ...
