"""Inference service wrapping the production TRP selection model."""

from __future__ import annotations

import numpy as np

from mtrp_isac.mlops.model import TrpSelectionNet
from mtrp_isac.mlops.registry import ModelRegistry


class InferenceService:
    """Serve the production model for batch and single predictions.

    The service pins the normalisation statistics captured at training
    time so inference-time preprocessing matches the training pipeline
    exactly (a classic training/serving skew guard).
    """

    def __init__(
        self,
        model: TrpSelectionNet,
        feature_mean: np.ndarray,
        feature_std: np.ndarray,
        threshold: float = 0.5,
    ) -> None:
        self._model = model
        self._mean = np.asarray(feature_mean, dtype=float)
        self._std = np.where(np.asarray(feature_std, dtype=float) < 1e-12, 1.0,
                             np.asarray(feature_std, dtype=float))
        if not 0.0 < threshold < 1.0:
            raise ValueError("threshold must be in (0, 1)")
        self._threshold = threshold

    @classmethod
    def from_registry(
        cls,
        registry: ModelRegistry,
        name: str,
        feature_mean: np.ndarray,
        feature_std: np.ndarray,
        threshold: float = 0.5,
    ) -> "InferenceService":
        """Load the latest *Production* model from a registry."""
        version = registry.latest_version(name, stage="Production")
        return cls(
            model=TrpSelectionNet.load(version.path),
            feature_mean=feature_mean,
            feature_std=feature_std,
            threshold=threshold,
        )

    def predict_proba(self, features: np.ndarray) -> np.ndarray:
        """Return per-sample detection probabilities."""
        features = np.asarray(features, dtype=float)
        if features.ndim == 1:
            features = features[None, :]
        normalised = (features - self._mean) / self._std
        return self._model.predict_proba(normalised)

    def predict(self, features: np.ndarray) -> np.ndarray:
        """Return hard detection decisions."""
        return (self.predict_proba(features) >= self._threshold).astype(int)

    def rank_trps(self, features: np.ndarray) -> np.ndarray:
        """Return TRP indices sorted by descending detection confidence."""
        return np.argsort(-self.predict_proba(features), kind="stable")
