# Translon Embeddings Pipeline

Modular, config-driven pipeline to explore regulatory translons vs protein-coding genes using:
- Baselines (length, AA composition, k-mers)
- PLM embeddings (protein LMs; optional)
- GLM embeddings (nucleotide context LMs; optional)
- Unsupervised clustering (UMAP+HDBSCAN or KMeans fallback)
- Simple classification (if labels available)

## Install

```bash
cd /Users/jackt/projects/TranslonEmbeddings
python -m venv .venv && source .venv/bin/activate
pip install -e .
# Optional extras
# pip install -e .[plm]
# pip install -e .[glm]
# pip install -e .[unsup]
```

## Quickstart

```bash
# Write starter config
translon init-config /Users/jackt/projects/TranslonEmbeddings/config.yaml

# Or use the minimal example config
cp examples/config.min.yaml config.yaml

# Ensure example data exists
ls -l data/translons.tsv

# Run selected steps
translon run --config config.yaml --steps baselines,cluster

# List steps
translon list-steps
```

## Data schema

Input TSV (tab-separated) at `project.input_tsv` with columns:
- `id` (required): unique id per translon
- `peptide` (optional): amino-acid sequence
- `nucleotide` (optional): coding sequence (RNA-like)
- `type` (optional): e.g., CDS, uORF, dORF, sORF, readthrough
- `nuc_window` (optional): nucleotide context window around translon
- `label` (optional): supervised label, e.g., `coding` vs `reg`

## Outputs

Artifacts in `project.output_dir` per step:
- `baselines/features.tsv`
- `plm/embeddings.tsv` (if PLM enabled)
- `glm/embeddings.tsv` (if GLM enabled)
- `cluster/clusters.tsv`, `cluster/umap.tsv` (if UMAP available)
- `classify/report.txt` (if labels available)

## Extending with new subworkflows

Add a new file under `translon/steps/your_step.py`:

```python
from ..registry import register
from .base import StepIO
from ..pipeline import Context

@register("your_step", summary="One-line summary")
class YourStep:
    def run(self, ctx: Context) -> None:
        out = StepIO(ctx.outdir / "your_step")
        # read ctx.df, write to out.path("artifact.tsv")
```

Then invoke with `translon run --steps your_step`.

## Notes
- PLM/GLM embeddings require `transformers` and `torch`; installation hints are in stubs.
- Unsupervised step uses UMAP+HDBSCAN when available; falls back to KMeans.
- The pipeline aims to be safe by default: graceful skips when inputs or deps are missing.

