"""UAV environment orchestrating the multi-agent sensing episode.

The environment places a UAV on a (pseudo-random or circular)
trajectory inside the area of interest, lets every TRP agent sense the
scene, collects the fusion decision, and aggregates detection and
localisation statistics over an episode.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from mtrp_isac.simulation.agents import CentralFusionAgent, TrpAgent
from mtrp_isac.simulation.channel import PropagationChannel
from mtrp_isac.simulation.config import IsacSystemConfig


@dataclass
class SensingResult:
    """Aggregated results of one sensing episode.

    Attributes
    ----------
    n_target_trials / n_clutter_trials:
        Number of Monte-Carlo trials with/without target.
    true_detections / false_alarms:
        Counts of correct target declarations and false alarms.
    position_errors_m:
        Per-trial 3D localisation errors for the true detections.
    estimates / ground_truth:
        Position estimates and true positions of the detected trials.
    """

    n_target_trials: int = 0
    n_clutter_trials: int = 0
    true_detections: int = 0
    false_alarms: int = 0
    position_errors_m: list[float] = field(default_factory=list)
    estimates: list[np.ndarray] = field(default_factory=list)
    ground_truth: list[np.ndarray] = field(default_factory=list)

    @property
    def probability_of_detection(self) -> float:
        """Empirical probability of detection Pd."""
        if self.n_target_trials == 0:
            return 0.0
        return self.true_detections / self.n_target_trials

    @property
    def probability_of_false_alarm(self) -> float:
        """Empirical probability of false alarm Pfa."""
        if self.n_clutter_trials == 0:
            return 0.0
        return self.false_alarms / self.n_clutter_trials

    @property
    def localisation_rmse_m(self) -> float:
        """RMSE of the 3D position estimate in metres."""
        if not self.position_errors_m:
            return float("nan")
        return float(np.sqrt(np.mean(np.square(self.position_errors_m))))

    def summary(self) -> dict[str, float]:
        """Scalar summary of the episode."""
        return {
            "n_target_trials": float(self.n_target_trials),
            "n_clutter_trials": float(self.n_clutter_trials),
            "probability_of_detection": self.probability_of_detection,
            "probability_of_false_alarm": self.probability_of_false_alarm,
            "localisation_rmse_m": self.localisation_rmse_m,
        }


class UavEnvironment:
    """Multi-TRP ISAC sensing environment.

    Parameters
    ----------
    config:
        System configuration.
    """

    def __init__(self, config: IsacSystemConfig) -> None:
        self.config = config
        self._rng = np.random.default_rng(config.seed + 1)
        self._agents: list[TrpAgent] = [
            TrpAgent(
                trp_index=i,
                position_m=config.trp_positions[i],
                channel=PropagationChannel(config, seed=config.seed + 100 + i),
                config=config,
            )
            for i in range(config.n_trp)
        ]
        self._fusion = CentralFusionAgent(config=config)

    @property
    def agents(self) -> list[TrpAgent]:
        """The TRP agents populating the environment."""
        return list(self._agents)

    @property
    def fusion(self) -> CentralFusionAgent:
        """The central fusion agent."""
        return self._fusion

    def random_target_position(self) -> np.ndarray:
        """Draw a uniformly distributed UAV position inside the area."""
        r = self.config.area_radius_m * np.sqrt(self._rng.uniform())
        theta = self._rng.uniform(0.0, 2.0 * np.pi)
        centre = self.config.trp_positions[:, :2].mean(axis=0)
        return np.array(
            [
                centre[0] + r * np.cos(theta),
                centre[1] + r * np.sin(theta),
                self.config.uav_altitude_m,
            ]
        )

    def step(
        self, target_position_m: np.ndarray | None
    ) -> tuple[bool, np.ndarray | None]:
        """Run one sensing cycle across all TRP agents and fuse."""
        reports = [agent.sense(target_position_m) for agent in self._agents]
        return self._fusion.fuse(reports)

    def run_episode(self, n_target_trials: int, n_clutter_trials: int) -> SensingResult:
        """Run a full Monte-Carlo sensing episode.

        Parameters
        ----------
        n_target_trials:
            Number of trials with a UAV present at a random position.
        n_clutter_trials:
            Number of trials without target (clutter/noise only).

        Returns
        -------
        SensingResult
            Aggregated detection and localisation statistics.
        """
        if n_target_trials < 1 or n_clutter_trials < 1:
            raise ValueError("trial counts must be positive")
        result = SensingResult(
            n_target_trials=n_target_trials, n_clutter_trials=n_clutter_trials
        )

        for _ in range(n_target_trials):
            truth = self.random_target_position()
            detected, estimate = self.step(truth)
            if detected and estimate is not None:
                result.true_detections += 1
                result.estimates.append(estimate)
                result.ground_truth.append(truth)
                result.position_errors_m.append(
                    float(np.linalg.norm(estimate - truth))
                )

        for _ in range(n_clutter_trials):
            detected, _ = self.step(None)
            if detected:
                result.false_alarms += 1

        return result
