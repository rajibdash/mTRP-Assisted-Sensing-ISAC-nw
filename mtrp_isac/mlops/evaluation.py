"""Evaluation metrics for ML-assisted sensing models."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from mtrp_isac.mlops.dataset import SensingDataset
from mtrp_isac.mlops.model import TrpSelectionNet


@dataclass
class DetectorMetrics:
    """Binary-classification metrics of the per-TRP detector."""

    accuracy: float
    precision: float
    recall: float
    f1: float
    true_positive_rate: float
    false_positive_rate: float

    def summary(self) -> dict[str, float]:
        return {
            "accuracy": self.accuracy,
            "precision": self.precision,
            "recall": self.recall,
            "f1": self.f1,
            "true_positive_rate": self.true_positive_rate,
            "false_positive_rate": self.false_positive_rate,
        }


@dataclass
class LocaliserMetrics:
    """Localisation metrics of a position estimator."""

    rmse_m: float
    cep50_m: float
    n_samples: int

    def summary(self) -> dict[str, float]:
        return {
            "rmse_m": self.rmse_m,
            "cep50_m": self.cep50_m,
            "n_samples": float(self.n_samples),
        }


def evaluate_detector(
    model: TrpSelectionNet, dataset: SensingDataset, threshold: float = 0.5
) -> DetectorMetrics:
    """Compute classification metrics of the model on a dataset."""
    if not 0.0 < threshold < 1.0:
        raise ValueError("threshold must be in (0, 1)")
    x = (dataset.features - dataset.feature_mean) / dataset.feature_std
    predictions = model.predict(x, threshold=threshold)
    truth = dataset.labels.astype(int)

    tp = int(np.sum((predictions == 1) & (truth == 1)))
    tn = int(np.sum((predictions == 0) & (truth == 0)))
    fp = int(np.sum((predictions == 1) & (truth == 0)))
    fn = int(np.sum((predictions == 0) & (truth == 1)))

    accuracy = (tp + tn) / max(tp + tn + fp + fn, 1)
    precision = tp / max(tp + fp, 1)
    recall = tp / max(tp + fn, 1)
    f1 = 2 * precision * recall / max(precision + recall, 1e-12)
    tpr = tp / max(tp + fn, 1)
    fpr = fp / max(fp + tn, 1)
    return DetectorMetrics(
        accuracy=float(accuracy),
        precision=float(precision),
        recall=float(recall),
        f1=float(f1),
        true_positive_rate=float(tpr),
        false_positive_rate=float(fpr),
    )


def evaluate_localiser(
    estimates_m: np.ndarray, ground_truth_m: np.ndarray
) -> LocaliserMetrics:
    """Compute RMSE and CEP50 of 3D position estimates.

    CEP50 is the median of the horizontal (2D) error, the standard
    circular-error-probable figure of merit used in localisation.
    """
    estimates_m = np.asarray(estimates_m, dtype=float)
    ground_truth_m = np.asarray(ground_truth_m, dtype=float)
    if estimates_m.shape != ground_truth_m.shape or estimates_m.ndim != 2:
        raise ValueError("estimates and ground truth must both be (n, 3)")
    if estimates_m.shape[0] == 0:
        raise ValueError("at least one sample is required")
    errors_3d = np.linalg.norm(estimates_m - ground_truth_m, axis=1)
    errors_2d = np.linalg.norm(estimates_m[:, :2] - ground_truth_m[:, :2], axis=1)
    return LocaliserMetrics(
        rmse_m=float(np.sqrt(np.mean(errors_3d**2))),
        cep50_m=float(np.median(errors_2d)),
        n_samples=int(estimates_m.shape[0]),
    )
