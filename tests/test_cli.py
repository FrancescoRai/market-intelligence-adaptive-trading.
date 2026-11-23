"""Static integrity checks for the command-line source."""

import ast
from pathlib import Path


def test_cli_source_is_valid_python_syntax():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    ast.parse(source, filename=str(source_path))



def test_cli_imports_path_for_sessions_config():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    tree = ast.parse(source_path.read_text(encoding="utf-8"), filename=str(source_path))
    imported_names = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
        if isinstance(node, ast.Import) or node.module == "pathlib"
    }
    assert "Path" in imported_names



def test_sync_cursor_is_held_when_incremental_fetch_may_be_truncated():
    from market_intelligence.cli import _cursor_advance_allowed

    assert _cursor_advance_allowed({"cursor_lag_may_be_truncated": True}) is False


def test_sync_cursor_can_advance_when_fetch_is_not_truncated():
    from market_intelligence.cli import _cursor_advance_allowed

    assert _cursor_advance_allowed({"cursor_lag_may_be_truncated": False}) is True
    assert _cursor_advance_allowed({}) is True
