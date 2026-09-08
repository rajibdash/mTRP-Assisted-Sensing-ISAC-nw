"""Multi-TRP sensing receiver: detection and localisation algorithms.

The sensing pipeline per TRP consists of a matched-filter (periodogram)
delay estimator followed by a Neyman-Pearson-style threshold detector.
The fusion centre then localises the UAV by multilateration of the
per-TRP range estimates using Gauss-Newton refinement.
"""

from __future__ import annotations

import numpy as np

from mtrp_isac.simulation.channel import SPEED_OF_LIGHT


def delay_periodogram(observation: np.ndarray) -> np.ndarray:
    """Matched-filter (IFFT) delay periodogram of one burst.

    Parameters
    ----------
    observation:
        Complex frequency-domain observation, shape ``(n_subcarriers,)``.

    Returns
    -------
    numpy.ndarray
        Real periodogram of shape ``(n_subcarriers,)``; index ``k``
        corresponds to a round-trip delay of ``k`` samples.
    """
    observation = np.asarray(observation)
    if observation.ndim != 1:
        raise ValueError("observation must be a 1-D array")
    return np.abs(np.fft.ifft(observation)) ** 2


def detect_presence(
    observation: np.ndarray,
    threshold_sigma: float,
    guard_bins: int = 4,
) -> tuple[bool, float, int]:
    """Peak-to-Average-Power-Ratio (PAPR) target-presence test.

    The detection statistic is the ratio between the strongest
    periodogram peak and the average periodogram power (which the
    matched filter preserves). For a coherent echo, the peak grows with
    ``SNR_pre * N`` above the average floor, so the statistic directly
    exposes the post-processing SNR. A threshold of ``threshold_sigma``
    (linear ratio) corresponds to ``10 * log10(threshold_sigma)`` dB of
    peak-to-average ratio; for the default 512-bin burst the H0 PAPR
    exceeds 14 only in about 0.1% of the noise-only trials.

    Bins within ``guard_bins`` of the zero-delay bin are excluded from
    the search: for a monostatic link they contain the direct-leakage
    region and physically impossible (sub-minimum-range) delays.

    Parameters
    ----------
    observation:
        Complex frequency-domain observation.
    threshold_sigma:
        Peak-to-average threshold (linear ratio); ``14.0`` corresponds
        to ~11.5 dB PAPR and a per-TRP false-alarm rate around 1e-3.
    guard_bins:
        Number of bins around zero delay excluded from the search.

    Returns
    -------
    tuple[bool, float, int]
        ``(detected, metric_sigma, delay_sample)`` where
        ``metric_sigma`` is the peak-to-average power ratio and
        ``delay_sample`` is the estimated round-trip delay in samples.
    """
    if threshold_sigma <= 0:
        raise ValueError("threshold_sigma must be positive")
    periodogram = delay_periodogram(observation)
    search = periodogram[guard_bins:]
    if search.size < 4:
        raise ValueError("observation too short for the requested guard region")
    peak_bin = int(np.argmax(search)) + guard_bins
    floor_mean = float(np.mean(periodogram))
    if floor_mean <= 0:
        return False, 0.0, peak_bin
    metric_sigma = float(periodogram[peak_bin] / floor_mean)
    return metric_sigma > threshold_sigma, metric_sigma, peak_bin


def delay_to_range(delay_samples: float, bandwidth_hz: float) -> float:
    """Convert a round-trip delay in samples to a one-way range in metres."""
    if bandwidth_hz <= 0:
        raise ValueError("bandwidth must be positive")
    return delay_samples / bandwidth_hz * SPEED_OF_LIGHT / 2.0


def refine_delay_parabolic(
    periodogram: np.ndarray, peak_bin: int
) -> float:
    """Sub-sample delay refinement by parabolic peak interpolation.

    Uses the classic 3-point parabolic interpolation of the periodogram
    magnitude around ``peak_bin`` to estimate the delay with sub-bin
    accuracy, which reduces the range quantization error from
    ``c/(2B)/sqrt(12)`` to a fraction of a delay bin.
    """
    n = periodogram.shape[0]
    if peak_bin <= 0 or peak_bin >= n - 1:
        return float(peak_bin)
    y0 = np.sqrt(periodogram[peak_bin - 1])
    y1 = np.sqrt(periodogram[peak_bin])
    y2 = np.sqrt(periodogram[peak_bin + 1])
    denominator = y0 - 2.0 * y1 + y2
    if denominator == 0:
        return float(peak_bin)
    offset = 0.5 * (y0 - y2) / denominator
    return float(peak_bin) + float(np.clip(offset, -0.5, 0.5))


