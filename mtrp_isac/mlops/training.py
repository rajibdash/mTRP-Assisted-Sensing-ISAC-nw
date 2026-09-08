"""Reproducible training pipeline for the TRP selection model."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from mtrp_isac.mlops.dataset import SensingDataset
from mtrp_isac.mlops.model import TrpSelectionNet


@dataclass
class TrainingResult:
    """Outcome of a training run."""

    model: TrpSelectionNet
    final_loss: float
    loss_history: list[float] = field(default_factory=list)
    epochs: int = 0


def train(
    dataset: SensingDataset,
    hidden_units: int = 16,
    learning_rate: float = 0.05,
    epochs: int = 200,
    batch_size: int = 64,
    seed: int = 0,
) -> TrainingResult:
    """Train a :class:`TrpSelectionNet` with mini-batch gradient descent.

    Parameters
    ----------
    dataset:
        Training dataset (features are z-score normalised internally).
    hidden_units / learning_rate / epochs / batch_size:
        Standard hyperparameters.
    seed:
        Seed for weight initialisation and batch shuffling.

    Returns
    -------
    TrainingResult
        The trained model and its training history.
    """
    if epochs < 1 or batch_size < 1 or learning_rate <= 0:
        raise ValueError("invalid hyperparameters")
    x = dataset.normalised_features()
    y = dataset.labels
    rng = np.random.default_rng(seed)

    model = TrpSelectionNet(
        n_features=x.shape[1], hidden_units=hidden_units, seed=seed
    )
    history: list[float] = []
    for _ in range(epochs):
        order = rng.permutation(x.shape[0])
        epoch_loss = 0.0
        n_batches = 0
        for start in range(0, x.shape[0], batch_size):
            idx = order[start : start + batch_size]
            epoch_loss += model.gradient_step(x[idx], y[idx], learning_rate)
            n_batches += 1
        history.append(epoch_loss / max(n_batches, 1))

    return TrainingResult(
        model=model,
        final_loss=history[-1],
        loss_history=history,
        epochs=epochs,
    )
