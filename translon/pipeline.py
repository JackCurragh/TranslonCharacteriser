from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
from loguru import logger


@dataclass
class Context:
    cfg: Dict[str, Any]
    df: pd.DataFrame
    outdir: Path


class Pipeline:
    def __init__(self, cfg: Dict[str, Any]):
        self.cfg = cfg
        proj = cfg.get("project", {})
        outdir = Path(proj.get("output_dir", "artifacts"))
        outdir.mkdir(parents=True, exist_ok=True)
        self.outdir = outdir

    def _load_df(self) -> pd.DataFrame:
        proj = self.cfg.get("project", {})
        input_tsv = proj.get("input_tsv", "data/translons.tsv")
        df = pd.read_csv(input_tsv, sep="\t")
        # normalize required columns
        required = ["id"]
        missing = [c for c in required if c not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        return df

    def run(self, steps: List[Any]):
        df = self._load_df()
        ctx = Context(cfg=self.cfg, df=df, outdir=self.outdir)
        fail_fast = self.cfg.get("run", {}).get("fail_fast", False)
        for step in steps:
            name = getattr(step, "step_name", step.__class__.__name__)
            try:
                logger.info(f"➡️  Running step: {name}")
                step.run(ctx)
                logger.success(f"✅ Completed: {name}")
            except Exception as e:
                logger.exception(f"❌ Step failed: {name}: {e}")
                if fail_fast:
                    raise
