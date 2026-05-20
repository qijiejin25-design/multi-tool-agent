"""集中读取环境变量。"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
WORKSPACE_DIR = BASE_DIR / "workspace"
WORKSPACE_DIR.mkdir(exist_ok=True)


@dataclass
class Settings:
    llm_provider: str = os.environ.get("LLM_PROVIDER", "deepseek").lower()

    openai_api_key: str = os.environ.get("OPENAI_API_KEY", "")
    openai_model: str = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    openai_base_url: str = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")

    deepseek_api_key: str = os.environ.get("DEEPSEEK_API_KEY", "")
    deepseek_model: str = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")
    deepseek_base_url: str = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

    weather_api_key: str = os.environ.get("WEATHER_API_KEY", "")
    max_steps: int = int(os.environ.get("MAX_STEPS", 6))

    def active_llm(self) -> tuple[str, str, str]:
        if self.llm_provider == "openai":
            return self.openai_api_key, self.openai_model, self.openai_base_url
        if self.llm_provider == "deepseek":
            return self.deepseek_api_key, self.deepseek_model, self.deepseek_base_url
        raise ValueError(f"未知 LLM_PROVIDER: {self.llm_provider}")


settings = Settings()
