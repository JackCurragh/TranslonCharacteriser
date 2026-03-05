from __future__ import annotations
from pathlib import Path

import numpy as np
import pandas as pd
from loguru import logger

from .base import StepIO
from ..pipeline import Context
from ..registry import register


@register("classify", summary="Simple interpretable classifier if labels are present.")
class Classify:
    def run(self, ctx: Context) -> None:
        out = StepIO(ctx.outdir / "classify")
        df = ctx.df
        if "label" not in df.columns:
            logger.warning("No 'label' column in input; skipping classification.")
            return
        # Reuse best available features
        candidates = [
            ctx.outdir / "plm" / "embeddings.tsv",
            ctx.outdir / "glm" / "embeddings.tsv",
            ctx.outdir / "baselines" / "features.tsv",
        ]
        X = None
        for p in candidates:
            if p.exists():
                feats = pd.read_csv(p, sep='\t')
                if 'id' in feats.columns:
                    merged = df[['id','label']].merge(feats, on='id', how='inner')
                else:
                    merged = feats.assign(label=df['label'].values)
                y = merged['label'].values
                X = merged.drop(columns=[c for c in ['id','label'] if c in merged.columns]).values
                source = p
                break
        if X is None:
            logger.warning("No features/embeddings available for classification.")
            return
        from sklearn.linear_model import LogisticRegression
        from sklearn.model_selection import train_test_split
        from sklearn.metrics import classification_report

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        clf = LogisticRegression(max_iter=200)
        clf.fit(X_train, y_train)
        y_pred = clf.predict(X_test)
        report = classification_report(y_test, y_pred)
        out.path('report.txt').write_text(report)
        out.path('_features_source.txt').write_text(str(source))
        logger.info(f"Wrote classification report to {out.path('report.txt')}")
