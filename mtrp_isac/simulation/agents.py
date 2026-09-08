"""Agent layer of the multi-TRP ISAC simulation.

Each TRP is modelled as an autonomous agent that senses the environment
locally and reports an observation to a central fusion agent, which
combines the per-TRP measurements into a network-level decision
(detection + 3D position estimate).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from mtrp_isac.simulation.channel import PropagationChannel
from mtrp_isac.simulation.config import IsacSystemConfig
from mtrp_isac.simulation.sensing import (
    delay_periodogram,
    delay_to_range,
    detect_presence,
    localise_target,
    refine_delay_parabolic,
)


@dataclass
class AgentObservation:
    """Sensing report produced by one TRP agent for one burst.

    Attributes
    ----------
    trp_index:
        Index of the reporting TRP.
    detected:
        Local hard detection decision.
    metric_sigma:
        Detection metric in units of noise standard deviations.
    range_m:
        Estimated one-way range to the target in metres (valid only
        when ``detected`` is True).
    snr_db:
        Post-processing SNR used by the fusion centre to weight the
        measurement.
    """

    trp_index: int
    detected: bool
    metric_sigma: float
    range_m: float
    snr_db: float


@dataclass
class TrpAgent:
    """Autonomous sensing agent co-located with one TRP.

    The agent owns a private propagation channel instance, runs the
    local detection/estimation chain, and exposes its sensing report to
    the fusion centre.
    """

    trp_index: int
    position_m: np.ndarray
    channel: PropagationChannel
    config: IsacSystemConfig

    def sense(self, target_position_m: np.ndarray | None) -> AgentObservation:
        """Perform one sensing burst.

        Parameters
        ----------
        target_position_m:
            ENU position of the UAV, or ``None`` when no target is
            present (H0 hypothesis).

        Returns
        -------
        AgentObservation
            The local sensing report.
        """
        if target_position_m is None:
            distance = 0.0
            present = False
            snr_db = float("-inf")
        else:
            distance = float(np.linalg.norm(target_position_m - self.position_m))
            present = True
            from mtrp_isac.simulation.channel import sensing_snr_db

            snr_db = sensing_snr_db(distance, self.config)

        observation = self.channel.sense(distance, target_present=present)
        detected, metric_sigma, delay_bin = detect_presence(
            observation, self.config.detection_threshold_sigma
        )
        refined_delay = refine_delay_parabolic(delay_periodogram(observation), delay_bin)
        range_m = delay_to_range(refined_delay, self.config.bandwidth_hz)
        return AgentObservation(
            trp_index=self.trp_index,
            detected=detected,
            metric_sigma=metric_sigma,
            range_m=range_m,
            snr_db=snr_db,
        )


@dataclass
class CentralFusionAgent:
    """Fusion agent combining per-TRP reports into network decisions.

    Detection rule: the target is declared present when at least
    ``min_confirmations`` TRPs report a local detection. Localisation
    requires at least 3 confirming TRPs (3D multilateration) and uses
    the ranges of the confirming TRPs, prioritised by SNR.
    """

    config: IsacSystemConfig
    min_confirmations: int = 2
    last_position_m: np.ndarray | None = field(default=None, init=False)

    def fuse(
        self, reports: list[AgentObservation]
    ) -> tuple[bool, np.ndarray | None]:
        """Fuse per-TRP observations.

        Parameters
        ----------
        reports:
            One :class:`AgentObservation` per TRP.

        Returns
        -------
        tuple[bool, numpy.ndarray | None]
            ``(target_detected, position_estimate)``; the position is
            ``None`` when fewer than 3 TRPs confirmed (no 3D fix).
        """
        if not reports:
            raise ValueError("at least one report is required")
        confirming = [r for r in reports if r.detected]
        if len(confirming) < self.min_confirmations:
            self.last_position_m = None
            return False, None
        if len(confirming) < 3:
            # Detection confirmed but insufficient geometry for 3D fix.
            self.last_position_m = None
            return True, None

        # Use the strongest confirming TRPs (by SNR) for localisation,
        # constrained to the UAV altitude layer.
        confirming.sort(key=lambda r: r.snr_db, reverse=True)
        used = confirming[:4]
        ranges = np.array([r.range_m for r in used])
        positions = self.config.trp_positions[[r.trp_index for r in used]]
        estimate = localise_target(
            ranges, positions, known_altitude_m=self.config.uav_altitude_m
        )
        self.last_position_m = estimate
        return True, estimate
