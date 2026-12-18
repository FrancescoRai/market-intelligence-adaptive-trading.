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


def test_sync_failure_metadata_preserves_fetched_bars_and_persisted_paths():
    import pandas as pd
    from market_intelligence.cli import _sync_failure_metadata

    frame = pd.DataFrame({
        "time": pd.to_datetime(["2026-11-23T10:00:00Z", "2026-11-23T10:15:00Z"])
    })
    result = _sync_failure_metadata(
        frame, [Path("ohlc/date=2026-11-23/bars.parquet")],
        "PERSISTED", RuntimeError("cursor write failed"),
    )

    assert result == (
        2,
        "2026-11-23T10:00:00+00:00",
        "2026-11-23T10:15:00+00:00",
        "ohlc/date=2026-11-23/bars.parquet",
        "phase=PERSISTED; RuntimeError: cursor write failed",
    )


def test_sync_failure_metadata_marks_failure_before_fetch():
    from market_intelligence.cli import _sync_failure_metadata

    result = _sync_failure_metadata(None, [], "STARTED", RuntimeError("connect failed"))

    assert result == (0, None, None, None, "phase=STARTED; RuntimeError: connect failed")



def test_analyze_pipeline_wires_fvg_detector_and_persists_events():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "from .fvg import detect_fair_value_gaps" in source
    assert "fvg_events = detect_fair_value_gaps(fvg_input)" in source
    assert '"fvg_file": (fvg_events, "fvg_events.parquet")' in source
    assert "fvg_events=fvg_events" in source


def test_analyze_pipeline_persists_fvg_interaction_events():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "track_fvg_interactions" in source
    assert "fvg_interactions = track_fvg_interactions(fvg_input, fvg_events)" in source
    assert '"fvg_interactions_file": (fvg_interactions, "fvg_interactions.parquet")' in source
    assert "fvg_interactions=fvg_interactions" in source



def test_analyze_pipeline_builds_evidence_graph_and_reports_counts():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "from .evidence_graph import build_evidence_graph" in source
    assert "evidence_graph = build_evidence_graph(" in source
    assert "evidence_graph=evidence_graph" in source
    assert '"evidence_graph_nodes": evidence_graph["node_count"]' in source
    assert '"evidence_graph_edges": evidence_graph["edge_count"]' in source



def test_analyze_pipeline_adds_liquidity_and_reference_evidence_sources():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert '"liquidity_state_events": liquidity_states' in source
    assert '"reference_levels": all_reference_levels' in source



def test_analyze_pipeline_builds_directional_evidence_bundles():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "from .evidence_bundle import build_directional_evidence_bundles" in source
    assert "evidence_bundles = build_directional_evidence_bundles(" in source
    assert "evidence_bundles=evidence_bundles" in source
    assert '"evidence_bundles": len(evidence_bundles)' in source



def test_analyze_pipeline_wires_configurable_scenario_engine():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "from .scenario_engine import evaluate_scenarios" in source
    assert "scenarios = evaluate_scenarios(evidence_graph, scenario_definitions)" in source
    assert "scenarios=scenarios" in source
    assert 'analyze.add_argument("--scenarios-config"' in source



def test_analyze_mtf_is_registered_and_merges_point_in_time_evidence():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert 'sub.add_parser("analyze-mtf"' in source
    assert "merge_evidence_graphs(" in source
    assert "build_directional_evidence_bundles(" in source
    assert 'context["evidence_graph"] = merged_graph' in source



def test_analyze_mtf_wires_configured_multi_timeframe_scenarios():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "from .scenario_engine import evaluate_scenarios" in source
    assert "context[\"scenarios\"] = evaluate_scenarios(merged_graph, scenario_definitions)" in source
    assert "context[\"scenario_evaluation_status\"]" in source
    assert 'analyze_mtf.add_argument("--scenarios-config"' in source
    assert "merged_graph = merge_evidence_graphs(" in source
    assert 'context["evidence_graph"] = merged_graph' in source



