from __future__ import annotations

from pathlib import Path

import yaml

from llm_eval_bench.models import EvalDataset


def load_dataset(path: Path) -> EvalDataset:
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    return EvalDataset.model_validate(payload)
