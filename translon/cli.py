from pathlib import Path
from typing import List, Optional
import typer
from loguru import logger

from .config import load_config
from .pipeline import Pipeline
from .registry import list_steps, resolve_steps
from . import steps as _steps

app = typer.Typer(help="Translon modular analysis pipeline")


@app.command("list-steps")
def cmd_list_steps():
    """List available subworkflows."""
    for name, meta in list_steps().items():
        typer.echo(f"- {name}: {meta.get('summary','')}")


@app.command("init-config")
def cmd_init_config(path: Path = typer.Argument(Path("config.yaml"))):
    """Write a starter config.yaml."""
    if path.exists():
        typer.echo(f"Config already exists at {path}")
        raise typer.Exit(code=1)
    template = """
project:
  input_tsv: data/translons.tsv
  output_dir: artifacts
run:
  steps: [baselines, plm, glm, cluster, classify]
  fail_fast: false
models:
  plm_model: Rostlab/prot_t5_xl_uniref50
  glm_model: InstaDeepAI/nucleotide-transformer-250m-1000g
compute:
  batch_size: 8
  device: auto
  num_workers: 2
""".strip()
    path.write_text(template)
    typer.echo(f"Wrote starter config at {path}")


@app.command("run")
def cmd_run(
    config: Path = typer.Option(Path("config.yaml"), help="Path to YAML config"),
    steps: Optional[List[str]] = typer.Option(None, help="Comma-separated step names to run"),
):
    cfg = load_config(config)
    to_run = steps or cfg.get("run", {}).get("steps", [])
    if not to_run:
        typer.echo("No steps specified. Use --steps or config.run.steps.")
        raise typer.Exit(code=2)
    unknown = [s for s in to_run if s not in list_steps()]
    if unknown:
        typer.echo(f"Unknown steps: {unknown}")
        raise typer.Exit(code=3)

    resolved = resolve_steps(to_run)
    logger.info(f"Running steps: {', '.join([s.name for s in resolved])}")

    p = Pipeline(cfg)
    p.run(resolved)


if __name__ == "__main__":
    app()