def test_scenario_config_loader_accepts_multi_timeframe_schema(tmp_path):
    import json
    from market_intelligence.cli import _load_scenario_definitions

    scenarios = [{
        "scenario_id": "MTF_TEST",
        "timeframe": "MULTI",
        "timeframes": ["D1", "M15"],
        "triggers": [],
    }]
    config = tmp_path / "scenarios.json"
    config.write_text(json.dumps({
        "schema_version": "scenario-config/0.2.0",
        "scenarios": scenarios,
    }), encoding="utf-8")

    assert _load_scenario_definitions(str(config)) == scenarios


def test_scenario_config_loader_rejects_unsupported_schema(tmp_path):
    import json
    import pytest
    from market_intelligence.cli import _load_scenario_definitions

    config = tmp_path / "scenarios.json"
    config.write_text(json.dumps({
        "schema_version": "scenario-config/9.9.9",
        "scenarios": [],
    }), encoding="utf-8")

    with pytest.raises(ValueError, match="Unsupported scenario config schema_version"):
        _load_scenario_definitions(str(config))



def test_treasury_rates_sync_command_is_registered_as_read_only_acquisition():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert '"sync-treasury-rates"' in source
    assert "def cmd_sync_treasury_rates" in source
    assert "fetch_treasury_xml(" in source
    assert "parse_treasury_rates_xml(" in source
    assert "write_treasury_snapshot(" in source
    assert "publication_timestamp_available" in source



def test_analyze_macro_wires_verified_treasury_snapshots_to_curve_features():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert '"analyze-macro"' in source
    assert "load_treasury_snapshots(source_root, as_of=as_of)" in source
    assert "build_treasury_curve_features(records, as_of=as_of)" in source
    assert 'target = settings.data_dir / "macro" / "macro_context.json"' in source



def test_treasury_acquisition_is_blocked_until_source_review_confirmation():
    from argparse import Namespace
    from market_intelligence.cli import cmd_sync_treasury_rates

    result = cmd_sync_treasury_rates(Namespace(
        source_verified=False,
        curve="nominal",
        year=2026,
        timeout=30.0,
    ))

    assert result == 2



def test_analyze_macro_builds_and_persists_macro_evidence_graph():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "from .macro_evidence_graph import build_macro_evidence_graph" in source
    assert 'context["evidence_graph"] = build_macro_evidence_graph(context)' in source
    assert '"macro_evidence_graph_nodes": context["evidence_graph"]["node_count"]' in source
    assert '"macro_evidence_graph_edges": context["evidence_graph"]["edge_count"]' in source



def test_bls_acquisition_cli_is_gated_and_wired_to_local_snapshots():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert 'sub.add_parser(\n        "sync-bls-series"' in source
    assert 'if not args.source_verified:' in source
    assert "fetch_bls_data(" in source
    assert "parse_bls_response(" in source
    assert "write_bls_snapshot(" in source
    assert 'settings.data_dir / "macro" / "bls"' in source


def test_analyze_macro_loads_bls_observations_into_macro_graph():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "load_bls_snapshots(bls_root, as_of=as_of)" in source
    assert "context[\"source_observations\"].extend(bls_records)" in source
    assert "context[\"evidence_graph\"] = build_macro_evidence_graph(context)" in source



def test_analyze_macro_builds_bls_features_before_macro_evidence_graph():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "from .bls_features import build_bls_macro_features" in source
    assert "bls_feature_context = build_bls_macro_features(bls_records, as_of=as_of)" in source
    assert 'context["features"].extend(bls_feature_context["features"])' in source
    assert 'context["evidence_graph"] = build_macro_evidence_graph(context)' in source



def test_analyze_macro_status_uses_combined_treasury_and_bls_features():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert 'context["status"] = "AVAILABLE" if context["features"] else "INSUFFICIENT_DATA"' in source
    assert 'context["treasury_feature_count"] = context["feature_count"]' in source
    assert 'context["bls_feature_count"] = bls_feature_context["feature_count"]' in source



def test_analyze_macro_applies_as_of_to_treasury_archive_loader():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "load_treasury_snapshots(source_root, as_of=as_of)" in source



