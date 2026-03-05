from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from ..pipeline import Context


class Step(Protocol):
    step_name: str

    def run(self, ctx: Context) -> None: ...


@dataclass
class StepIO:
    outdir: Path

    def path(self, *parts: str) -> Path:
        p = self.outdir.joinpath(*parts)
        p.parent.mkdir(parents=True, exist_ok=True)
        return p
