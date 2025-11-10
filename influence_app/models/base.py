from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Sequence


@dataclass
class SimulationStep:
    step: int
    activated: Sequence[str | int]
    total_active: int


@dataclass
class SimulationResult:
    model_name: str
    seed_nodes: Sequence[str | int]
    steps: List[SimulationStep] = field(default_factory=list)

    @property
    def total_activated(self) -> int:
        if not self.steps:
            return len(self.seed_nodes)
        return self.steps[-1].total_active

    def to_timeseries(self) -> Dict[str, List[int]]:
        """Return time-step data for plotting."""
        return {
            "steps": [step.step for step in self.steps],
            "activated_counts": [step.total_active for step in self.steps],
        }

