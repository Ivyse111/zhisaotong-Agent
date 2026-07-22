"""模型工厂 —— LLM 和 Embedding 实例创建。"""

from __future__ import annotations

import functools

from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_community.embeddings import DashScopeEmbeddings

from utils.config_handler import load_rag_config
from utils.logger_handler import logger


@functools.lru_cache(maxsize=1)
def _create_chat_model() -> ChatTongyi:
    config = load_rag_config()
    name = config.get("chat_model_name", "qwen3-max")
    logger.info("Creating chat model: %s", name)
    return ChatTongyi(model=name)


@functools.lru_cache(maxsize=1)
def _create_embed_model() -> DashScopeEmbeddings:
    config = load_rag_config()
    name = config.get("embedding_model_name", "text-embedding-v4")
    logger.info("Creating embedding model: %s", name)
    return DashScopeEmbeddings(model=name)


chat_model = _create_chat_model()
embed_model = _create_embed_model()


def reset_model_cache() -> None:
    _create_chat_model.cache_clear()
    _create_embed_model.cache_clear()
    logger.info("Model cache cleared")


__all__ = ["chat_model", "embed_model", "reset_model_cache"]