def test_analyze_macro_loads_release_calendar_as_of_and_exposes_upcoming_events():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "load_bls_release_snapshots(" in source
    assert 'release_calendar_root = settings.data_dir / "macro" / "release_calendar" / "bls"' in source
    assert 'load_bls_release_snapshots(\n            release_calendar_root, as_of=as_of' in source
    assert '"upcoming_events": upcoming_release_events' in source
    assert '"verified_bls_release_calendar_snapshots"' in source


def test_bls_release_calendar_cli_has_manual_source_verification_gate():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    command = source[source.index("def cmd_sync_bls_release_calendar"):source.index("def cmd_sync_bls_series")]
    assert "if not args.source_verified:" in command
    assert '"status": "BLOCKED"' in command
    assert "fetch_bls_release_schedule(" in command



def test_analyze_mtf_wires_historical_context_and_calendar_lookback():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "from .market_history import build_multi_timeframe_market_history" in source
    assert 'context["historical_context"] = build_multi_timeframe_market_history(' in source
    assert 'analyze_mtf.add_argument("--history-days"' in source
    assert 'analyze_mtf.add_argument("--history-timezone"' in source



def test_analyze_mtf_forecast_ledger_is_explicit_opt_in_and_blocks_historical_cutoffs():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert 'analyze_mtf.add_argument("--record-forecast-ledger"' in source
    assert 'if args.record_forecast_ledger and args.as_of is not None:' in source
    assert 'if args.record_forecast_ledger and not args.scenarios_config:' in source
    assert "persist_scenario_ledger_records(" in source



def test_evaluate_forecast_cli_is_registered_and_uses_local_archives():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert 'sub.add_parser(\n        "evaluate-forecast"' in source
    assert "evaluate_and_record_outcome(" in source
    assert "settings.market_data_dir / \"features\" / safe_symbol / timeframe" in source



def test_replay_scenarios_cli_is_registered_and_uses_archived_graphs():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert 'sub.add_parser(\n        "replay-scenarios"' in source
    assert "build_scenario_replay(" in source
    assert '"episode_count": report["episode_count"]' in source
    assert 'settings.market_data_dir / "features" / safe_symbol / timeframe' in source
    assert "input_hashes[f\"{timeframe}:evidence_graph\"]" in source




def test_replay_scenarios_cli_loads_and_hashes_macro_archives():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    command = source[source.index("def cmd_replay_scenarios"):source.index("def cmd_forecast_report")]
    assert "load_treasury_snapshots(" in command
    assert "load_bls_snapshots(" in command
    assert "load_bls_release_snapshots(" in command
    assert "release_schedule_snapshots=release_schedule_snapshots" in command
    assert '_release_archive.get("schedule_snapshots", [])' in command
    assert "ReleaseCalendarError" in command
    assert "macro_observations=macro_observations" in command
    assert 'settings.data_dir / "macro" / "treasury_rates"' in command
    assert 'settings.data_dir / "macro" / "bls"' in command
    assert 'input_hashes[f"macro:{archive_name}:{relative}"]' in command



def test_decision_memory_commands_are_registered_without_execution_actions():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert '"record-decision"' in source
    assert '"close-no-trade-session"' in source
    assert "record_decision(" in source
    assert "record_no_trade_session(" in source
    assert 'forecast_root=settings.data_dir / "forecast_ledger"' in source
    assert '"execution_submitted": False' in source




def test_decision_memory_search_commands_are_registered():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert '"search-decision-memory"' in source
    assert '"search-no-trade-sessions"' in source
    assert "search_decisions(" in source
    assert "search_no_trade_sessions(" in source
    assert 'settings.data_dir / "forecast_ledger"' in source



def test_search_replay_memory_cli_is_registered_and_uses_exact_local_filters():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert '"search-replay-memory"' in source
    assert "search_replay_episodes(" in source
    assert "decision_root=settings.data_dir" in source
    assert 'forecast_root=settings.data_dir / "forecast_ledger"' in source
    assert 'settings.data_dir / "replays"' in source
    assert 'search_memory.add_argument("--scenario-id"' in source
    assert 'search_memory.add_argument("--status"' in source
    assert 'search_memory.add_argument("--hypothesis"' in source



