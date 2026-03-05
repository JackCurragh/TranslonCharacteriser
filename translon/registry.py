from __future__ import annotations
from typing import Callable, Dict, Type

_REGISTRY: Dict[str, Type] = {}
_META: Dict[str, dict] = {}


def register(name: str, *, summary: str = "") -> Callable[[Type], Type]:
    def deco(cls: Type) -> Type:
        if name in _REGISTRY:
            raise ValueError(f"Step already registered: {name}")
        _REGISTRY[name] = cls
        _META[name] = {"summary": summary}
        cls.step_name = name
        return cls
    return deco


def list_steps() -> Dict[str, dict]:
    return dict(_META)


def resolve_steps(names: list[str]) -> list:
    return [_REGISTRY[n]() for n in names]