def localise_target(
    ranges_m: np.ndarray,
    trp_positions: np.ndarray,
    known_altitude_m: float | None = None,
) -> np.ndarray:
    """Estimate the target position by multilateration.

    Solves the non-linear least-squares problem

    .. math:: \\min_x \\sum_i (\\lVert x - p_i \\rVert - r_i)^2

    with an algebraic Chan-Ho-style initialisation refined by
    Gauss-Newton iterations.

    When the target altitude is known (a standard assumption for UAV
    sensing, where the flight plan constrains the altitude layer), pass
    ``known_altitude_m`` to solve the 2D horizontal problem constrained
    to that plane. This is essential when all TRPs are (nearly)
    coplanar — e.g. equal-height masts — because the unconstrained 3D
    problem is then ill-conditioned in the vertical direction.

    Parameters
    ----------
    ranges_m:
        Array of shape ``(n_trp,)`` with the measured one-way ranges.
    trp_positions:
        Array of shape ``(n_trp, 3)`` with the TRP coordinates.
    known_altitude_m:
        Optional known target altitude in metres; enables the
        altitude-constrained 2D solution.

    Returns
    -------
    numpy.ndarray
        Estimated ENU target position, shape ``(3,)``.
    """
    ranges_m = np.asarray(ranges_m, dtype=float)
    trp_positions = np.asarray(trp_positions, dtype=float)
    if trp_positions.shape[0] != ranges_m.shape[0]:
        raise ValueError("ranges and positions must have matching TRP count")
    if ranges_m.shape[0] < 3:
        raise ValueError("at least 3 ranges are required")

    if known_altitude_m is not None:
        # Convert slant ranges to horizontal ranges in the altitude
        # plane, then multilaterate in 2D (well-conditioned since the
        # horizontal TRP layout is never degenerate here).
        dz = known_altitude_m - trp_positions[:, 2]
        horizontal_sq = ranges_m**2 - dz**2
        horizontal_sq = np.maximum(horizontal_sq, 0.0)
        horizontal = np.sqrt(horizontal_sq)
        xy = _localise_2d(horizontal, trp_positions[:, :2])
        return np.array([xy[0], xy[1], known_altitude_m])

    # Algebraic initialisation: subtract the first equation to
    # linearise (classic Bancroft/Chan-Ho style step).
    p0 = trp_positions[0]
    a = 2.0 * (trp_positions[1:] - p0)
    b = (
        ranges_m[0] ** 2
        - ranges_m[1:] ** 2
        + np.sum(trp_positions[1:] ** 2, axis=1)
        - np.sum(p0**2)
    )
    x, *_ = np.linalg.lstsq(a, b, rcond=None)

    # Gauss-Newton refinement.
    for _ in range(25):
        diff = x - trp_positions
        dist = np.linalg.norm(diff, axis=1)
        dist = np.maximum(dist, 1e-9)
        residual = dist - ranges_m
        jacobian = diff / dist[:, None]
        step, *_ = np.linalg.lstsq(jacobian, -residual, rcond=None)
        x = x + step
        if np.linalg.norm(step) < 1e-9:
            break
    return x


def _localise_2d(ranges_m: np.ndarray, positions_xy: np.ndarray) -> np.ndarray:
    """Gauss-Newton multilateration in the horizontal plane."""
    p0 = positions_xy[0]
    a = 2.0 * (positions_xy[1:] - p0)
    b = (
        ranges_m[0] ** 2
        - ranges_m[1:] ** 2
        + np.sum(positions_xy[1:] ** 2, axis=1)
        - np.sum(p0**2)
    )
    x, *_ = np.linalg.lstsq(a, b, rcond=None)
    for _ in range(25):
        diff = x - positions_xy
        dist = np.maximum(np.linalg.norm(diff, axis=1), 1e-9)
        residual = dist - ranges_m
        jacobian = diff / dist[:, None]
        step, *_ = np.linalg.lstsq(jacobian, -residual, rcond=None)
        x = x + step
        if np.linalg.norm(step) < 1e-9:
            break
    return x


def crlb_position(
    target_position: np.ndarray,
    trp_positions: np.ndarray,
    range_sigma_m: float,
) -> float:
    """Cramer-Rao lower bound on the 3D position RMSE in metres.

    Parameters
    ----------
    target_position:
        True target position, shape ``(3,)``.
    trp_positions:
        TRP coordinates, shape ``(n_trp, 3)``.
    range_sigma_m:
        Standard deviation of the per-TRP range error in metres.

    Returns
    -------
    float
        Lower bound on ``sqrt(E[||x_hat - x||^2])`` in metres.
    """
    if range_sigma_m <= 0:
        raise ValueError("range_sigma_m must be positive")
    target_position = np.asarray(target_position, dtype=float)
    trp_positions = np.asarray(trp_positions, dtype=float)
    diff = target_position[None, :] - trp_positions
    dist = np.linalg.norm(diff, axis=1, keepdims=True)
    if np.any(dist == 0):
        raise ValueError("target must not coincide with a TRP")
    unit = diff / dist
    fisher = (unit.T @ unit) / range_sigma_m**2
    covariance = np.linalg.inv(fisher)
    return float(np.sqrt(np.trace(covariance)))
