"""Feature-drift monitoring based on the Population Stability Index."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

PSI_ALERT_THRESHOLD = 0.25
"""PSI above 0.25 indicates significant drift (common rule of thumb)."""


@dataclass
class DriftReport:
    """Per-feature drift assessment."""

    psi_per_feature: np.ndarray
    drifted: np.ndarray
    max_psi: float

    @property
    def any_drift(self) -> bool:
        """True when at least one feature drifted significantly."""
        return bool(np.any(self.drifted))


class DriftMonitor:
    """Compare production feature distributions against a reference.

    Parameters
    ----------
    reference:
        Reference feature matrix ``(n_reference, n_features)``, usually
        the training set.
    n_bins:
        Number of histogram bins for the PSI computation.
    """

    def __init__(self, reference: np.ndarray, n_bins: int = 10) -> None:
        reference = np.asarray(reference, dtype=float)
        if reference.ndim != 2 or reference.shape[0] < 2:
            raise ValueError("reference must be a 2-D matrix with >= 2 rows")
        if n_bins < 2:
            raise ValueError("n_bins must be >= 2")
        self._reference = reference
        self._n_bins = n_bins
        # Bin edges are fixed on the reference distribution (quantiles).
        self._bin_edges = [
            np.unique(
                np.quantile(reference[:, j], np.linspace(0.0, 1.0, n_bins + 1))
            )
            for j in range(reference.shape[1])
        ]

    @staticmethod
    def _psi(expected_pct: np.ndarray, actual_pct: np.ndarray) -> float:
        eps = 1e-6
        expected_pct = np.clip(expected_pct, eps, None)
        actual_pct = np.clip(actual_pct, eps, None)
        return float(np.sum((actual_pct - expected_pct) * np.log(actual_pct / expected_pct)))

    def assess(self, production: np.ndarray) -> DriftReport:
        """Compute per-feature PSI of ``production`` against the reference."""
        production = np.asarray(production, dtype=float)
        if production.ndim != 2:
            raise ValueError("production must be a 2-D matrix")
        if production.shape[1] != self._reference.shape[1]:
            raise ValueError("feature dimension mismatch")

        psi_values = np.zeros(production.shape[1])
        for j in range(production.shape[1]):
            edges = self._bin_edges[j]
            if edges.size < 2:
                psi_values[j] = 0.0  # constant feature, no drift possible
                continue
            ref_hist, _ = np.histogram(self._reference[:, j], bins=edges)
            prod_hist, _ = np.histogram(production[:, j], bins=edges)
            psi_values[j] = self._psi(
                ref_hist / ref_hist.sum(), prod_hist / max(prod_hist.sum(), 1)
            )
        drifted = psi_values > PSI_ALERT_THRESHOLD
        return DriftReport(
            psi_per_feature=psi_values,
            drifted=drifted,
            max_psi=float(psi_values.max()),
        )
