"""Lightweight MLflow-style experiment tracking.

Runs are stored as JSON files under ``<root>/<experiment>/<run_id>/``
with ``params.json``, ``metrics.json`` and an ``artifacts/`` folder, so
experiments can be diffed and audited without any external service.
"""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class Run:
    """Handle of one tracking run."""

    run_id: str
    experiment: str
    root: Path
    params: dict[str, object] = field(default_factory=dict)
    metrics: dict[str, float] = field(default_factory=dict)

    @property
    def run_dir(self) -> Path:
        return self.root / self.experiment / self.run_id


class ExperimentTracker:
    """Local experiment tracker.

    Parameters
    ----------
    root:
        Directory under which all experiments are stored.
    """

    def __init__(self, root: str | Path) -> None:
        self._root = Path(root)
        self._root.mkdir(parents=True, exist_ok=True)

    def start_run(self, experiment: str, run_id: str | None = None) -> Run:
        """Start a new run in ``experiment``."""
        if not experiment:
            raise ValueError("experiment name must be non-empty")
        run_id = run_id or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        run = Run(run_id=run_id, experiment=experiment, root=self._root)
        (run.run_dir / "artifacts").mkdir(parents=True, exist_ok=False)
        (run.run_dir / "params.json").write_text("{}")
        (run.run_dir / "metrics.json").write_text("{}")
        return run

    @staticmethod
    def log_param(run: Run, key: str, value: object) -> None:
        """Record a parameter on the run."""
        run.params[key] = value
        ExperimentTracker._flush(run, "params.json", run.params)

    @staticmethod
    def log_metric(run: Run, key: str, value: float) -> None:
        """Record a scalar metric on the run."""
        run.metrics[key] = float(value)
        ExperimentTracker._flush(run, "metrics.json", run.metrics)

    @staticmethod
    def log_artifact(run: Run, path: str | Path) -> Path:
        """Copy a file into the run's artifact store."""
        source = Path(path)
        if not source.exists():
            raise FileNotFoundError(f"artifact not found: {source}")
        destination = run.run_dir / "artifacts" / source.name
        shutil.copyfile(source, destination)
        return destination

    @staticmethod
    def load_metrics(root: str | Path, experiment: str, run_id: str) -> dict[str, float]:
        """Load the metrics of a finished run."""
        metrics_path = Path(root) / experiment / run_id / "metrics.json"
        if not metrics_path.exists():
            raise FileNotFoundError(f"run not found: {experiment}/{run_id}")
        return json.loads(metrics_path.read_text())

    @staticmethod
    def _flush(run: Run, filename: str, payload: dict[str, object]) -> None:
        (run.run_dir / filename).write_text(json.dumps(payload, indent=2))
