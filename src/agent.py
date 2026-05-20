"""Agent Loop：让 LLM 自主调用工具，直至给出最终答案或达到最大步数。"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Iterator

from . import llm, tools
from .config import settings
from .schema import TOOL_SCHEMAS

SYSTEM_PROMPT = (
    "你是一个会使用工具的智能助手。"
    "面对用户问题，优先判断是否需要调用工具来获取实时信息或精确计算；"
    "需要时通过 tool_calls 调用一个或多个工具，得到结果后再回答。"
    "回答用中文，简洁、准确，必要时分步说明用了哪些工具。"
)


@dataclass
class Step:
    """Agent 单步的可视化数据，方便 UI 展示。"""
    kind: str                 # 'assistant' | 'tool_call' | 'tool_result'
    name: str = ""
    content: str = ""
    args: dict = field(default_factory=dict)


def _build_initial_history() -> list[dict]:
    return [{"role": "system", "content": SYSTEM_PROMPT}]


class Agent:
    """每个 Agent 实例维护一份完整对话历史，支持多轮。"""

    def __init__(self):
        self.history: list[dict] = _build_initial_history()
        self.client, self.model = llm.get_client()

    def reset(self):
        self.history = _build_initial_history()

    def chat(self, user_input: str) -> tuple[str, list[Step]]:
        """非流式：一次问答可能内部跑多步工具调用。返回 (最终回答, 步骤轨迹)。"""
        steps: list[Step] = []
        self.history.append({"role": "user", "content": user_input})

        for _ in range(settings.max_steps):
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=self.history,
                tools=TOOL_SCHEMAS,
                temperature=0.2,
            )
            msg = resp.choices[0].message

            if not msg.tool_calls:
                final = msg.content or ""
                self.history.append({"role": "assistant", "content": final})
                steps.append(Step(kind="assistant", content=final))
                return final, steps

            # 必须把 assistant 的 tool_calls 完整记回 history
            self.history.append({
                "role": "assistant",
                "content": msg.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in msg.tool_calls
                ],
            })

            for tc in msg.tool_calls:
                args = _safe_json_loads(tc.function.arguments)
                steps.append(Step(kind="tool_call", name=tc.function.name, args=args))
                result = tools.dispatch(tc.function.name, args)
                steps.append(Step(kind="tool_result", name=tc.function.name, content=result))
                self.history.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result,
                })

        fallback = f"已达最大步数 {settings.max_steps}，未能给出最终答案。"
        self.history.append({"role": "assistant", "content": fallback})
        steps.append(Step(kind="assistant", content=fallback))
        return fallback, steps


def _safe_json_loads(s: str) -> dict:
    try:
        return json.loads(s) if s else {}
    except json.JSONDecodeError:
        return {}
