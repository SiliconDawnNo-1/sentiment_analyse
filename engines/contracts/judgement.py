from pydantic import BaseModel, Field

def format_markdown_list(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items) or "- 暂无"

def render_judgement_markdown(judgement: "SectionJudgement") -> str:
    heading_level = "#" * 3
    blocks = [
        judgement.host_judgement or "暂无研判",
        f"{heading_level} 双方一致观点\n"
        f"{format_markdown_list(judgement.aligned_points)}",
        f"{heading_level} 关键分歧\n"
        f"{format_markdown_list(judgement.conflicts)}",
        f"{heading_level} 证据情况与信息缺口\n"
        f"{judgement.evidence_review or '暂无补充'}",
    ]
    return "\n\n".join(blocks)

class SectionJudgement(BaseModel):
    section_key: str
    aligned_points: list[str] = Field(default_factory=list)
    conflicts: list[str] = Field(default_factory=list)
    evidence_review: str
    host_judgement: str

    @property
    def content(self) -> str:
        return render_judgement_markdown(self)
