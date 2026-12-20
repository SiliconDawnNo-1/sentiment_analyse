from pydantic import BaseModel

class QuerySearchRequest(BaseModel):
    query:str

class QuerySearchResponse(BaseModel):
    task_id:str

class QueryResultsResponse(BaseModel):
    task_id:str
    results:dict[str,str]
