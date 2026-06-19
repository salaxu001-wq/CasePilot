from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    feishu_app_id: str = Field(default="", alias="FEISHU_APP_ID")
    feishu_app_secret: str = Field(default="", alias="FEISHU_APP_SECRET")

    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4.1-mini", alias="OPENAI_MODEL")

    doc_backend: str = Field(default="lark_cli", alias="CASEPILOT_DOC_BACKEND")
    cases_per_section: int = Field(default=200, alias="CASEPILOT_CASES_PER_SECTION")
    max_review_retries: int = Field(default=2, alias="CASEPILOT_MAX_REVIEW_RETRIES")


@lru_cache
def get_settings() -> Settings:
    return Settings()