def test_forecast_report_cli_is_registered_and_uses_local_ledger():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert 'sub.add_parser(\n        "forecast-report"' in source
    assert "build_forecast_quality_report(" in source
    assert 'settings.data_dir / "forecast_ledger"' in source



def test_verify_macro_release_cli_is_registered_and_gated():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert '"verify-macro-release"' in source
    assert "def cmd_verify_macro_release" in source
    command = source[source.index("def cmd_verify_macro_release"):source.index("def cmd_sync_bls_release_calendar")]
    assert "if not args.source_verified:" in command
    assert "fetch_release_page(" in command
    assert "verify_release_page(" in command
    assert command.index("fetch_release_page(") < command.index("observed_at = datetime.now(timezone.utc)")
    assert "observed_at=observed_at" in command
    assert "write_release_verification(" in command
    assert 'settings.data_dir / "macro" / "release_verifications"' in command


def test_analyze_macro_loads_verified_release_pages_into_macro_graph():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "load_release_verifications(" in source
    assert 'context["release_verifications"] = release_verifications' in source
    assert 'context["evidence_graph"] = build_macro_evidence_graph(context)' in source
    assert '"verified_macro_release_pages"' in source
    assert '"macro_release_verification_nodes"' in source



def test_verify_macro_release_bls_requires_exact_local_calendar_version():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    command = source[source.index("def cmd_verify_macro_release"):source.index("def cmd_sync_bls_release_calendar")]

    assert '"event_version_id", "event_version_source_id"' in command
    assert "load_bls_release_snapshots(schedule_root)" in command
    assert 'item.get("event_version_id") == event_version_id' in command
    assert "len(matches) != 1" in command
    assert 'schedule_event.get("reference_period") != payload["reference_period"]' in command
    assert '"VERIFIED_LOCAL_SCHEDULE_VERSION"' in command
    assert '"EXTERNAL_REFERENCE_UNVERIFIED"' in command



def test_consensus_ledger_cli_is_registered_and_source_review_gated():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert '"record-consensus-observation"' in source
    assert "def cmd_record_consensus_observation" in source
    command = source[source.index("def cmd_record_consensus_observation"):source.index("def cmd_sync_bls_release_calendar")]
    assert "if not args.source_verified:" in command
    assert "record_consensus_observation(" in command
    assert '"source_edition_id", "aggregation_method", "source_reference"' in command
    assert "load_bls_release_snapshots(schedule_root)" in command
    assert '"FIRST_OBSERVED_BY_SYSTEM"' in command


def test_analyze_macro_loads_consensus_snapshots_into_evidence_graph():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "load_consensus_observations(" in source
    assert 'context["consensus_observations"] = consensus_observations' in source
    assert 'context["release_calendar_events"] = sorted(' in source
    assert '[*release_events, *bea_release_events]' in source
    assert '"macro_consensus_observation_nodes"' in source



def test_record_macro_actual_cli_is_registered_and_source_review_gated():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert '"record-macro-actual"' in source
    assert "def cmd_record_macro_actual" in source
    command = source[
        source.index("def cmd_record_macro_actual"):
        source.index("def cmd_record_consensus_observation")
    ]
    assert "if not args.source_verified:" in command
    assert "load_release_verification(" in command
    assert 'verification.get("public_data_eligible") is not True' in command
    assert 'verification.get("event_version_id") != payload["event_version_id"]' in command
    assert "record_macro_actual_observation(" in command
    assert '"MANUAL_VERIFIED_TRANSCRIPTION"' in command
    assert "first_seen_at =" not in command
    assert '"availability_basis": "FIRST_OBSERVED_BY_SYSTEM"' not in command


def test_analyze_macro_loads_actual_observations_into_evidence_graph():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "load_macro_actual_observations(" in source
    assert 'context["actual_observations"] = actual_observations' in source
    assert '"macro_actual_observation_nodes"' in source
    assert '"macro_actual_revision_count"' in source



