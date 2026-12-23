from typing import Any

from langgraph.graph import END, START, StateGraph

from engines.host_agent.nodes import HostNodes
from engines.host_agent.section_judge import HostSectionJudge
from engines.host_agent.state import HostState

def build_graph(section_judge: HostSectionJudge) -> Any:
    nodes = HostNodes(section_judge)
    graph = StateGraph(HostState)

    graph.add_node("collect_agent_output", nodes.collect_agent_output)
    graph.add_node("generate_section_judgement", nodes.generate_section_judgement)
    graph.add_node("apply_section_judgement", nodes.apply_section_judgement)
    graph.add_node("save_judgements", nodes.save_judgements)

    graph.add_edge(START, "collect_agent_output")

    graph.add_conditional_edges(
        "collect_agent_output",
        _route_after_output_collection,
        {
            "ready": "generate_section_judgement",
            "waiting": END,
        },
    )

    graph.add_edge("generate_section_judgement", "apply_section_judgement")

    graph.add_conditional_edges(
        "apply_section_judgement",
        _route_after_judgement,
        {
            "save": "save_judgements",
            "waiting": END,
        },
    )

    graph.add_edge("save_judgements", END)

    return graph.compile()

def _route_after_output_collection(state: HostState) -> str:
    if state["section_pair_store"].has_ready_pair():
        return "ready"
    return "waiting"

def _route_after_judgement(state: HostState) -> str:
    if state["section_pair_store"].all_sections_judged():
        return "save"
    return "waiting"
