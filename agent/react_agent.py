"""ReAct Agent 核心 —— LangChain ReAct Agent + LangGraph。"""

from __future__ import annotations

from langchain.agents import create_agent

from agent.tools.agent_tools import ALL_TOOLS
from agent.tools.middleware import monitor_tool, log_before_model, report_prompt_switch
from model.factory import chat_model
from utils.prompt_loader import load_system_prompts


class ReactAgent:
    """ReAct Agent —— 基于 LangChain 的推理-行动智能体。"""

    def __init__(self) -> None:
        self.agent = create_agent(
            model=chat_model,
            system_prompt=load_system_prompts(),
            tools=ALL_TOOLS,
            middleware=[monitor_tool, log_before_model, report_prompt_switch],
        )

    def execute_stream(self, query: str):
        """流式执行 Agent，逐 chunk 返回模型输出。"""
        input_dict = {"messages": [{"role": "user", "content": query}]}
        for chunk in self.agent.stream(input_dict, stream_mode="values", context={"report": False}):
            latest_message = chunk["messages"][-1]
            if latest_message.content:
                yield latest_message.content.strip() + "\n"


__all__ = ["ReactAgent"]


if __name__ == "__main__":
    agent = ReactAgent()
    for chunk in agent.execute_stream("给我生成我的使用报告"):
        print(chunk, end="", flush=True)
