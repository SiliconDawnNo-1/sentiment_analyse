from dataclasses import dataclass
from typing import Literal, Any

@dataclass(frozen=True)
class AgentSectionOutput:
    source: Literal["insight", "media"]
    section_key: str
    body: str

    @classmethod
    def from_section_ready_event(
            cls,
            event_payload: dict[str, Any]
    ) -> "AgentSectionOutput":
        return cls(
            source=event_payload["source"],
            section_key=event_payload["section_key"],
            body=event_payload["body"]
        )

@dataclass(frozen=True)
class AgentSectionPair:
    section_key: str
    title: str
    insight: AgentSectionOutput
    media: AgentSectionOutput
