from engines.common.section_summary import BaseSectionSummaryNode
from engines.prompts.insight import (
    INSIGHT_SECTION_SUMMARY_SYSTEM_PROMPT,
)

class SectionSummaryNode(BaseSectionSummaryNode):
    system_prompt = INSIGHT_SECTION_SUMMARY_SYSTEM_PROMPT
    max_rendered_evidence = 20
