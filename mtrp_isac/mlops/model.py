"""NumPy implementation of the TRP selection network.

:class:`TrpSelectionNet` is a two-layer multi-layer perceptron trained
with mini-batch gradient descent on the binary cross-entropy loss. It
maps the per-TRP sensing features (detection metric, SNR, range,
geometry) to the probability that the TRP echo contains a genuine UAV
detection, allowing the fusion centre to prioritise reliable TRPs.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

MODEL_FORMAT_VERSION = 1


def _relu(x: np.ndarray) -> np.ndarray:
    return np.maximum(x, 0.0)


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


@dataclass
class TrpSelectionNet:
    """Two-layer MLP for per-TRP detection confidence estimation.

    Parameters
    ----------
    n_features:
        Dimension of the input feature vector.
    hidden_units:
        Number of units in the hidden layer.
    seed:
        Seed for weight initialisation.
    """

    n_features: int
    hidden_units: int = 16
    seed: int = 0
    w1: np.ndarray = field(init=False)
    b1: np.ndarray = field(init=False)
    w2: np.ndarray = field(init=False)
    b2: np.ndarray = field(init=False)

    def __post_init__(self) -> None:
        if self.n_features < 1 or self.hidden_units < 1:
            raise ValueError("n_features and hidden_units must be positive")
        rng = np.random.default_rng(self.seed)
        # He initialisation for the ReLU layer.
        self.w1 = rng.standard_normal((self.n_features, self.hidden_units)) * np.sqrt(
            2.0 / self.n_features
        )
        self.b1 = np.zeros(self.hidden_units)
        self.w2 = rng.standard_normal(self.hidden_units) * np.sqrt(
            2.0 / self.hidden_units
        )
        self.b2 = np.zeros(1)

    # ------------------------------------------------------------------
    # Forward / backward
    # ------------------------------------------------------------------
    def forward(self, x: np.ndarray) -> tuple[np.ndarray, dict[str, np.ndarray]]:
        """Forward pass returning probabilities and the cache for backprop."""
        z1 = x @ self.w1 + self.b1
        a1 = _relu(z1)
        z2 = a1 @ self.w2 + self.b2
        p = _sigmoid(z2)
        cache = {"x": x, "z1": z1, "a1": a1, "p": p}
        return p, cache

    def predict_proba(self, x: np.ndarray) -> np.ndarray:
        """Predict the probability of a genuine detection per sample."""
        x = np.asarray(x, dtype=float)
        if x.ndim == 1:
            x = x[None, :]
        if x.shape[1] != self.n_features:
            raise ValueError(
                f"expected {self.n_features} features, got {x.shape[1]}"
            )
        p, _ = self.forward(x)
        return p

    def predict(self, x: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        """Hard decision at the given probability threshold."""
        return (self.predict_proba(x) >= threshold).astype(int)

    # ------------------------------------------------------------------
    # Training step
    # ------------------------------------------------------------------
    def loss(self, x: np.ndarray, y: np.ndarray) -> float:
        """Binary cross-entropy loss."""
        p, _ = self.forward(x)
        eps = 1e-12
        return float(-np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps)))

    def gradient_step(self, x: np.ndarray, y: np.ndarray, lr: float) -> float:
        """One gradient-descent step on a mini-batch; returns the loss."""
        p, cache = self.forward(x)
        n = x.shape[0]
        dz2 = (p - y) / n
        dw2 = cache["a1"].T @ dz2
        db2 = np.array([np.sum(dz2)])
        da1 = np.outer(dz2, self.w2)
        dz1 = da1 * (cache["z1"] > 0)
        dw1 = cache["x"].T @ dz1
        db1 = dz1.sum(axis=0)

        self.w1 -= lr * dw1
        self.b1 -= lr * db1
        self.w2 -= lr * dw2
        self.b2 -= lr * db2
        eps = 1e-12
        return float(-np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps)))

    # ------------------------------------------------------------------
    # Serialisation (for the model registry)
    # ------------------------------------------------------------------
    def to_dict(self) -> dict[str, object]:
        """Serialise the model to a JSON-compatible dictionary."""
        return {
            "format_version": MODEL_FORMAT_VERSION,
            "n_features": self.n_features,
            "hidden_units": self.hidden_units,
            "seed": self.seed,
            "w1": self.w1.tolist(),
            "b1": self.b1.tolist(),
            "w2": self.w2.tolist(),
            "b2": self.b2.tolist(),
        }

    @classmethod
    def from_dict(cls, payload: dict[str, object]) -> "TrpSelectionNet":
        """Rebuild a model from :meth:`to_dict` output."""
        if payload.get("format_version") != MODEL_FORMAT_VERSION:
            raise ValueError("unsupported model format version")
        net = cls(
            n_features=int(payload["n_features"]),  # type: ignore[arg-type]
            hidden_units=int(payload["hidden_units"]),  # type: ignore[arg-type]
            seed=int(payload["seed"]),  # type: ignore[arg-type]
        )
        net.w1 = np.asarray(payload["w1"], dtype=float)
        net.b1 = np.asarray(payload["b1"], dtype=float)
        net.w2 = np.asarray(payload["w2"], dtype=float)
        net.b2 = np.asarray(payload["b2"], dtype=float)
        return net

    def save(self, path: str | Path) -> Path:
        """Persist the model as JSON and return the file path."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2))
        return path

    @classmethod
    def load(cls, path: str | Path) -> "TrpSelectionNet":
        """Load a model saved with :meth:`save`."""
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"model file not found: {path}")
        return cls.from_dict(json.loads(path.read_text()))