def test_record_macro_actual_requires_non_unlinked_release_event_reference():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    command = source[
        source.index("def cmd_record_macro_actual"):
        source.index("def cmd_record_consensus_observation")
    ]
    assert '"VERIFIED_LOCAL_SCHEDULE_VERSION", "EXTERNAL_REFERENCE_UNVERIFIED"' in command
    assert "explicit, non-unlinked event-version reference" in command
    assert '"publisher_release_reference_period": verification["reference_period"]' in command



def test_macro_release_table_inspection_and_exact_extraction_cli_are_registered():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert '"inspect-macro-release-tables"' in source
    assert "def cmd_inspect_macro_release_tables" in source
    assert "inspect_publisher_tables(raw_page)" in source
    assert '"extract-macro-actual"' in source
    assert "def cmd_extract_macro_actual" in source
    command = source[
        source.index("def cmd_extract_macro_actual"):
        source.index("def cmd_record_macro_actual")
    ]
    assert "if not args.source_verified:" in command
    assert "extract_exact_numeric_cell(raw_page" in command
    assert '"PUBLISHER_HTML_TABLE_EXACT_CELL"' in command
    assert "table_fingerprint" in command
    assert "expected_row_label" in command
    assert "expected_column_header" in command
    assert '"expected_cell_text"' in command
    assert 'expected_cell_text != extraction["raw_cell_text"]' in command



def test_methodology_runtime_config_loader_preserves_source_and_scope(tmp_path):
    import json
    from market_intelligence.cli import _load_methodology_runtime_rules

    config = {
        "schema_version": "methodology-runtime-config/0.1.0",
        "rules": [{
            "rule": {
                "rule_id": "rule-1",
                "methodology_id": "WYCKOFF",
                "name": "Reviewed range condition",
                "prerequisites": ["range_defined"],
                "conditions": ["bullish_structure"],
                "invalidation_conditions": ["range_reclaimed"],
                "evidence_ids": ["source-a:p10"],
                "status": "FORMALIZED",
            },
            "predicates": [{
                "source_collection": "structure_events",
                "field": "payload.resulting_trend",
                "operator": "eq",
                "value": "BULLISH",
                "role": "SUPPORTS",
                "timeframe": "H1",
            }],
            "supported_timeframes": ["H1"],
            "supported_instruments": ["XAUUSD"],
            "source_variant": "author-a-v1",
        }],
    }
    path = tmp_path / "methodologies.json"
    path.write_text(json.dumps(config), encoding="utf-8")
    loaded = _load_methodology_runtime_rules(str(path))
    assert len(loaded) == 1
    assert loaded[0].rule.evidence_ids == ("source-a:p10",)
    assert loaded[0].predicates[0].field == "payload.resulting_trend"
    assert loaded[0].source_variant == "author-a-v1"


def test_analysis_commands_expose_methodology_config_and_runtime():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert 'analyze.add_argument("--methodologies-config"' in source
    assert 'analyze_mtf.add_argument("--methodologies-config"' in source
    assert "_load_methodology_runtime_rules(args.methodologies_config)" in source
    assert "evaluate_methodology_rules(" in source
    assert "methodology_assessments=methodology_assessments" in source



def test_analyze_features_integrates_session_vwap_when_session_config_is_supplied():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    command = source[source.index("def cmd_analyze_features"):source.index("def cmd_analyze_mtf")]
    assert "from .vwap import build_session_vwap" in command
    assert 'volume_type="BROKER_TICK_VOLUME"' in command
    assert '"vwap_references": vwap_references' in command
    assert "vwap_references=vwap_references" in command
    assert '"vwap_references.parquet"' in command



def test_analyze_features_wires_explicit_bar_volume_profile_proxy():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "from .volume_profile import build_session_bar_volume_profile" in source
    assert "bar_volume_profile = build_session_bar_volume_profile(" in source
    assert '"bar_volume_profile": bar_volume_profile' in source
    assert "bar_volume_profile=bar_volume_profile" in source
    assert '"bar_volume_profile_file": (bar_volume_profile, "bar_volume_profile.parquet")' in source
    assert 'analyze.add_argument("--profile-config"' in source


