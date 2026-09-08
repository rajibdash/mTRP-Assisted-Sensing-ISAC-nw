"""System configuration for the multi-TRP ISAC simulation.

All physical and algorithmic parameters of the simulation are gathered
in the immutable :class:`IsacSystemConfig` dataclass so that experiments
are fully described by a single, serialisable object.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class IsacSystemConfig:
    """Configuration of the multi-TRP ISAC sensing network.

    The default values follow a 3GPP 5G-Advanced FR1 (sub-6 GHz) ISAC
    study configuration: an NR carrier at 3.5 GHz with 30 kHz subcarrier
    spacing, a sensing burst occupying 512 subcarriers, and three TRPs
    forming a triangular cell around the area of interest.

    Attributes
    ----------
    carrier_frequency_hz:
        Carrier frequency in Hz (default 3.5 GHz, n78 band).
    subcarrier_spacing_hz:
        OFDM subcarrier spacing in Hz (default 30 kHz, NR numerology 1).
    n_subcarriers:
        Number of subcarriers occupied by the sensing waveform.
    n_ofdm_symbols:
        Number of OFDM symbols in one coherent sensing burst.
    transmit_power_dbm:
        Per-TRP transmit power in dBm.
    noise_figure_db:
        Receiver noise figure in dB.
    uav_rcs_dbsm:
        UAV radar cross-section in dBsm (decibels relative to 1 m^2).
        0 dBsm is representative of a small quad-copter.
    trp_positions:
        Array of shape ``(n_trp, 3)`` with the ENU coordinates (m) of
        each Transmission/Reception Point.
    uav_altitude_m:
        Altitude (m) of the UAV trajectory plane.
    area_radius_m:
        Radius (m) of the circular area in which UAV positions are
        evaluated.
    detection_threshold_sigma:
        Peak-to-average-power-ratio (PAPR) threshold of the detector,
        in linear units. The default ``14.0`` (~11.5 dB) keeps the
        per-TRP false-alarm rate around 1e-3 for the default burst
        length (see ``sensing.detect_presence``).
    seed:
        Seed of the pseudo-random generator for reproducibility.
    """

    carrier_frequency_hz: float = 3.5e9
    subcarrier_spacing_hz: float = 30e3
    n_subcarriers: int = 1024
    n_ofdm_symbols: int = 14
    transmit_power_dbm: float = 43.0
    noise_figure_db: float = 7.0
    uav_rcs_dbsm: float = 0.0
    trp_positions: np.ndarray = field(
        default_factory=lambda: np.array(
            [
                [0.0, 0.0, 25.0],
                [300.0, 0.0, 25.0],
                [150.0, 260.0, 25.0],
            ]
        )
    )
    uav_altitude_m: float = 50.0
    area_radius_m: float = 120.0
    detection_threshold_sigma: float = 14.0
    seed: int = 42

    def __post_init__(self) -> None:
        positions = np.asarray(self.trp_positions, dtype=float)
        if positions.ndim != 2 or positions.shape[1] != 3:
            raise ValueError("trp_positions must have shape (n_trp, 3)")
        if positions.shape[0] < 3:
            raise ValueError("at least 3 TRPs are required for 3D localisation")
        if self.n_subcarriers < 8:
            raise ValueError("n_subcarriers must be >= 8")
        if self.detection_threshold_sigma <= 0:
            raise ValueError("detection_threshold_sigma must be positive")
        object.__setattr__(self, "trp_positions", positions)

    # ------------------------------------------------------------------
    # Derived quantities
    # ------------------------------------------------------------------
    @property
    def n_trp(self) -> int:
        """Number of TRPs in the network."""
        return int(self.trp_positions.shape[0])

    @property
    def wavelength_m(self) -> float:
        """Carrier wavelength in metres."""
        return 299_792_458.0 / self.carrier_frequency_hz

    @property
    def bandwidth_hz(self) -> float:
        """Occupied sensing bandwidth in Hz."""
        return self.n_subcarriers * self.subcarrier_spacing_hz

    @property
    def delay_resolution_m(self) -> float:
        """Bistatic delay resolution converted to metres (c / B)."""
        return 299_792_458.0 / self.bandwidth_hz

    @property
    def noise_power_dbm(self) -> float:
        """Receiver thermal noise power in dBm over the sensing band."""
        # -174 dBm/Hz thermal noise density + 10*log10(B) + NF.
        return -174.0 + 10.0 * np.log10(self.bandwidth_hz) + self.noise_figure_db

    @property
    def sensing_gain_db(self) -> float:
        """Antenna/array gain applied to the sensing link in dB.

        Macro-TRP antenna panels provide a sizeable array gain on the
        sensing link; 33 dB is representative of a 128-element panel
        with beamforming toward the UAV.
        """
        return 33.0

    @property
    def processing_gain_db(self) -> float:
        """Coherent integration gain of the sensing burst in dB.

        The radar range equation includes two one-way wavelength terms
        (in ``sensing_snr_db``); the physical aperture budget of the
        transmit/receive panels is captured by ``sensing_gain_db`` and
        is folded into the processing budget here so that
        ``sensing_snr_db = P_tx + G_proc - 2*FSPL + 10log10(rcs) - N``.
        """
        return (
            10.0 * np.log10(self.n_subcarriers * self.n_ofdm_symbols)
            + self.sensing_gain_db
            - 20.0 * np.log10(4.0 * np.pi)
        )


def build_default_config(**overrides: object) -> IsacSystemConfig:
    """Build an :class:`IsacSystemConfig` with optional field overrides.

    Parameters
    ----------
    overrides:
        Field names and replacement values, e.g.
        ``build_default_config(seed=7, uav_altitude_m=80.0)``.

    Returns
    -------
    IsacSystemConfig
        The validated configuration instance.
    """
    return IsacSystemConfig(**overrides)  # type: ignore[arg-type]
