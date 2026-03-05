from __future__ import annotations
from pathlib import Path
from typing import Optional

import pandas as pd
from loguru import logger

from .base import StepIO
from ..pipeline import Context
from ..registry import register


def _try_import_transformers():
    try:
        import torch  # noqa: F401
        from transformers import AutoModel, AutoTokenizer
        return AutoModel, AutoTokenizer
    except Exception as e:
        logger.warning(f"GLM embeddings unavailable (install extras 'glm'): {e}")
        return None, None


@register("glm", summary="Nucleotide context embeddings for +/- windows around translons.")
class GLMEmbeddings:
    def run(self, ctx: Context) -> None:
        out = StepIO(ctx.outdir / "glm")
        df = ctx.df
        # Expect columns: nuc_window (string around translon) or nucleotide (coding seq)
        if "nuc_window" not in df.columns and "nucleotide" not in df.columns:
            logger.warning("No 'nuc_window' or 'nucleotide' column; skipping GLM embeddings.")
            return
        AutoModel, AutoTokenizer = _try_import_transformers()
        model_name: str = ctx.cfg.get("models", {}).get("glm_model", "InstaDeepAI/nucleotide-transformer-250m-1000g")
        if AutoModel is None:
            out.path("README.txt").write_text(
                "GLM not run: missing transformers/torch. Install with `pip install .[glm]`.\n"
            )
            return
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        import torch
        model = AutoModel.from_pretrained(model_name)
        model.eval()

        import numpy as np
        sequences = df.get("nuc_window", df.get("nucleotide", pd.Series([""] * len(df))))
        sequences = [s.replace(" ", "").upper() for s in sequences]
        all_vecs = []
        batch_size = int(ctx.cfg.get("compute", {}).get("batch_size", 8))
        for i in range(0, len(sequences), batch_size):
            batch = sequences[i:i+batch_size]
            inputs = tokenizer(batch, return_tensors="pt", padding=True, truncation=True)
            with torch.no_grad():
                outputs = model(**inputs)
                last_hidden = outputs.last_hidden_state
                mask = inputs["attention_mask"].unsqueeze(-1)
                mean = (last_hidden * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1)
                all_vecs.append(mean.cpu().numpy())
        X = np.vstack(all_vecs) if len(all_vecs) else np.zeros((len(sequences), model.config.hidden_size))
        emb = pd.DataFrame(X)
        emb.insert(0, "id", df["id"].values)
        out.path("embeddings.tsv").write_text(emb.to_csv(sep="\t", index=False))
        logger.info(f"Wrote GLM embeddings to {out.path('embeddings.tsv')}")
