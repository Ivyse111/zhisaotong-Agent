"""配置加载器 —— 使用 lru_cache 实现惰性单例加载。

优化要点：
- 使用 @lru_cache 缓存配置，避免每次 import 都读文件
- 只在首次访问时加载（惰性求值）
- 提供 reset_config_cache() 用于测试
"""

from __future__ import annotations

import functools
import yaml
from pathlib import Path

from utils.path_tool import get_abs_path
from utils.exceptions import ConfigNotFoundError, ConfigValidationError
from utils.logger_handler import logger


_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_RAG_CONFIG_PATH = str(_PROJECT_ROOT / "config" / "rag.yml")
_CHROMA_CONFIG_PATH = str(_PROJECT_ROOT / "config" / "chroma.yml")
_PROMPTS_CONFIG_PATH = str(_PROJECT_ROOT / "config" / "prompts.yml")
_AGENT_CONFIG_PATH = str(_PROJECT_ROOT / "config" / "agent.yml")


def _load_yaml(path: str) -> dict:
    """加载 YAML 文件，带错误处理。"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.load(f, Loader=yaml.FullLoader)
            if data is None:
                raise ConfigValidationError(f"配置文件 {path} 为空")
            return data
    except FileNotFoundError:
        raise ConfigNotFoundError(f"配置文件不存在: {path}")
    except yaml.YAMLError as e:
        raise ConfigValidationError(f"配置文件 {path} YAML 解析失败: {e}")


@functools.lru_cache(maxsize=1)
def load_rag_config(config_path: str = _RAG_CONFIG_PATH) -> dict:
    """加载 RAG 模型配置（惰性、缓存）。"""
    logger.debug("Loading RAG config from %s", config_path)
    return _load_yaml(config_path)


@functools.lru_cache(maxsize=1)
def load_chroma_config(config_path: str = _CHROMA_CONFIG_PATH) -> dict:
    """加载 Chroma 向量库配置（惰性、缓存）。"""
    logger.debug("Loading Chroma config from %s", config_path)
    return _load_yaml(config_path)


@functools.lru_cache(maxsize=1)
def load_prompts_config(config_path: str = _PROMPTS_CONFIG_PATH) -> dict:
    """加载提示词路径配置（惰性、缓存）。"""
    logger.debug("Loading prompts config from %s", config_path)
    return _load_yaml(config_path)


@functools.lru_cache(maxsize=1)
def load_agent_config(config_path: str = _AGENT_CONFIG_PATH) -> dict:
    """加载 Agent 配置（惰性、缓存）。"""
    logger.debug("Loading agent config from %s", config_path)
    return _load_yaml(config_path)


def reset_config_cache() -> None:
    """清除所有配置缓存（用于测试或配置热更新）。"""
    for fn in (load_rag_config, load_chroma_config, load_prompts_config, load_agent_config):
        fn.cache_clear()
    logger.info("All config caches cleared")


rag_conf = load_rag_config()
chroma_conf = load_chroma_config()
prompts_conf = load_prompts_config()
agent_conf = load_agent_config()


__all__ = [
    "load_rag_config", "load_chroma_config", "load_prompts_config", "load_agent_config",
    "reset_config_cache",
    "rag_conf", "chroma_conf", "prompts_conf", "agent_conf",
]
