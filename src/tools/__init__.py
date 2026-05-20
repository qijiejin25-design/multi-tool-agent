"""工具注册中心。每个工具一份 dispatch 函数，全部接收 dict 入参、返回 str。"""
from __future__ import annotations

from typing import Any, Callable

from . import calculator, current_time, file_io, python_exec, weather, web_fetch

ToolFn = Callable[..., Any]

TOOLS: dict[str, ToolFn] = {
    "calculator": calculator.run,
    "current_time": current_time.run,
    "weather": weather.run,
    "web_fetch": web_fetch.run,
    "file_read": file_io.read,
    "python_exec": python_exec.run,
}


def dispatch(name: str, args: dict) -> str:
    fn = TOOLS.get(name)
    if fn is None:
        return f"[ERROR] 未知工具: {name}"
    try:
        return str(fn(**args))
    except TypeError as e:
        return f"[ERROR] 参数错误: {e}"
    except Exception as e:
        return f"[ERROR] 工具执行失败: {e}"
