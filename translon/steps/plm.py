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
        logger.warning(f"PLM embeddings unavailable (install extras 'plm'): {e}")
        return None, None


@register("plm", summary="Protein LM embeddings (CLS/mean) and perplexity proxy if available.")
class PLMEmbeddings:
    def run(self, ctx: Context) -> None:
        out = StepIO(ctx.outdir / "plm")
        df = ctx.df
        if "peptide" not in df.columns:
            logger.warning("No 'peptide' column; skipping PLM embeddings.")
            return
        AutoModel, AutoTokenizer = _try_import_transformers()
        model_name: str = ctx.cfg.get("models", {}).get("plm_model", "Rostlab/prot_t5_xl_uniref50")
        if AutoModel is None:
            # Write a stub manifest so downstream steps can detect missing artifacts
            out.path("README.txt").write_text(
                "PLM not run: missing transformers/torch. Install with `pip install .[plm]`.\n"
            )
            return
        import torch  # ensure torch is in scope for no_grad
        tokenizer = AutoTokenizer.from_pretrained(model_name, do_lower_case=False)
        model = AutoModel.from_pretrained(model_name)
        model.eval()

        sequences = [s.replace(" ", "") for s in df["peptide"].fillna("")]
        # Simple mean-pooled embeddings
        all_vecs = []
        batch_size = int(ctx.cfg.get("compute", {}).get("batch_size", 8))
        for i in range(0, len(sequences), batch_size):
            batch = sequences[i:i+batch_size]
            inputs = tokenizer(batch, return_tensors="pt", padding=True, truncation=True)
            with torch.no_grad():
                outputs = model(**inputs)
                last_hidden = outputs.last_hidden_state  # (B, T, H)
                mask = inputs["attention_mask"].unsqueeze(-1)
                summed = (last_hidden * mask).sum(dim=1)
                counts = mask.sum(dim=1).clamp(min=1)
                mean = (summed / counts).cpu().numpy()
                all_vecs.append(mean)
        import numpy as np
        X = np.vstack(all_vecs) if len(all_vecs) else np.zeros((len(sequences), model.config.hidden_size))
        emb = pd.DataFrame(X)
        emb.insert(0, "id", df["id"].values)
        out.path("embeddings.tsv").write_text(emb.to_csv(sep="\t", index=False))
        logger.info(f"Wrote PLM embeddings to {out.path('embeddings.tsv')}")
