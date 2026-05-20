"""沙箱目录下的文件读取。禁止路径穿越。"""
from __future__ import annotations

from pathlib import Path

from ..config import WORKSPACE_DIR


def read(path: str, max_chars: int = 4000) -> str:
    target = (WORKSPACE_DIR / path).resolve()
    try:
        target.relative_to(WORKSPACE_DIR.resolve())
    except ValueError:
        return f"[ERROR] 仅允许读取 workspace/ 下的文件：{path}"
    if not target.exists():
        return f"[ERROR] 文件不存在: {path}"
    if not target.is_file():
        return f"[ERROR] 不是文件: {path}"
    try:
        text = target.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        return f"[ERROR] 读取失败: {e}"
    return text[: max(0, max_chars)]
