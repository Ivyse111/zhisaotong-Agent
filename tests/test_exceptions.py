"""测试自定义异常层次结构。"""

from __future__ import annotations

import pytest
from utils.exceptions import (
    AppError, LLMError, TokenLimitError, RateLimitError,
    ConfigNotFoundError, ConfigValidationError, ToolExecutionError,
)


class TestExceptionHierarchy:
    def test_app_error_is_base(self) -> None:
        assert issubclass(LLMError, AppError)
        assert issubclass(TokenLimitError, LLMError)
        assert issubclass(ConfigNotFoundError, AppError)

    def test_llm_token_limit_is_llm_error(self) -> None:
        err = TokenLimitError("context too long")
        assert isinstance(err, LLMError)
        assert isinstance(err, AppError)

    def test_rate_limit_is_llm_error(self) -> None:
        err = RateLimitError("429 Too Many Requests")
        assert isinstance(err, LLMError)

    def test_config_not_found(self) -> None:
        err = ConfigNotFoundError("config/agent.yml")
        assert "config/agent.yml" in str(err)

    def test_tool_execution_error_carries_tool_name(self) -> None:
        err = ToolExecutionError("get_weather", "API timeout")
        assert err.tool_name == "get_weather"
        assert "get_weather" in str(err)

    def test_exception_can_be_caught_as_parent(self) -> None:
        with pytest.raises(AppError):
            raise TokenLimitError("tokens exceeded")

    def test_chained_exception(self) -> None:
        cause = ValueError("bad json")
        err = LLMError("parse failed")
        err.__cause__ = cause
        assert err.__cause__ is cause
