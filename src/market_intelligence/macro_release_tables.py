"""Deterministic inspection and exact-cell extraction from official release HTML tables.

No fuzzy matching is used. A caller must pin a table fingerprint, row/column
coordinates, and the exact expected row/column labels for each release.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
import hashlib
import json
import re
from typing import Any


TABLE_INSPECTION_SCHEMA_VERSION = "macro-release-table-inspection/0.1.0"
_TABLE_ID = re.compile(r"^tbl_[0-9]{3,6}_[a-f0-9]{16}$")
_INTEGER = re.compile(r"^[0-9]+$")


class MacroReleaseTableError(ValueError):
    """Unsupported or ambiguous publisher table structure or selector."""


def _canonical(value: Any) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")


def _clean_text(value: str) -> str:
    return " ".join(value.split())


class _PublisherTableParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tables: list[dict] = []
        self.depth = 0
        self.table: dict | None = None
        self.row: list[dict] | None = None
        self.cell: dict | None = None
        self.caption_parts: list[str] | None = None
        self._in_caption = False
        self._nested_table_seen = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attributes = dict(attrs)
        if tag == "table":
            if self.depth == 0:
                self.table = {"raw_rows": [], "caption": ""}
                self._nested_table_seen = False
            else:
                self._nested_table_seen = True
            self.depth += 1
            return
        if self.depth != 1 or self.table is None:
            return
        if tag == "caption":
            self._in_caption = True
            self.caption_parts = []
        elif tag == "tr":
            self.row = []
        elif tag in {"th", "td"} and self.row is not None:
            rowspan = attributes.get("rowspan", "1") or "1"
            colspan = attributes.get("colspan", "1") or "1"
            if (
                not _INTEGER.fullmatch(rowspan) or not _INTEGER.fullmatch(colspan)
                or int(rowspan) < 1 or int(colspan) < 1
            ):
                raise MacroReleaseTableError("Publisher table has invalid rowspan/colspan")
            self.cell = {
                "kind": tag,
                "text_parts": [],
                "rowspan": int(rowspan),
                "colspan": int(colspan),
            }
        elif tag == "br" and self.cell is not None:
            self.cell["text_parts"].append(" ")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "table" and self.depth:
            self.depth -= 1
            if self.depth == 0 and self.table is not None:
                self.table["caption"] = _clean_text(self.table["caption"])
                self.table["nested_table_seen"] = self._nested_table_seen
                self.tables.append(self.table)
                self.table = None
                self.row = None
                self.cell = None
                self.caption_parts = None
                self._in_caption = False
            return
        if self.depth != 1 or self.table is None:
            return
        if tag in {"th", "td"} and self.cell is not None and self.row is not None:
            cell = dict(self.cell)
            cell["text"] = _clean_text("".join(cell.pop("text_parts")))
            self.row.append(cell)
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if self.row:
                self.table["raw_rows"].append(self.row)
            self.row = None
        elif tag == "caption":
            self._in_caption = False
            if self.caption_parts is not None:
                self.table["caption"] = _clean_text(" ".join(self.caption_parts))
            self.caption_parts = None

    def handle_data(self, data: str) -> None:
        if self.depth != 1:
            return
        if self._in_caption and self.caption_parts is not None:
            self.caption_parts.append(data)
        elif self.cell is not None:
            self.cell["text_parts"].append(data)


def _expand_rows(raw_rows: list[list[dict]]) -> list[list[dict]]:
    """Expand basic HTML rowspan/colspan into a rectangular cell grid."""
    pending: dict[int, tuple[int, dict]] = {}
    expanded: list[list[dict]] = []
    for raw_row in raw_rows:
        row_cells: dict[int, dict] = {}
        next_pending: dict[int, tuple[int, dict]] = {}
        for column, (remaining, cell) in pending.items():
            row_cells[column] = cell
            if remaining > 1:
                next_pending[column] = (remaining - 1, cell)

        column = 0
        for cell in raw_row:
            while column in row_cells:
                column += 1
            colspan = cell["colspan"]
            rowspan = cell["rowspan"]
            for offset in range(colspan):
                target_column = column + offset
                if target_column in row_cells:
                    raise MacroReleaseTableError("Publisher table spans overlap ambiguously")
                expanded_cell = {
                    "kind": cell["kind"],
                    "text": cell["text"],
                }
                row_cells[target_column] = expanded_cell
                if rowspan > 1:
                    next_pending[target_column] = (rowspan - 1, expanded_cell)
            column += colspan

        pending = next_pending
        if not row_cells:
            continue
        width = max(row_cells) + 1
        expanded.append([
            row_cells.get(index, {"kind": "EMPTY", "text": ""})
            for index in range(width)
        ])
    if pending:
        raise MacroReleaseTableError("Publisher table ends before a rowspan is complete")
    width = max((len(row) for row in expanded), default=0)
    return [
        row + [{"kind": "EMPTY", "text": ""}] * (width - len(row))
        for row in expanded
    ]

def inspect_publisher_tables(payload: bytes) -> dict:
    """Return a stable inventory and bounded preview of all HTML tables."""
    if not isinstance(payload, bytes) or not payload:
        raise MacroReleaseTableError("Publisher release HTML must be non-empty bytes")
    try:
        source = payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise MacroReleaseTableError("Publisher release HTML must be UTF-8") from exc
    parser = _PublisherTableParser()
    try:
        parser.feed(source)
        parser.close()
    except MacroReleaseTableError:
        raise
    tables = []
    for ordinal, raw_table in enumerate(parser.tables, start=1):
        raw_rows = raw_table["raw_rows"]
        rows = _expand_rows(raw_rows)
        fingerprint_payload = {
            "caption": raw_table["caption"],
            "raw_rows": raw_rows,
            "nested_table_seen": raw_table["nested_table_seen"],
        }
        fingerprint = hashlib.sha256(_canonical(fingerprint_payload)).hexdigest()
        table_id = f"tbl_{ordinal:03d}_{fingerprint[:16]}"
        tables.append({
            "table_id": table_id,
            "table_ordinal": ordinal,
            "table_fingerprint": fingerprint,
            "caption": raw_table["caption"],
            "row_count": len(rows),
            "column_count": max((len(row) for row in rows), default=0),
            "nested_table_seen": raw_table["nested_table_seen"],
            "preview_rows": [
                [cell["text"] for cell in row]
                for row in rows[:12]
            ],
            "_rows": rows,
        })
    return {
        "schema_version": TABLE_INSPECTION_SCHEMA_VERSION,
        "table_count": len(tables),
        "tables": tables,
    }


def parse_numeric_cell_text(raw_text: str) -> tuple[str, str, str]:
    """Parse a plain decimal cell; retain currency/percent affixes without converting."""
    text = _clean_text(raw_text)
    if not text or text in {"-", "—", "–", "N/A", "NA"}:
        raise MacroReleaseTableError("Selected publisher table cell is not a numeric value")
    prefix = "$" if text.startswith("$") else ""
    suffix = "%" if text.endswith("%") else ""
    numeric = text[len(prefix):len(text) - len(suffix) if suffix else None]
    negative_parentheses = numeric.startswith("(") and numeric.endswith(")")
    if negative_parentheses:
        numeric = numeric[1:-1]
    if not re.fullmatch(
        r"[+-]?(?:(?:[0-9]{1,3}(?:,[0-9]{3})+)|[0-9]+)(?:\.[0-9]*)?|[+-]?\.[0-9]+",
        numeric,
    ):
        raise MacroReleaseTableError(
            "Selected cell contains non-numeric text, invalid thousands grouping or unsupported footnote notation"
        )
    numeric = numeric.replace(",", "")
    try:
        number = Decimal(numeric)
    except InvalidOperation as exc:
        raise MacroReleaseTableError("Selected publisher table cell is not a valid decimal") from exc
    if not number.is_finite():
        raise MacroReleaseTableError("Selected publisher table cell must be finite")
    if negative_parentheses:
        number = -abs(number)
    return format(number, "f"), prefix, suffix


def extract_exact_numeric_cell(payload: bytes, selector: dict) -> dict:
    """Extract one cell only when the table fingerprint and exact labels match."""
    if not isinstance(selector, dict):
        raise MacroReleaseTableError("Publisher table selector must be an object")
    required = (
        "table_id", "table_fingerprint", "table_ordinal",
        "row_index", "column_index", "header_row_index",
        "expected_row_label", "expected_column_header",
    )
    missing = [
        field for field in required
        if field not in selector or selector[field] is None
    ]
    if missing:
        raise MacroReleaseTableError(
            "Publisher table selector is missing: " + ", ".join(missing)
        )
    for field in ("table_ordinal", "row_index", "column_index", "header_row_index"):
        value = selector[field]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise MacroReleaseTableError(f"{field} must be a non-negative integer")
    if not isinstance(selector["table_id"], str) or not _TABLE_ID.fullmatch(selector["table_id"]):
        raise MacroReleaseTableError("table_id is invalid")
    if not isinstance(selector["table_fingerprint"], str) or not re.fullmatch(
        r"[a-f0-9]{64}", selector["table_fingerprint"]
    ):
        raise MacroReleaseTableError("table_fingerprint must be a SHA-256 digest")
    if not isinstance(selector["expected_row_label"], str) or not selector["expected_row_label"]:
        raise MacroReleaseTableError("expected_row_label must be non-empty")
    if not isinstance(selector["expected_column_header"], str) or not selector["expected_column_header"]:
        raise MacroReleaseTableError("expected_column_header must be non-empty")

    inspection = inspect_publisher_tables(payload)
    ordinal = selector["table_ordinal"]
    if ordinal < 1 or ordinal > len(inspection["tables"]):
        raise MacroReleaseTableError("table_ordinal is outside the inspected release")
    table = inspection["tables"][ordinal - 1]
    if (
        table["table_id"] != selector["table_id"]
        or table["table_fingerprint"] != selector["table_fingerprint"]
    ):
        raise MacroReleaseTableError("Publisher table fingerprint changed; selector requires review")
    if table["nested_table_seen"]:
        raise MacroReleaseTableError("Nested publisher tables are not supported by exact-cell extraction")

    rows = table["_rows"]
    row_index = selector["row_index"]
    header_row_index = selector["header_row_index"]
    column_index = selector["column_index"]
    if row_index >= len(rows) or header_row_index >= len(rows):
        raise MacroReleaseTableError("Selected row/header index is outside the publisher table")
    if column_index >= len(rows[row_index]) or column_index >= len(rows[header_row_index]):
        raise MacroReleaseTableError("Selected column index is outside the publisher table")
    row = rows[row_index]
    header = rows[header_row_index]
    if not row or row[0]["text"] != selector["expected_row_label"]:
        raise MacroReleaseTableError("Selected row does not match expected_row_label exactly")
    if header[column_index]["text"] != selector["expected_column_header"]:
        raise MacroReleaseTableError("Selected column does not match expected_column_header exactly")
    raw_cell_text = row[column_index]["text"]
    numeric_value, prefix, suffix = parse_numeric_cell_text(raw_cell_text)
    return {
        "table_id": table["table_id"],
        "table_fingerprint": table["table_fingerprint"],
        "table_ordinal": ordinal,
        "table_caption": table["caption"],
        "row_index": row_index,
        "column_index": column_index,
        "header_row_index": header_row_index,
        "row_label": row[0]["text"],
        "column_header": header[column_index]["text"],
        "raw_cell_text": raw_cell_text,
        "numeric_value": numeric_value,
        "numeric_prefix": prefix,
        "numeric_suffix": suffix,
    }
