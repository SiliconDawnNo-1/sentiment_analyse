from engines.common.llm import LLMClient
from engines.common.research_graph_runtime import (
    ProgressCallback,
    ResearchRunContext,
    handle_research_graph,
)
from engines.contracts.agent_rules import ROLE_KEY
from engines.insight_agent.graph import build_graph

async def insight_agent_handler(
    task_id: str,
    query: str,
    role: ROLE_KEY,
    llm_client: LLMClient,
    output_dir: str,
    progress_callback: ProgressCallback | None = None,
) -> None:
    context = ResearchRunContext(
        task_id=task_id,
        role=role,
        llm_client=llm_client,
        output_dir=output_dir,
        progress_callback=progress_callback,
    )

    compiled_graph = build_graph(context)

    await handle_research_graph(
        context=context,
        graph=compiled_graph,
        query=query,
    )
