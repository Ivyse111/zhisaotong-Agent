"""自定义异常层次结构 —— AI 应用错误处理的最佳实践。

按业务分层，让调用方可以精确捕获并处理不同类型的错误。
"""


class AppError(Exception):
    """应用基础异常，所有自定义异常的根。"""


# ── LLM 相关异常 ──────────────────────────────────


class LLMError(AppError):
    """LLM 调用相关错误的基类。"""


class TokenLimitError(LLMError):
    """超出 token 限制（上下文窗口溢出）。"""


class RateLimitError(LLMError):
    """API 速率限制（429 / rate limit exceeded）。"""


class LLMTimeoutError(LLMError):
    """LLM API 调用超时。"""


class LLMResponseError(LLMError):
    """LLM 返回了无效或无法解析的响应。"""


# ── 配置相关异常 ──────────────────────────────────


class ConfigError(AppError):
    """配置相关错误的基类。"""


class ConfigNotFoundError(ConfigError):
    """配置文件缺失。"""


class ConfigValidationError(ConfigError):
    """配置值校验失败。"""


# ── RAG / 向量库相关异常 ──────────────────────────


class RAGError(AppError):
    """RAG 检索相关错误的基类。"""


class VectorStoreError(RAGError):
    """向量库操作失败。"""


class DocumentLoadError(RAGError):
    """文档加载或解析失败。"""


# ── 外部服务异常 ──────────────────────────────────


class ExternalServiceError(AppError):
    """外部服务调用相关错误的基类（高德 API 等）。"""


class WeatherServiceError(ExternalServiceError):
    """天气服务调用失败。"""


class LocationServiceError(ExternalServiceError):
    """定位服务调用失败。"""


# ── 工具相关异常 ──────────────────────────────────


class ToolError(AppError):
    """工具执行相关错误的基类。"""


class ToolExecutionError(ToolError):
    """工具执行失败（携带工具名称）。"""

    def __init__(self, tool_name: str, message: str):
        self.tool_name = tool_name
        super().__init__(f"[{tool_name}] {message}")
