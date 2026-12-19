from typing import Any

from pydantic import BaseModel, Field, RootModel, field_validator, ConfigDict

class UpdateConfigResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    status : str

class UpdateConfigRequest(RootModel[dict[str,Any]]):

    @field_validator("root")
    @classmethod
    def not_empty(cls, value: dict[str, Any]) -> dict[str, Any]:
        if not value:
            raise ValueError("配置更新请求体不能为空!")
        return value

class QueryConfigResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    config : dict = Field(default_factory=dict , description= "响应的查询结果! 没有给与空字典!")
