# Translon Embeddings – Nextflow Pipeline

This pipeline mirrors a typical Ensembl/nf-core DSL2 layout with `modules/local`, `subworkflows/local`, `workflows`, `conf`, `envs`, and `bin` scripts.

## Quickstart

```
cd /Users/jackt/projects/TranslonEmbeddings
nextflow run . -profile standard \
  --input_tsv data/translons.tsv \
  --outdir artifacts_nf \
  --steps baselines,cluster
```

- Enable PLM embeddings (heavy deps):
```
nextflow run . -profile standard \
  --steps baselines,plm,cluster \
  --features_source plm
```

- Enable GLM embeddings:
```
nextflow run . -profile standard \
  --steps baselines,glm,cluster \
  --features_source glm
```

- Classification (requires `label` column in input TSV):
```
nextflow run . -profile standard \
  --steps baselines,cluster,classify
```

## Parameters
- `--input_tsv`: Tab-separated table with at least `id`; optional `peptide`, `nucleotide`, `nuc_window`, `label`.
- `--outdir`: Output directory (default `artifacts_nf`).
- `--steps`: Comma-separated list from `{baselines,plm,glm,cluster,classify}`.
- `--features_source`: `auto` (prefer PLM→GLM→baselines) or force `plm|glm|baselines` for downstream steps.

## Structure
- `main.nf` – orchestrates selected steps.
- `modules/local/*` – processes with conda envs and `bin/` tools.
- `subworkflows/local/*` – small wrappers emitting standardized outputs.
- `envs/` – conda environments per module group.
- `bin/` – Python scripts implementing each step.

## Notes
- PLM/GLM modules require PyTorch + Transformers; they default to CPU.
- UMAP/HDBSCAN is optional; `cluster.py` falls back to KMeans automatically.
- The pipeline is input-parallel at the table level for now (single file → derived artifacts); future work can shard per-translon if needed.


Examples with kozak/codon + fused features:

```
nextflow run . -profile standard \
  --steps baselines,kozak,codon,cluster \
  --features_source baselines
```

## GPN-Star (phylogeny-aware GLM)

- Choose model pack via `--gpnstar_model`:
  - songlab/gpn-star-hg38-v100-200m (vertebrate)
  - songlab/gpn-star-hg38-m447-200m (mammalian)
  - songlab/gpn-star-hg38-p243-200m (primate)
- Prepare aligned windows (once) using the official WGA processing recipe, then point `--gpnstar_windows` to the resulting per-region windows directory.
  - Install GPN: `pip install git+https://github.com/songlab-cal/gpn.git` (as in their README)
  - See alignment processing: `analysis/gpn-star/wga_processing` in the GPN repo.
- Export regions BED from your TSV (centered windows):
```
nextflow run . -profile standard --steps gpnstar_prep \
  --input_tsv data/translons.tsv --gpnstar_window 512
```
- Run inference (requires windows directory):
```
nextflow run . -profile standard --steps gpnstar \
  --gpnstar_model songlab/gpn-star-hg38-p243-200m \
  --gpnstar_windows /path/to/windows_dir \
  --features_source baselines
```
- Downstream steps automatically fuse `gpnstar.tsv` with your chosen base features for clustering/classification.
