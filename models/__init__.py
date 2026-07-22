"""Pydantic v2 数据模型 —— AI 应用的数据基石。

本包定义了项目中所有结构化数据模型，包括：
- LLM 消息与请求模型
- 天气/位置/用户等工具响应模型
- RAG 检索结果模型
- 配置模型（带运行时校验）

所有这些模型都可以通过 `model_json_schema()` 生成 JSON Schema，
直接用于 LLM function/tool definition。
"""

from models.schemas import (
    ChatMessage,
    ChatRequest,
    WeatherResult,
    LocationResult,
    UserExternalRecord,
    AgentConfig,
    ChromaConfig,
    RAGConfig,
    ModelRole,
)

__all__ = [
    "ChatMessage",
    "ChatRequest",
    "WeatherResult",
    "LocationResult",
    "UserExternalRecord",
    "AgentConfig",
    "ChromaConfig",
    "RAGConfig",
    "ModelRole",
]
