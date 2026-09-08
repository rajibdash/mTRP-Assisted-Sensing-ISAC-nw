"""Radio propagation channel model for ISAC sensing links.

The model follows the structure of 3GPP TR 38.901 (free-space
reference, L1 LOS path plus diffuse clutter) specialised to the
monostatic sensing links used by each TRP to illuminate the UAV and
collect the back-scattered echo.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

SPEED_OF_LIGHT = 299_792_458.0
BOLTZMANN = 1.380649e-23


def path_loss_db(distance_m: np.ndarray | float, frequency_hz: float) -> np.ndarray:
    """Free-space path loss (FSPL, 3GPP TR 38.901 Table 7.4.1-1, LOS).

    Parameters
    ----------
    distance_m:
        One-way distance between transmitter and receiver in metres.
    frequency_hz:
        Carrier frequency in Hz.

    Returns
    -------
    numpy.ndarray
        Path loss in dB, broadcast against ``distance_m``.
    """
    distance_m = np.asarray(distance_m, dtype=float)
    if np.any(distance_m <= 0):
        raise ValueError("distance must be positive")
    return 20.0 * np.log10(4.0 * np.pi * distance_m * frequency_hz / SPEED_OF_LIGHT)


def monostatic_delay_samples(
    distance_m: float, bandwidth_hz: float
) -> float:
    """Round-trip delay of a monostatic echo in units of samples.

    A "sample" corresponds to one subcarrier spacing in the frequency
    domain, i.e. the fast-time sampling rate equals the occupied
    bandwidth.
    """
    if distance_m < 0:
        raise ValueError("distance must be non-negative")
    if bandwidth_hz <= 0:
        raise ValueError("bandwidth must be positive")
    return 2.0 * distance_m / SPEED_OF_LIGHT * bandwidth_hz


def sensing_snr_db(
    distance_m: float,
    config: "IsacSystemConfig",
) -> float:
    """Post-processing SNR of the monostatic sensing echo in dB.

    Uses the radar range equation for a monostatic link with a flat RCS
    target, including the coherent integration gain and the array gain
    of the sensing panels (see
    :attr:`IsacSystemConfig.processing_gain_db`)::

        SNR = P_tx + G_proc - 2 * FSPL(d) + 10*log10(rcs) - (N0 * B * NF)
    """
    from mtrp_isac.simulation.config import IsacSystemConfig  # noqa: F811

    if not isinstance(config, IsacSystemConfig):
        raise TypeError("config must be an IsacSystemConfig")
    pl = float(path_loss_db(distance_m, config.carrier_frequency_hz))
    return (
        config.transmit_power_dbm
        + config.processing_gain_db
        - 2.0 * pl
        + config.uav_rcs_dbsm
        - config.noise_power_dbm
    )


@dataclass
class NoiseRealisation:
    """Complex baseband noise for one sensing burst.

    Attributes
    ----------
    samples:
        Complex Gaussian array of shape ``(n_subcarriers,)`` with unit
        average power.
    """

    samples: np.ndarray

    @classmethod
    def draw(
        cls, rng: np.random.Generator, n_subcarriers: int
    ) -> "NoiseRealisation":
        """Draw a unit-power complex white Gaussian noise realisation."""
        samples = (
            rng.standard_normal(n_subcarriers)
            + 1j * rng.standard_normal(n_subcarriers)
        ) / np.sqrt(2.0)
        return cls(samples=samples)


class PropagationChannel:
    """Monostatic sensing channel between one TRP and the UAV.

    The channel synthesises the frequency-domain sensing observation:
    a single dominant echo at the round-trip delay with amplitude set by
    the radar range equation, plus complex white Gaussian noise.
    """

    def __init__(self, config: "IsacSystemConfig", seed: int | None = None) -> None:
        from mtrp_isac.simulation.config import IsacSystemConfig

        if not isinstance(config, IsacSystemConfig):
            raise TypeError("config must be an IsacSystemConfig")
        self._config = config
        self._rng = np.random.default_rng(
            config.seed if seed is None else seed
        )

    @property
    def config(self) -> "IsacSystemConfig":
        return self._config

    def echo_amplitude(self, distance_m: float) -> float:
        """Complex-baseband amplitude of the target echo (linear scale).

        ``sensing_snr_db`` is the *post-processing* (post-integration)
        SNR; the per-sample echo amplitude therefore scales as
        ``sqrt(SNR_post / n_subcarriers)`` with unit-power noise, so that
        the matched-filter peak-to-average ratio equals ``SNR_post``.
        The burst dimension ``n_ofdm_symbols`` is already included in
        the post-processing budget.
        """
        snr_db = sensing_snr_db(distance_m, self._config)
        return float(
            10.0 ** (snr_db / 20.0) / np.sqrt(self._config.n_subcarriers)
        )

    def sense(
        self, distance_m: float, target_present: bool = True
    ) -> np.ndarray:
        """Generate the frequency-domain observation of one burst.

        Parameters
        ----------
        distance_m:
            One-way distance between the TRP and the UAV in metres.
        target_present:
            If ``False``, only noise is returned (null hypothesis H0).

        Returns
        -------
        numpy.ndarray
            Complex array of shape ``(n_subcarriers,)``.
        """
        noise = NoiseRealisation.draw(self._rng, self._config.n_subcarriers)
        observation = noise.samples.copy()
        if target_present:
            delay = monostatic_delay_samples(distance_m, self._config.bandwidth_hz)
            k = np.arange(self._config.n_subcarriers)
            n_sym = self._config.n_ofdm_symbols
            # Average n_sym independent burst observations: the coherent
            # echo accumulates linearly while the noise average drops as
            # 1/sqrt(n_sym), realising the burst integration gain.
            tone = np.exp(-2j * np.pi * k * delay / self._config.n_subcarriers)
            observation += (
                self.echo_amplitude(distance_m) * np.sqrt(n_sym) * tone
            )
        return observation
