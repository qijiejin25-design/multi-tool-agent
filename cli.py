"""命令行 demo：python cli.py "你的问题" """
from __future__ import annotations

import sys

from src.agent import Agent


def main():
    if len(sys.argv) < 2:
        print("用法: python cli.py \"你的问题\"")
        sys.exit(1)

    agent = Agent()
    question = " ".join(sys.argv[1:])
    print(f"❓ {question}\n")

    answer, steps = agent.chat(question)
    for s in steps:
        if s.kind == "tool_call":
            print(f"▶ {s.name}({s.args})")
        elif s.kind == "tool_result":
            preview = s.content if len(s.content) < 200 else s.content[:200] + "…"
            print(f"◀ {preview}")
    print(f"\n🤖 {answer}")


if __name__ == "__main__":
    main()
