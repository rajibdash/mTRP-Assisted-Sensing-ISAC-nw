"""AI/ML-Ops tooling for ML-assisted multi-TRP ISAC sensing.

This subpackage implements a small, dependency-light MLOps stack:

* :class:`~mtrp_isac.mlops.model.TrpSelectionNet` — a NumPy MLP that
  predicts, per TRP, whether its echo contains a UAV detection, so the
  fusion centre can prioritise the most reliable TRPs.
* :mod:`~mtrp_isac.mlops.dataset` — synthetic dataset generation from
  the system-level simulation.
* :mod:`~mtrp_isac.mlops.training` — reproducible training loop.
* :mod:`~mtrp_isac.mlops.evaluation` — detection/localisation metrics.
* :class:`~mtrp_isac.mlops.registry.ModelRegistry` — versioned model
  storage with lifecycle stages (None -> Staging -> Production).
* :class:`~mtrp_isac.mlops.tracking.ExperimentTracker` — MLflow-style
  local experiment tracking (runs, parameters, metrics, artefacts).
* :class:`~mtrp_isac.mlops.inference.InferenceService` — batch/online
  inference wrapper around the production model.
* :class:`~mtrp_isac.mlops.monitoring.DriftMonitor` — population
  stability index (PSI) based feature-drift monitoring.
"""

from mtrp_isac.mlops.dataset import SensingDataset, generate_dataset
from mtrp_isac.mlops.evaluation import (
    DetectorMetrics,
    LocaliserMetrics,
    evaluate_detector,
    evaluate_localiser,
)
from mtrp_isac.mlops.inference import InferenceService
from mtrp_isac.mlops.model import TrpSelectionNet
from mtrp_isac.mlops.monitoring import DriftMonitor, DriftReport
from mtrp_isac.mlops.registry import ModelRegistry, ModelVersion
from mtrp_isac.mlops.tracking import ExperimentTracker
from mtrp_isac.mlops.training import TrainingResult, train

__all__ = [
    "DetectorMetrics",
    "DriftMonitor",
    "DriftReport",
    "ExperimentTracker",
    "InferenceService",
    "LocaliserMetrics",
    "ModelRegistry",
    "ModelVersion",
    "SensingDataset",
    "TrainingResult",
    "TrpSelectionNet",
    "evaluate_detector",
    "evaluate_localiser",
    "generate_dataset",
    "train",
]
