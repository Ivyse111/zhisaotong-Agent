"""测试路径工具。"""

from __future__ import annotations

import os
from utils.path_tool import get_project_root, get_abs_path


class TestPathTool:
    def test_get_project_root_is_absolute(self) -> None:
        assert os.path.isabs(get_project_root())

    def test_get_abs_path_returns_absolute(self) -> None:
        assert os.path.isabs(get_abs_path("config/rag.yml"))

    def test_get_abs_path_ends_with_relative(self) -> None:
        abs_path = get_abs_path("config/rag.yml")
        assert abs_path.replace("\\", "/").endswith("config/rag.yml")

    def test_consistency(self) -> None:
        assert get_project_root() == get_project_root()
