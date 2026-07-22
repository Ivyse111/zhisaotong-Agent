"""路径工具 —— 为整个工程提供统一的绝对路径。

使用 pathlib 实现，比 os.path 更现代、更具可读性。
"""

from __future__ import annotations

from pathlib import Path


_project_root: Path = Path(__file__).resolve().parent.parent


def get_project_root() -> str:
    """获取工程所在的根目录（字符串形式）。"""
    return str(_project_root)


def get_abs_path(relative_path: str) -> str:
    """将相对路径转为绝对路径。"""
    return str(_project_root / relative_path)


__all__ = ["get_project_root", "get_abs_path"]
