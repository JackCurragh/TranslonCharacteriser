from __future__ import annotations
from pathlib import Path
from typing import Any, Dict
import yaml


def load_config(path: Path | str) -> Dict[str, Any]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Config not found: {p}")
    with p.open("r") as fh:
        cfg = yaml.safe_load(fh) or {}
    # Normalize paths
    proj = cfg.setdefault("project", {})
    proj["root"] = str(Path.cwd())
    for k in ("input_tsv", "output_dir"):
        if k in proj and proj[k] is not None:
            proj[k] = str(Path(proj[k]))
    return cfg
