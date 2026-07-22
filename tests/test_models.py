"""测试 Pydantic v2 数据模型。"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from models.schemas import (
    ChatMessage, ChatRequest, WeatherResult,
    ChromaConfig, UserExternalRecord, ModelRole,
)


class TestChatModels:
    def test_valid_message(self) -> None:
        msg = ChatMessage(role="user", content="Hello")
        assert msg.role == "user"

    def test_invalid_role(self) -> None:
        with pytest.raises(ValidationError):
            ChatMessage(role="admin", content="test")

    def test_temperature_range_valid(self) -> None:
        assert ChatRequest(temperature=0.0, messages=[]).temperature == 0.0
        assert ChatRequest(temperature=2.0, messages=[]).temperature == 2.0

    def test_temperature_out_of_range(self) -> None:
        with pytest.raises(ValidationError):
            ChatRequest(temperature=2.5, messages=[])
        with pytest.raises(ValidationError):
            ChatRequest(temperature=-0.1, messages=[])

    def test_default_values(self) -> None:
        req = ChatRequest(messages=[ChatMessage(role="user", content="hi")])
        assert req.model == "qwen3-max"
        assert req.temperature == 0.7
        assert req.max_tokens is None

    def test_json_schema_generation(self) -> None:
        schema = ChatRequest.model_json_schema()
        assert "properties" in schema
        assert "temperature" in schema["properties"]


class TestWeatherResult:
    def test_to_natural_language(self) -> None:
        w = WeatherResult(
            city="北京", condition="晴", temperature="25",
            humidity="40", wind_direction="北", wind_power="3",
            report_time="2025-01-01 12:00:00",
        )
        assert "北京" in w.to_natural_language()
        assert "晴" in w.to_natural_language()

    def test_missing_fields_raises_error(self) -> None:
        with pytest.raises(ValidationError):
            WeatherResult(city="北京")


class TestChromaConfig:
    def test_overlap_must_lt_chunk_size(self) -> None:
        with pytest.raises(ValidationError):
            ChromaConfig(chunk_size=200, chunk_overlap=200)

    def test_default_values(self) -> None:
        cfg = ChromaConfig()
        assert cfg.collection_name == "agent"
        assert cfg.k == 3


class TestUserExternalRecord:
    def test_to_report_text(self) -> None:
        rec = UserExternalRecord(
            user_id="1001", month="2025-01",
            feature="高频使用", efficiency="90%",
            consumables="滤网正常", comparison="优于同类平均",
        )
        text = rec.to_report_text()
        assert "1001" in text
        assert "高频使用" in text


class TestModelRole:
    def test_valid_roles(self) -> None:
        assert ModelRole.SYSTEM == "system"
        assert ModelRole.USER == "user"
        assert ModelRole.ASSISTANT == "assistant"
