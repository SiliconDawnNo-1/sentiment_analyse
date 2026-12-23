from pydantic import BaseModel, Field

class HostDiscussionRecord(BaseModel):
    task_id: str
    source: str
    message_text: str
    sent_at: str
    dimension_key: str

class HostDiscussionRecordsResponse(BaseModel):
    discussion_records: list[HostDiscussionRecord] = Field(default_factory=list)
