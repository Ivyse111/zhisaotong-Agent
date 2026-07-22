"""提示词加载器 —— 从文件加载 System Prompt。"""

from __future__ import annotations

from pathlib import Path

from utils.config_handler import prompts_conf
from utils.path_tool import get_abs_path
from utils.logger_handler import logger
from utils.exceptions import ConfigNotFoundError


def _load_prompt_from_config(key: str) -> str:
    """从 prompts.yml 中读取路径 key 对应的提示词文件内容。"""
    try:
        prompt_path = get_abs_path(prompts_conf[key])
    except KeyError:
        raise ConfigNotFoundError(f"prompts.yml 中缺少配置项: {key}")

    try:
        return Path(prompt_path).read_text(encoding="utf-8")
    except FileNotFoundError:
        raise ConfigNotFoundError(f"提示词文件不存在: {prompt_path}")
    except Exception as e:
        logger.error("解析提示词 %s 出错: %s", prompt_path, e)
        raise


def load_system_prompts() -> str:
    return _load_prompt_from_config("main_prompt_path")


def load_rag_prompts() -> str:
    return _load_prompt_from_config("rag_summarize_prompt_path")


def load_report_prompts() -> str:
    return _load_prompt_from_config("report_prompt_path")


__all__ = ["load_system_prompts", "load_rag_prompts", "load_report_prompts"]
