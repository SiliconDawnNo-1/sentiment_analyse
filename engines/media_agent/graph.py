from typing import Any
from langgraph.graph import END, START, StateGraph

from engines.common.agent_report_generation_node import AgentReportGenerationNode
from engines.common.report_persistence_node import ReportPersistenceNode
from engines.common.research_graph_runtime import (
    SECTION_SUMMARY_LOOP_MAPPING,
    ResearchRunContext,
    route_after_section_summary,
)
from engines.media_agent.nodes.section_search_node import SearchNode
from engines.media_agent.nodes.section_summary_node import SectionSummaryNode
from engines.media_agent.nodes.search_planning_node import SearchPlanningNode
from engines.media_agent.state import MediaAgentState

def build_graph(ctx: ResearchRunContext) -> Any:
    graph = StateGraph(MediaAgentState)

    graph.add_node("plan_search", SearchPlanningNode(ctx))
    graph.add_node("search", SearchNode(ctx))
    graph.add_node("summarize_sections", SectionSummaryNode(ctx))
    graph.add_node("generate_agent_report", AgentReportGenerationNode(ctx))
    graph.add_node("persist_agent_report", ReportPersistenceNode(ctx))

    graph.add_edge(START, "plan_search")
    graph.add_edge("plan_search", "search")
    graph.add_edge("search", "summarize_sections")

    graph.add_conditional_edges(
        source="summarize_sections",
        path=route_after_section_summary,
        path_map=SECTION_SUMMARY_LOOP_MAPPING,
    )

    graph.add_edge("generate_agent_report", "persist_agent_report")
    graph.add_edge("persist_agent_report", END)

    return graph.compile()
