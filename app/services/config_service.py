from typing import Any

from app.schemas.config_schema import QueryConfigResponse
from engines.contracts.settings import get_settings, reload_settings, ENV_FILE
from dotenv import set_key
import os

ALLOWED_CONFIG_KEYS = [
    "DB_HOST", "DB_PORT", "DB_USER", "DB_NAME",
    "INSIGHT_ENGINE_API_KEY", "INSIGHT_ENGINE_BASE_URL", "INSIGHT_ENGINE_MODEL_NAME", "INSIGHT_ENGINE_MODEL_PROVIDER",
    "MEDIA_ENGINE_API_KEY", "MEDIA_ENGINE_BASE_URL", "MEDIA_ENGINE_MODEL_NAME", "MEDIA_ENGINE_MODEL_PROVIDER",
    "REPORT_ENGINE_API_KEY", "REPORT_ENGINE_BASE_URL", "REPORT_ENGINE_MODEL_NAME", "REPORT_ENGINE_MODEL_PROVIDER",
    "HOST_API_KEY", "HOST_BASE_URL", "HOST_MODEL_NAME", "HOST_MODEL_PROVIDER",
    "SEARCH_SWITCH", "TAVILY_API_KEY",
    "ANSPIRE_API_KEY", "ANSPIRE_BASE_URL"
]

def _mark_secret(value: str) -> str:
    if not value:
        return ""
    return f"****{value[-4:]}"

class ConfigService:

    def get_config_info(self) -> dict[str, Any]:
        config:dict[str,Any] = {}
        settings = get_settings()
        for key in ALLOWED_CONFIG_KEYS:
            value = getattr(settings, key)
            value = value or ''

            if key.endswith("_API_KEY"):
                value = _mark_secret(value)
            config[key] = value
        return config

    def update_config_info(self, config_info: dict[str, Any]):
        valid_config_dict = {
            k : v  for k , v in  config_info.items()
            if k in ALLOWED_CONFIG_KEYS
        }
        if not valid_config_dict:
            raise ValueError("本次要更新数据为空!")
        for key , value in  valid_config_dict.items():
            set_key(dotenv_path=ENV_FILE,key_to_set=key,value_to_set=str(value),quote_mode="never")

        reload_settings()
