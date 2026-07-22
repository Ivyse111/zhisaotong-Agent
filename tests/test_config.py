"""测试配置加载器。"""

from __future__ import annotations

import pytest
from utils.config_handler import (
    load_rag_config, load_chroma_config, load_prompts_config, load_agent_config,
    reset_config_cache,
)
from utils.exceptions import ConfigNotFoundError


class TestConfigLoading:
    def setup_method(self) -> None:
        reset_config_cache()

    def test_load_rag_config(self) -> None:
        cfg = load_rag_config()
        assert isinstance(cfg, dict)
        assert "chat_model_name" in cfg

    def test_load_chroma_config(self) -> None:
        cfg = load_chroma_config()
        assert isinstance(cfg, dict)
        assert "collection_name" in cfg

    def test_load_prompts_config(self) -> None:
        cfg = load_prompts_config()
        assert isinstance(cfg, dict)

    def test_load_agent_config(self) -> None:
        cfg = load_agent_config()
        assert isinstance(cfg, dict)

    def test_config_is_cached(self) -> None:
        cfg1 = load_rag_config()
        cfg2 = load_rag_config()
        assert cfg1 is cfg2

    def test_invalid_path_raises(self) -> None:
        with pytest.raises(ConfigNotFoundError):
            load_rag_config("nonexistent.yml")
