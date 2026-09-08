"""Versioned model registry with lifecycle stages.

The registry stores serialised models under ``<root>/<name>/v<n>/`` and
tracks their lifecycle stage (``None`` -> ``Staging`` -> ``Production``
-> ``Archived``) in a JSON index — a lightweight, file-based equivalent
of the MLflow Model Registry.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from mtrp_isac.mlops.model import TrpSelectionNet

VALID_STAGES = ("None", "Staging", "Production", "Archived")


@dataclass
class ModelVersion:
    """Metadata of one registered model version."""

    name: str
    version: int
    stage: str
    path: str
    metrics: dict[str, float]
    registered_at: str


class ModelRegistry:
    """File-based registry for :class:`TrpSelectionNet` models."""

    def __init__(self, root: str | Path) -> None:
        self._root = Path(root)
        self._root.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    def _index_path(self, name: str) -> Path:
        return self._root / name / "index.json"

    def _load_index(self, name: str) -> list[dict[str, object]]:
        index_path = self._index_path(name)
        if not index_path.exists():
            return []
        return json.loads(index_path.read_text())

    def _save_index(self, name: str, entries: list[dict[str, object]]) -> None:
        index_path = self._index_path(name)
        index_path.parent.mkdir(parents=True, exist_ok=True)
        index_path.write_text(json.dumps(entries, indent=2))

    # ------------------------------------------------------------------
    def register(
        self,
        name: str,
        model: TrpSelectionNet,
        metrics: dict[str, float] | None = None,
    ) -> ModelVersion:
        """Register a new version of ``name``; returns its metadata."""
        if not name:
            raise ValueError("model name must be non-empty")
        entries = self._load_index(name)
        version = max((int(e["version"]) for e in entries), default=0) + 1
        model_dir = self._root / name / f"v{version}"
        model_file = model.save(model_dir / "model.json")
        entry = ModelVersion(
            name=name,
            version=version,
            stage="None",
            path=str(model_file),
            metrics=dict(metrics or {}),
            registered_at=datetime.now(timezone.utc).isoformat(),
        )
        entries.append(asdict(entry))
        self._save_index(name, entries)
        return entry

    def transition_stage(self, name: str, version: int, stage: str) -> ModelVersion:
        """Move a registered version to a new lifecycle stage."""
        if stage not in VALID_STAGES:
            raise ValueError(f"stage must be one of {VALID_STAGES}")
        entries = self._load_index(name)
        for entry in entries:
            if int(entry["version"]) == version:
                entry["stage"] = stage
                self._save_index(name, entries)
                return ModelVersion(**entry)  # type: ignore[arg-type]
        raise KeyError(f"model '{name}' version {version} not found")

    def latest_version(self, name: str, stage: str | None = None) -> ModelVersion:
        """Return the newest version, optionally filtered by stage."""
        entries = self._load_index(name)
        if stage is not None:
            if stage not in VALID_STAGES:
                raise ValueError(f"stage must be one of {VALID_STAGES}")
            entries = [e for e in entries if e["stage"] == stage]
        if not entries:
            raise KeyError(f"no registered model '{name}' for stage {stage!r}")
        entry = max(entries, key=lambda e: int(e["version"]))
        return ModelVersion(**entry)  # type: ignore[arg-type]

    def load_model(self, name: str, version: int | None = None) -> TrpSelectionNet:
        """Load a registered model (latest version when unspecified)."""
        if version is None:
            return TrpSelectionNet.load(self.latest_version(name).path)
        entries = self._load_index(name)
        for entry in entries:
            if int(entry["version"]) == version:
                return TrpSelectionNet.load(str(entry["path"]))
        raise KeyError(f"model '{name}' version {version} not found")
