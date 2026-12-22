from typing import Generic, TypeVar
from typing_extensions import NotRequired, TypedDict
from engines.contracts.agent_rules import ROLE_KEY

class SectionState(TypedDict):
    section_key: str
    title: str
    body: NotRequired[str]

SectionStateT = TypeVar("SectionStateT", bound=SectionState)

class ResearchGraphState(TypedDict, Generic[SectionStateT]):
    task_id: str
    query: str
    role: ROLE_KEY
    sections: list[SectionStateT]
    cursor: int
    final_report: str
