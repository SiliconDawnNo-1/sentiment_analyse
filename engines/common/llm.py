from __future__ import annotations
from dataclasses import dataclass
from typing import Any, TypeVar

from langchain.chat_models import init_chat_model
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage
from pydantic import BaseModel

from engines.common.retrier import with_retry
from engines.contracts.agent_rules import ROLE_KEY, ROLE_INFOS, RoleInfo
from engines.contracts.settings import get_settings

T = TypeVar("T", bound=BaseModel)

@dataclass(slots=True, frozen=True)
class LLMClient:
    model_name: str
    model_provider_name: str
    api_key: str
    base_url: str

    @classmethod
    def from_role(cls, role: ROLE_KEY) -> LLMClient:
        role_info : RoleInfo = ROLE_INFOS[role]
        settings = get_settings()
        api_key =  getattr(settings,role_info.confix_prefix +"_API_KEY")
        base_url =  getattr(settings,role_info.confix_prefix +"_BASE_URL")
        model_name=  getattr(settings,role_info.confix_prefix +"_MODEL_NAME")
        model_provider =  getattr(settings,role_info.confix_prefix +"_MODEL_PROVIDER")
        return cls(
            model_name=model_name,
            model_provider_name=model_provider,
            api_key=api_key,
            base_url=base_url
        )

    def _build_chat_model(self, is_structured: bool):
        kwargs: dict[str, Any] = {}

        model_name =  self.model_name.lower()

        if is_structured and ("kimi" in model_name or "moonshot" in model_name):
            kwargs['extra_body'] = {
                "thinking": {
                    "type": "disabled"
                }
            }

        model = init_chat_model(
            model=self.model_name,
            model_provider=self.model_provider_name,
            base_url = self.base_url,
            api_key = self.api_key,
            **kwargs
        )

        return model

    def _build_input(self, system_prompt: str, user_prompt: str) -> list[BaseMessage]:
        return [
            HumanMessage(content=user_prompt),
            SystemMessage(content=system_prompt)
        ]

    @with_retry
    async def generate_text(self,
                            system_prompt: str,
                            user_prompt: str) -> str:
        messages = self._build_input(system_prompt = system_prompt,user_prompt=user_prompt)
        model = self._build_chat_model(is_structured=False)
        response = await model.ainvoke(messages)
        content = response.content
        return content

    @with_retry
    async def generate_object(self,
                              system_prompt: str,
                              user_prompt: str,
                              object_model: type[T]
                              ) -> T:
        messages = self._build_input(system_prompt=system_prompt, user_prompt=user_prompt)
        model = self._build_chat_model(is_structured=True)
        structured_output = model.with_structured_output(
            schema=object_model,
            method="function_calling",
        )
        obj : T = await structured_output.ainvoke(messages)
        return obj

class HostAnalyzeResult(BaseModel):
    host_name: str
    os_type: str
    cpu_core: int
    memory_gb: float
    risk_level: str
    suggest_actions: list[str]

async def host_agent_llm():
    client = LLMClient.from_role(role="host")

    print(f"加载HOST角色模型: {client.model_name}")

    print("\n===== 测试 generate_text 文本输出 =====")
    text_resp = await client.generate_text(
        system_prompt="你是主机运维助手，简短回答问题",
        user_prompt="简单描述Linux系统特点"
    )
    print(f"文本返回:\n{text_resp}")

    print("\n===== 测试 generate_object 结构化输出 =====")
    obj_resp: HostAnalyzeResult = await client.generate_object(
        system_prompt="你是主机安全分析专家，按照给定结构输出主机分析结果",
        user_prompt="分析一台Linux服务器：8核CPU，16G内存，存在弱密码风险",
        object_model=HostAnalyzeResult
    )

    print("结构化对象返回：")
    print(f"主机名: {obj_resp.host_name}")
    print(f"系统: {obj_resp.os_type}")
    print(f"CPU核心: {obj_resp.cpu_core}")
    print(f"内存GB: {obj_resp.memory_gb}")
    print(f"风险等级: {obj_resp.risk_level}")
    print(f"建议操作: {obj_resp.suggest_actions}")
    print(f"\n完整dict: {obj_resp.model_dump()}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(host_agent_llm())
