"""Agent 中间件 —— 工具监控、模型日志、动态提示词切换。"""

from __future__ import annotations

from typing import Callable

from langchain.agents import AgentState
from langchain.agents.middleware import (
    wrap_tool_call, before_model, dynamic_prompt, ModelRequest,
)
from langchain.tools.tool_node import ToolCallRequest
from langchain_core.messages import ToolMessage
from langgraph.runtime import Runtime
from langgraph.types import Command

from utils.logger_handler import logger
from utils.prompt_loader import load_system_prompts, load_report_prompts


@wrap_tool_call
def monitor_tool(
    request: ToolCallRequest,
    handler: Callable[[ToolCallRequest], ToolMessage | Command],
) -> ToolMessage | Command:
    """工具调用监控中间件。"""
    tool_name = request.tool_call["name"]
    tool_args = request.tool_call["args"]

    logger.info("[tool monitor] 执行工具：%s", tool_name)
    logger.info("[tool monitor] 传入参数：%s", tool_args)

    try:
        result = handler(request)
        logger.info("[tool monitor] 工具 %s 调用成功", tool_name)
        if tool_name == "fill_context_for_report":
            request.runtime.context["report"] = True
        return result
    except Exception:
        logger.error("工具 %s 调用失败", tool_name, exc_info=True)
        raise


@before_model
def log_before_model(
    state: AgentState,
    runtime: Runtime,
) -> None:
    """模型调用前日志中间件。"""
    msg_count = len(state["messages"])
    logger.info("[log_before_model] 即将调用模型，带有 %d 条消息", msg_count)
    if msg_count > 0:
        last_msg = state["messages"][-1]
        logger.debug(
            "[log_before_model] %s | %s",
            type(last_msg).__name__,
            last_msg.content.strip()[:200] if last_msg.content else "(empty)",
        )
    return None


@dynamic_prompt
def report_prompt_switch(request: ModelRequest) -> str:
    """动态提示词切换中间件。"""
    is_report = request.runtime.context.get("report", False)
    if is_report:
        return load_report_prompts()
    return load_system_prompts()


__all__ = ["monitor_tool", "log_before_model", "report_prompt_switch"]
