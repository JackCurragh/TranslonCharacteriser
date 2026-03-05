from __future__ import annotations
import math
from pathlib import Path
from typing import Dict

import numpy as np
import pandas as pd
from loguru import logger

from .base import StepIO
from ..pipeline import Context
from ..registry import register


AA = list("ACDEFGHIKLMNPQRSTVWY")


def aa_composition(seq: str) -> Dict[str, float]:
    seq = (seq or "").upper()
    total = len(seq) or 1
    counts = {aa: 0 for aa in AA}
    for c in seq:
        if c in counts:
            counts[c] += 1
    return {k: v / total for k, v in counts.items()}


def kmer_counts(seq: str, k: int = 2) -> Dict[str, float]:
    seq = (seq or "").upper()
    if len(seq) < k:
        return {}
    kmers = {}
    for i in range(len(seq) - k + 1):
        kmer = seq[i:i+k]
        kmers[kmer] = kmers.get(kmer, 0) + 1
    total = max(1, len(seq) - k + 1)
    return {k: v / total for k, v in kmers.items()}


@register("baselines", summary="Length, AA composition, simple k-mers")
class Baselines:
    def run(self, ctx: Context) -> None:
        out = StepIO(ctx.outdir / "baselines")
        df = ctx.df.copy()
        if "peptide" not in df.columns:
            logger.warning("No 'peptide' column in input; baselines will include only length=NaN")
        rows = []
        for _, r in df.iterrows():
            pep = r.get("peptide", None)
            features = {"id": r["id"]}
            features["len_pep"] = len(pep) if isinstance(pep, str) else np.nan
            # AA composition
            comp = aa_composition(pep or "")
            features.update({f"aa_{k}": v for k, v in comp.items()})
            # Simple dipeptide k-mers (sparse)
            k2 = kmer_counts(pep or "", 2)
            for k, v in k2.items():
                features[f"k2_{k}"] = v
            rows.append(features)
        fdf = pd.DataFrame(rows).fillna(0.0)
        out.path("features.tsv").write_text(fdf.to_csv(sep="\t", index=False))
        logger.info(f"Wrote baselines to {out.path('features.tsv')}")
