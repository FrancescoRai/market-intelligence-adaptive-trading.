"""Static integrity checks for the command-line source."""

import ast
from pathlib import Path


def test_cli_source_is_valid_python_syntax():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    ast.parse(source, filename=str(source_path))
