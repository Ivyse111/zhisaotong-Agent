"""智扫通机器人智能客服 —— Streamlit 前端入口。"""

from __future__ import annotations

import streamlit as st
from agent.react_agent import ReactAgent

st.set_page_config(page_title="智扫通机器人智能客服", page_icon="🤖", layout="centered")
st.title("🤖 智扫通机器人智能客服")
st.caption("基于 AI Agent + RAG 知识库的扫地机器人智能问答系统")
st.divider()

# ── 会话状态 ─────────────────────────────────────

if "agent" not in st.session_state:
    st.session_state["agent"] = ReactAgent()
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# ── 历史消息 ─────────────────────────────────────

for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# ── 用户输入 ─────────────────────────────────────

prompt = st.chat_input(placeholder="请输入您的问题，例如：扫地机器人的滤网多久更换一次？")

if prompt:
    with st.chat_message("user"):
        st.write(prompt)
    st.session_state["messages"].append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        with st.spinner("智能客服思考中..."):
            collected: list[str] = []
            placeholder = st.empty()
            for chunk in st.session_state["agent"].execute_stream(prompt):
                collected.append(chunk)
                placeholder.write("".join(collected))

        full_response = "".join(collected)
        if full_response:
            st.session_state["messages"].append({"role": "assistant", "content": full_response})
