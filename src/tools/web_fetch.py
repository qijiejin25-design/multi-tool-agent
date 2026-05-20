"""抓取 URL 网页文本，截取前 N 字符。"""
from __future__ import annotations

import re

import httpx


def run(url: str, max_chars: int = 4000) -> str:
    if not (url.startswith("http://") or url.startswith("https://")):
        return "[ERROR] 仅允许 http/https 链接"
    try:
        r = httpx.get(url, timeout=8, follow_redirects=True,
                       headers={"User-Agent": "multi-tool-agent/1.0"})
        r.raise_for_status()
    except Exception as e:
        return f"[ERROR] 抓取失败: {e}"

    text = r.text
    # 粗略剥离 HTML
    text = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[: max(0, max_chars)]
