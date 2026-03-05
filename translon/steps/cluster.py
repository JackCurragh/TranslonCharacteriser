from __future__ import annotations
from pathlib import Path

import numpy as np
import pandas as pd
from loguru import logger

from .base import StepIO
from ..pipeline import Context
from ..registry import register


@register("cluster", summary="UMAP + HDBSCAN on available features/embeddings.")
class Cluster:
    def run(self, ctx: Context) -> None:
        out = StepIO(ctx.outdir / "cluster")
        # Load features in priority: PLM, GLM, Baselines
        candidates = [
            ctx.outdir / "plm" / "embeddings.tsv",
            ctx.outdir / "glm" / "embeddings.tsv",
            ctx.outdir / "baselines" / "features.tsv",
        ]
        X = None
        for p in candidates:
            if p.exists():
                df = pd.read_csv(p, sep="\t")
                X = df.drop(columns=[c for c in ["id"] if c in df.columns]).values
                ids = df["id"].values if "id" in df.columns else np.arange(len(df))
                source = p
                break
        if X is None:
            logger.warning("No features or embeddings found; run baselines/plm/glm first.")
            return
        # Try UMAP/HDBSCAN if available; otherwise KMeans fallback
        try:
            import umap
            import hdbscan
            reducer = umap.UMAP(n_neighbors=15, min_dist=0.1, metric="cosine", random_state=42)
            Z = reducer.fit_transform(X)
            clusterer = hdbscan.HDBSCAN(min_cluster_size=20, metric="euclidean")
            labels = clusterer.fit_predict(Z)
            method = "umap+hdbscan"
        except Exception as e:
            logger.warning(f"UMAP/HDBSCAN not available, using KMeans fallback: {e}")
            from sklearn.cluster import KMeans
            k = 10
            km = KMeans(n_clusters=k, n_init=10, random_state=42)
            labels = km.fit_predict(X)
            Z = None
            method = "kmeans"
        out_df = pd.DataFrame({"id": ids, "cluster": labels})
        out.path("clusters.tsv").write_text(out_df.to_csv(sep='\t', index=False))
        if Z is not None:
            emb2d = pd.DataFrame(Z, columns=["x", "y"])
            emb2d.insert(0, "id", ids)
            out.path("umap.tsv").write_text(emb2d.to_csv(sep='\t', index=False))
        out.path("_source.txt").write_text(str(source))
        out.path("_method.txt").write_text(method)
        logger.info(f"Wrote clustering outputs to {out.outdir}")
