import pytest

from market_intelligence.macro_release_tables import (
    MacroReleaseTableError,
    extract_exact_numeric_cell,
    inspect_publisher_tables,
)


HTML = b"""
<html><body>
<table id="release-table">
  <caption>Table A. Monthly macro observations</caption>
  <tr><th rowspan="2">Measure</th><th colspan="2">Monthly change</th></tr>
  <tr><th>August 2026</th><th>September 2026</th></tr>
  <tr><th>All items</th><td>0.2</td><td>0.5</td></tr>
  <tr><th>Core</th><td>0.3</td><td>0.4</td></tr>
</table>
</body></html>
"""


def selector_for(html=HTML):
    table = inspect_publisher_tables(html)["tables"][0]
    return {
        "table_id": table["table_id"],
        "table_fingerprint": table["table_fingerprint"],
        "table_ordinal": table["table_ordinal"],
        "row_index": 2,
        "column_index": 2,
        "header_row_index": 1,
        "expected_row_label": "All items",
        "expected_column_header": "September 2026",
    }


def test_inspection_expands_rowspan_and_colspan_without_losing_labels():
    inspection = inspect_publisher_tables(HTML)
    table = inspection["tables"][0]

    assert inspection["table_count"] == 1
    assert table["caption"] == "Table A. Monthly macro observations"
    assert table["preview_rows"][0] == [
        "Measure", "Monthly change", "Monthly change",
    ]
    assert table["preview_rows"][1] == [
        "Measure", "August 2026", "September 2026",
    ]


def test_exact_cell_extraction_requires_fingerprint_and_exact_labels():
    extracted = extract_exact_numeric_cell(HTML, selector_for())

    assert extracted["numeric_value"] == "0.5"
    assert extracted["raw_cell_text"] == "0.5"
    assert extracted["row_label"] == "All items"
    assert extracted["column_header"] == "September 2026"
    assert extracted["table_fingerprint"] == selector_for()["table_fingerprint"]


def test_exact_cell_extraction_rejects_changed_table_fingerprint():
    selector = selector_for()
    selector["table_fingerprint"] = "f" * 64

    with pytest.raises(MacroReleaseTableError, match="fingerprint changed"):
        extract_exact_numeric_cell(HTML, selector)


def test_exact_cell_extraction_rejects_row_label_mismatch():
    selector = selector_for()
    selector["expected_row_label"] = "All CPI"

    with pytest.raises(MacroReleaseTableError, match="row_label exactly"):
        extract_exact_numeric_cell(HTML, selector)


def test_exact_cell_extraction_rejects_column_header_mismatch():
    selector = selector_for()
    selector["expected_column_header"] = "August 2026"

    with pytest.raises(MacroReleaseTableError, match="column_header exactly"):
        extract_exact_numeric_cell(HTML, selector)


def test_exact_cell_extraction_rejects_non_numeric_or_missing_values():
    html = HTML.replace(b"<td>0.5</td>", "<td>—</td>".encode("utf-8"))
    with pytest.raises(MacroReleaseTableError, match="not a numeric value"):
        extract_exact_numeric_cell(html, selector_for(html))


def test_numeric_cell_parser_preserves_sign_and_currency_or_percent_affixes():
    html = """
    <table><tr><th>Metric</th><th>Value</th></tr>
    <tr><th>Negative</th><td>(1.25)</td></tr>
    <tr><th>Wages</th><td>$36.85</td></tr>
    <tr><th>Rate</th><td>4.2%</td></tr></table>
    """.encode("utf-8")
    inspection = inspect_publisher_tables(html)["tables"][0]

    def select(row, expected, column_header="Value"):
        return {
            "table_id": inspection["table_id"],
            "table_fingerprint": inspection["table_fingerprint"],
            "table_ordinal": inspection["table_ordinal"],
            "row_index": row,
            "column_index": 1,
            "header_row_index": 0,
            "expected_row_label": expected,
            "expected_column_header": column_header,
        }

    assert extract_exact_numeric_cell(html, select(1, "Negative"))["numeric_value"] == "-1.25"
    wages = extract_exact_numeric_cell(html, select(2, "Wages"))
    assert wages["numeric_value"] == "36.85"
    assert wages["numeric_prefix"] == "$"
    rate = extract_exact_numeric_cell(html, select(3, "Rate"))
    assert rate["numeric_value"] == "4.2"
    assert rate["numeric_suffix"] == "%"


def test_nested_table_is_inspectable_but_not_extractable():
    html = b"<table><tr><th>Metric</th><td><table><tr><td>1</td></tr></table></td></tr></table>"
    table = inspect_publisher_tables(html)["tables"][0]
    assert table["nested_table_seen"] is True

    selector = {
        "table_id": table["table_id"],
        "table_fingerprint": table["table_fingerprint"],
        "table_ordinal": 1,
        "row_index": 0,
        "column_index": 1,
        "header_row_index": 0,
        "expected_row_label": "Metric",
        "expected_column_header": "Nested table",
    }
    with pytest.raises(MacroReleaseTableError, match="Nested publisher tables"):
        extract_exact_numeric_cell(html, selector)



def test_numeric_cell_parser_rejects_malformed_thousands_grouping():
    html = b"<table><tr><th>Metric</th><th>Value</th></tr><tr><th>Bad grouping</th><td>1,23</td></tr></table>"
    table = inspect_publisher_tables(html)["tables"][0]
    selector = {
        "table_id": table["table_id"],
        "table_fingerprint": table["table_fingerprint"],
        "table_ordinal": 1,
        "row_index": 1,
        "column_index": 1,
        "header_row_index": 0,
        "expected_row_label": "Bad grouping",
        "expected_column_header": "Value",
    }
    with pytest.raises(MacroReleaseTableError, match="invalid thousands grouping"):
        extract_exact_numeric_cell(html, selector)