def test_analyze_features_wires_session_tpo_proxy():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "from .tpo_profile import build_session_bar_range_tpo" in source
    assert "bar_range_tpo = build_session_bar_range_tpo(" in source
    assert '"bar_range_tpo": bar_range_tpo' in source
    assert "bar_range_tpo=bar_range_tpo" in source
    assert '"bar_range_tpo_file": (bar_range_tpo, "bar_range_tpo.parquet")' in source
    assert 'analyze.add_argument("--tpo-config"' in source

def test_analyze_features_wires_initial_balance_levels():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert "from .initial_balance import build_session_initial_balance" in source
    assert "initial_balance = build_session_initial_balance(" in source
    assert '"initial_balance": initial_balance' in source
    assert "initial_balance=initial_balance" in source
    assert '"initial_balance_file": (initial_balance, "initial_balance.parquet")' in source
    assert 'analyze.add_argument("--initial-balance-config"' in source

def test_analyze_mtf_wires_decision_assessment_and_persistence():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    command = source[source.index("def cmd_analyze_mtf"):source.index("def cmd_evaluate_forecast")]
    assert "assess_decision_context(decision_envelope)" in command
    assert '"decision_assessment"' in command
    assert 'decision_assessment.json' in command
    assert '"decision_assessment_file"' in command


def test_daily_loss_guard_cli_registered():
    from market_intelligence.cli import build_parser
    args=build_parser().parse_args(["evaluate-daily-loss-guard","--input","guard.json"])
    assert args.command=="evaluate-daily-loss-guard"
    assert args.func.__name__=="cmd_evaluate_daily_loss_guard"


def test_cli_registers_persisted_market_review_snapshot_command():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(source_path))
    function_names = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    assert "cmd_market_review_snapshot" in function_names
    assert '"market-review-snapshot"' in source
    assert 'market_review.add_argument("--graph", required=True' in source
    assert 'market_review.add_argument("--context", required=True' in source
    assert 'report["input_fingerprint"]' in source
    assert 'report["execution"]' in source


def test_market_review_local_cli_contract():
    from market_intelligence.cli import cmd_market_review_local, build_parser
    parsed = build_parser().parse_args(["market-review-local", "--symbol", "XAUUSD", "--scenarios-config", "scenarios.json"])
    assert parsed.func is cmd_market_review_local
    assert parsed.symbol == "XAUUSD"
    assert parsed.scenarios_config == "scenarios.json"


def test_cli_registers_market_review_history():
    from market_intelligence.cli import cmd_market_review_history, build_parser
    parsed = build_parser().parse_args(["market-review-history", "--symbol", "XAUUSD", "--limit", "5"])
    assert parsed.func is cmd_market_review_history
    assert parsed.symbol == "XAUUSD"
    assert parsed.limit == 5


def test_market_review_history_zero_limit_is_empty():
    from market_intelligence.cli import cmd_market_review_history
    import argparse
    args = argparse.Namespace(symbol="XAUUSD", limit=0)
    assert cmd_market_review_history(args) == 0


def test_market_review_history_negative_limit_rejected():
    from market_intelligence.cli import cmd_market_review_history
    import argparse
    args = argparse.Namespace(symbol="XAUUSD", limit=-1)
    assert cmd_market_review_history(args) == 2


def test_local_validation_subcommand_is_registered():
 from market_intelligence.cli import build_parser
 parser=build_parser()
 args=parser.parse_args(["local-validate"])
 assert args.command=="local-validate" and callable(args.func)


def test_cli_registers_intelligence_audit_suite():
    from market_intelligence.cli import build_parser

    args = build_parser().parse_args(["intelligence-audit-suite", "--symbol", "EURUSD"])
    assert args.func.__name__ == "cmd_intelligence_audit_suite"
    assert args.min_forecast_sample == 20


