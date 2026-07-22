"""文件处理工具 —— PDF/TXT 文档加载、MD5 去重。"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path

from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader

from utils.logger_handler import logger


def get_file_md5_hex(filepath: str) -> str | None:
    """计算文件的 MD5 十六进制字符串（4KB 分片读取）。"""
    path = Path(filepath)
    if not path.exists():
        logger.error("[md5计算] 文件 %s 不存在", filepath)
        return None
    if not path.is_file():
        logger.error("[md5计算] 路径 %s 不是文件", filepath)
        return None

    md5_obj = hashlib.md5()
    try:
        with open(filepath, "rb") as f:
            while chunk := f.read(4096):
                md5_obj.update(chunk)
        return md5_obj.hexdigest()
    except OSError as e:
        logger.error("计算文件 %s MD5 失败: %s", filepath, e)
        return None


def listdir_with_allowed_type(path: str, allowed_types: tuple[str, ...]) -> tuple[str, ...]:
    """列出目录中指定后缀的文件。"""
    dir_path = Path(path)
    if not dir_path.is_dir():
        logger.error("[listdir_with_allowed_type] %s 不是文件夹", path)
        return ()
    files = [str(dir_path / f) for f in os.listdir(path) if f.endswith(allowed_types)]
    return tuple(files)


def pdf_loader(filepath: str, password: str | None = None) -> list[Document]:
    return PyPDFLoader(filepath, password).load()


def txt_loader(filepath: str) -> list[Document]:
    return TextLoader(filepath, encoding="utf-8").load()


__all__ = ["get_file_md5_hex", "listdir_with_allowed_type", "pdf_loader", "txt_loader"]
