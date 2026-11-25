"""Partition metrics for a chronologically split replay dataset; research-only."""
from __future__ import annotations
from .validation_splits import chronological_split, ValidationSplitError
from .paper_metrics import evaluate_closed_paper_results
class ReplayEvaluationError(ValueError): pass
def _metrics(rows):
    if not rows: return {"sample_count":0,"status":"INSUFFICIENT_SAMPLE","expectancy_r":None,"win_rate":None,"profit_factor":None,"max_drawdown_r":None,"wins":0,"losses":0,"breakeven":0}
    try: m=evaluate_closed_paper_results(rows)
    except ValueError as exc: raise ReplayEvaluationError(str(exc)) from exc
    return {"sample_count":m.total,"status":"DESCRIPTIVE_ONLY","expectancy_r":str(m.expectancy_r) if m.expectancy_r is not None else None,"win_rate":str(m.win_rate) if m.win_rate is not None else None,"profit_factor":str(m.profit_factor) if m.profit_factor is not None else None,"max_drawdown_r":str(m.max_drawdown_r) if m.max_drawdown_r is not None else None,"wins":m.wins,"losses":m.losses,"breakeven":m.breakeven}
def evaluate_replay_partitions(records, *, train_fraction=.6, validation_fraction=.2):
    try: split=chronological_split(records,train_fraction=train_fraction,validation_fraction=validation_fraction)
    except ValidationSplitError as exc: raise ReplayEvaluationError(str(exc)) from exc
    report={k:_metrics(split[k]) for k in ("train","validation","test")}
    return {"schema":"replay-partition-evaluation/0.1","partition_sizes":{k:len(split[k]) for k in ("train","validation","test")},"metrics":report,"chronological":True,"randomized":False,"test_set_used_for_tuning":False,"statistical_validation":"NOT_ESTABLISHED","trading_authorized":False,"limitations":["Metrics are descriptive and sample-size sensitive.","No confidence intervals, significance tests, parameter optimization, or robustness checks are performed.","Do not use validation/test results to tune parameters; test partition is held out."]}
