"""OpenAI 兼容客户端：同时支持 OpenAI 与 DeepSeek。"""
from __future__ import annotations

from openai import OpenAI

from .config import settings


def get_client() -> tuple[OpenAI, str]:
    api_key, model, base_url = settings.active_llm()
    if not api_key:
        raise RuntimeError(
            f"未配置 {settings.llm_provider.upper()} 的 API Key，请在 .env 中填入。"
        )
    return OpenAI(api_key=api_key, base_url=base_url), model
