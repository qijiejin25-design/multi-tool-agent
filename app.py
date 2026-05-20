"""Streamlit UI：可视化展示 Agent 的工具调用轨迹。"""
from __future__ import annotations

import streamlit as st

from src.agent import Agent
from src.config import settings

st.set_page_config(page_title="多工具智能助手", page_icon="🤖", layout="wide")
st.title("🤖 多工具智能助手")
st.caption(f"基于 Tool Calling 的 Agent Loop  ·  当前 LLM：**{settings.llm_provider}**")

if "agent" not in st.session_state:
    st.session_state.agent = Agent()
if "messages" not in st.session_state:
    st.session_state.messages = []  # list[(role, content, steps)]

with st.sidebar:
    st.header("操作")
    if st.button("🧹 清空对话", use_container_width=True):
        st.session_state.agent.reset()
        st.session_state.messages = []
        st.rerun()
    st.divider()
    st.subheader("已注册工具")
    for t in ["calculator", "current_time", "weather", "web_fetch", "file_read", "python_exec"]:
        st.write(f"• `{t}`")
    st.caption(f"最大 Agent 步数：{settings.max_steps}")

for role, content, steps in st.session_state.messages:
    with st.chat_message(role):
        st.write(content)
        if steps:
            with st.expander("🔧 工具调用轨迹", expanded=False):
                for s in steps:
                    if s.kind == "tool_call":
                        st.markdown(f"**▶ 调用工具** `{s.name}`")
                        st.json(s.args)
                    elif s.kind == "tool_result":
                        st.markdown(f"**◀ 工具结果** `{s.name}`")
                        st.code(s.content[:500] + ("…" if len(s.content) > 500 else ""))

prompt = st.chat_input("问我点什么……")
if prompt:
    st.session_state.messages.append(("user", prompt, []))
    with st.chat_message("user"):
        st.write(prompt)
    with st.chat_message("assistant"):
        with st.spinner("思考与调用工具中……"):
            try:
                answer, steps = st.session_state.agent.chat(prompt)
            except RuntimeError as e:
                answer, steps = f"❌ {e}", []
            except Exception as e:
                answer, steps = f"❌ 调用失败: {e}", []
        st.write(answer)
        if steps:
            with st.expander("🔧 工具调用轨迹", expanded=True):
                for s in steps:
                    if s.kind == "tool_call":
                        st.markdown(f"**▶ 调用工具** `{s.name}`")
                        st.json(s.args)
                    elif s.kind == "tool_result":
                        st.markdown(f"**◀ 工具结果** `{s.name}`")
                        st.code(s.content[:500] + ("…" if len(s.content) > 500 else ""))
    st.session_state.messages.append(("assistant", answer, steps))
