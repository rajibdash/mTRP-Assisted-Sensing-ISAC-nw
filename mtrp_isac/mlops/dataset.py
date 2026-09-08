"""Synthetic dataset generation for the TRP selection model.

Datasets are generated directly from the system-level simulation so the
feature distribution seen at training time matches the deployed network
by construction. Each sample corresponds to one TRP observation of one
sensing burst.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from mtrp_isac.simulation.agents import TrpAgent
from mtrp_isac.simulation.channel import PropagationChannel
from mtrp_isac.simulation.config import IsacSystemConfig, build_default_config

FEATURE_NAMES: tuple[str, ...] = (
    "metric_sigma",
    "snr_db",
    "range_m",
    "trp_index",
    "distance_to_centre_m",
)
"""Ordered names of the per-TRP feature vector."""


@dataclass
class SensingDataset:
    """Container for features, labels, and normalisation statistics."""

    features: np.ndarray
    labels: np.ndarray
    feature_mean: np.ndarray
    feature_std: np.ndarray

    @property
    def n_samples(self) -> int:
        return int(self.features.shape[0])

    def normalised_features(self) -> np.ndarray:
        """Return z-score normalised features using training statistics."""
        return (self.features - self.feature_mean) / self.feature_std


def _features_from_observation(
    obs: "AgentObservationLike", config: IsacSystemConfig
) -> np.ndarray:
    centre = config.trp_positions[:, :2].mean(axis=0)
    trp_xy = config.trp_positions[obs.trp_index, :2]
    return np.array(
        [
            obs.metric_sigma,
            np.clip(obs.snr_db, -60.0, 60.0),
            obs.range_m,
            float(obs.trp_index),
            float(np.linalg.norm(trp_xy - centre)),
        ]
    )


class AgentObservationLike:  # typing helper only (avoids a runtime import cycle)
    trp_index: int
    metric_sigma: float
    snr_db: float
    range_m: float


def generate_dataset(
    config: IsacSystemConfig | None = None,
    n_target_trials: int = 120,
    n_clutter_trials: int = 120,
    seed: int | None = None,
) -> SensingDataset:
    """Generate a labelled dataset of per-TRP sensing observations.

    Labels are 1 when the corresponding observation stems from a burst
    where a UAV was actually present, 0 otherwise.

    Parameters
    ----------
    config:
        System configuration; ``build_default_config()`` when omitted.
    n_target_trials / n_clutter_trials:
        Number of bursts with/without a UAV.
    seed:
        Optional seed overriding ``config.seed`` for reproducibility.

    Returns
    -------
    SensingDataset
        Features of shape ``(n_trp * (n_target_trials + n_clutter_trials),
        len(FEATURE_NAMES))`` and binary labels.
    """
    if n_target_trials < 1 or n_clutter_trials < 1:
        raise ValueError("trial counts must be positive")
    config = config or build_default_config()
    eff_seed = config.seed if seed is None else seed
    rng = np.random.default_rng(eff_seed + 7)

    agents: list[TrpAgent] = [
        TrpAgent(
            trp_index=i,
            position_m=config.trp_positions[i],
            channel=PropagationChannel(config, seed=eff_seed + 500 + i),
            config=config,
        )
        for i in range(config.n_trp)
    ]

    def random_position() -> np.ndarray:
        r = config.area_radius_m * np.sqrt(rng.uniform())
        theta = rng.uniform(0.0, 2.0 * np.pi)
        centre = config.trp_positions[:, :2].mean(axis=0)
        return np.array(
            [centre[0] + r * np.cos(theta), centre[1] + r * np.sin(theta),
             config.uav_altitude_m]
        )

    rows: list[np.ndarray] = []
    labels: list[float] = []
    for present in (True, False):
        trials = n_target_trials if present else n_clutter_trials
        for _ in range(trials):
            position = random_position() if present else None
            for agent in agents:
                obs = agent.sense(position)
                rows.append(_features_from_observation(obs, config))
                labels.append(1.0 if present else 0.0)

    features = np.vstack(rows)
    labels_arr = np.asarray(labels, dtype=float)
    feature_mean = features.mean(axis=0)
    feature_std = features.std(axis=0)
    feature_std = np.where(feature_std < 1e-12, 1.0, feature_std)
    return SensingDataset(
        features=features,
        labels=labels_arr,
        feature_mean=feature_mean,
        feature_std=feature_std,
    )