def test_intelligence_audit_cli_rejects_nonpositive_sample():
    from market_intelligence.cli import cmd_intelligence_audit_suite
    import argparse

    args = argparse.Namespace(symbol="EURUSD", as_of=None, scenario_evaluations=None,
        min_forecast_sample=0, output=None)
    assert cmd_intelligence_audit_suite(args) == 1


def test_runtime_shadow_cycle_cli_command_is_registered():
    source_path = Path(__file__).parents[1] / "src" / "market_intelligence" / "cli.py"
    source = source_path.read_text(encoding="utf-8")
    assert 'sub.add_parser("runtime-shadow-cycle"' in source
    assert "def cmd_runtime_shadow_cycle" in source
    assert "runtime_shadow_runner_cli" in source
    assert "--event-calendar-json" in source
    assert "--portfolio-snapshot-json" in source
    assert "--portfolio-stress-json" in source
    assert "--candidate-risk-inputs-json" in source
    assert "--forecast-templates-json" in source



def test_runtime_shadow_runner_cli_strictly_loads_local_snapshot_contracts(tmp_path):
    import json
    import pytest
    from market_intelligence.runtime_shadow_runner_cli import _load_runtime_json

    calendar=tmp_path/"calendar.json"
    calendar.write_text(json.dumps({
        "source":"provider","source_as_of":"2026-11-28T10:00:00Z",
        "max_source_age_seconds":3600,"complete":True,"events":[]
    }),encoding="utf-8")
    assert _load_runtime_json(str(calendar),label="calendar",expected="calendar")["complete"] is True
    with pytest.raises(ValueError,match="JSON array"):
        _load_runtime_json(str(calendar),label="rows",expected="list")


def test_runtime_shadow_runner_cli_rejects_nonstandard_json_constants(tmp_path):
    import pytest
    from market_intelligence.runtime_shadow_runner_cli import _load_runtime_json

    payload=tmp_path/"invalid.json"
    payload.write_text('{"account_equity": NaN}',encoding="utf-8")
    with pytest.raises(ValueError,match="non-standard JSON constant"):
        _load_runtime_json(str(payload),label="portfolio",expected="mapping")


def test_runtime_shadow_runner_cli_requires_complete_point_in_time_portfolio_schema():
    from pathlib import Path
    source=Path("src/market_intelligence/runtime_shadow_runner_cli.py").read_text(encoding="utf-8")
    assert '{"observed_at","max_age_seconds","account_equity","positions","limits"}' in source
    assert '{"observed_at","max_age_seconds","exposures","scenarios"}' in source
    assert 'portfolio_observed_at=portfolio_snapshot.get("observed_at")' in source
    assert 'portfolio_stress_observed_at=portfolio_stress.get("observed_at")' in source
    assert 'portfolio_max_age_seconds=portfolio_snapshot.get("max_age_seconds")' in source
    assert 'portfolio_stress_max_age_seconds=portfolio_stress.get("max_age_seconds")' in source
    assert 'forecast_templates=forecast_templates' in source
    assert '"execution_authorized":False' in source


def test_duplicate_json_keys_are_rejected_in_shadow_runner_inputs(tmp_path):
    import pytest
    from market_intelligence.runtime_shadow_runner_cli import _load_runtime_json
    source=tmp_path/"duplicate.json"
    source.write_text('{"observed_at":"2026-11-28T12:00:00Z","observed_at":"2026-11-28T13:00:00Z"}',encoding="utf-8")
    with pytest.raises(ValueError,match="duplicate JSON object key"):
        _load_runtime_json(str(source),label="portfolio",expected="mapping")


def test_runtime_shadow_cli_forwards_opt_in_local_reasoner_flags():
    from pathlib import Path
    source=Path("src/market_intelligence/cli.py").read_text(encoding="utf-8")
    runner=Path("src/market_intelligence/runtime_shadow_runner_cli.py").read_text(encoding="utf-8")
    assert 'if getattr(args,"invoke_local_model",False)' in source
    assert 'argv.append("--invoke-local-model")' in source
    assert 'shadow.add_argument("--invoke-local-model"' in source
    assert 'p.add_argument("--invoke-local-model"' in runner
    assert 'invoke_local_model=a.invoke_local_model' in runner
