"""Rectangular pulse signal generator for BPM detection experiments."""

from collections.abc import Callable
import math
import numpy as np


def _validate_generator_parameters(
    bpm: float,
    pulse_width_ms: float,
    first_beat_seconds: float,
) -> tuple[float, float, float]:
    """Validates signal generator configuration parameters."""
    if isinstance(bpm, bool) or not isinstance(bpm, (int, float, np.number)):
        raise TypeError("bpm must be a real number.")
    if isinstance(pulse_width_ms, bool) or not isinstance(
        pulse_width_ms, (int, float, np.number)
    ):
        raise TypeError("pulse_width_ms must be a real number.")
    if isinstance(first_beat_seconds, bool) or not isinstance(
        first_beat_seconds, (int, float, np.number)
    ):
        raise TypeError("first_beat_seconds must be a real number.")

    bpm_val = float(bpm)
    width_ms_val = float(pulse_width_ms)
    first_beat_val = float(first_beat_seconds)

    if not (math.isfinite(bpm_val) and bpm_val > 0.0):
        raise ValueError("bpm must be positive and finite.")
    if not (math.isfinite(width_ms_val) and width_ms_val > 0.0):
        raise ValueError("pulse_width_ms must be positive and finite.")
    if not math.isfinite(first_beat_val):
        raise ValueError("first_beat_seconds must be finite.")

    beat_period_seconds = 60.0 / bpm_val
    pulse_width_seconds = width_ms_val / 1000.0
    if pulse_width_seconds >= beat_period_seconds:
        raise ValueError(
            "pulse_width_ms must be strictly shorter than one beat period (60 / bpm)."
        )

    return bpm_val, pulse_width_seconds, first_beat_val


def create_rectangular_pulse_generator(
    bpm: float,
    pulse_width_ms: float,
    first_beat_seconds: float = 0.0,
) -> Callable[[np.ndarray], np.ndarray]:
    """Creates a callable rectangular pulse generator for a given tempo.

    Args:
        bpm: Tempo in beats per minute; must be positive and finite.
        pulse_width_ms: Pulse duration in milliseconds; must be positive, finite,
          and shorter than one beat period (60 / bpm in seconds).
        first_beat_seconds: Timestamp in seconds of the first beat onset.

    Returns:
        A function `signal(times)` accepting a 1D NumPy array of timestamps in
        seconds and returning a 1D float NumPy array of amplitudes (1.0 inside
        each half-open pulse interval [t_start, t_start + pulse_width), 0.0
        elsewhere).
    """
    bpm_val, pulse_width_seconds, first_beat_val = _validate_generator_parameters(
        bpm=bpm,
        pulse_width_ms=pulse_width_ms,
        first_beat_seconds=first_beat_seconds,
    )
    beat_period_seconds = 60.0 / bpm_val

    def signal(times: np.ndarray) -> np.ndarray:
        """Evaluates rectangular beat pulses directly at supplied timestamps."""
        times_arr = np.asarray(times, dtype=float)
        if times_arr.ndim != 1:
            raise ValueError("times must be a one-dimensional array.")
        if times_arr.size == 0:
            return np.array([], dtype=float)
        if not np.all(np.isfinite(times_arr)):
            raise ValueError("times must contain only finite values.")

        amplitudes = np.zeros(times_arr.shape, dtype=float)

        # Search only beat indices k whose pulse interval could overlap [min_t, max_t].
        min_t = float(np.min(times_arr))
        max_t = float(np.max(times_arr))
        if max_t < first_beat_val:
            return amplitudes

        first_k = math.floor(
            (min_t - pulse_width_seconds - first_beat_val) / beat_period_seconds
        )
        last_k = math.ceil((max_t - first_beat_val) / beat_period_seconds)

        for k in range(first_k, last_k + 1):
            start_t = first_beat_val + k * beat_period_seconds
            end_t = start_t + pulse_width_seconds
            in_pulse = (times_arr >= start_t) & (times_arr < end_t)
            amplitudes[in_pulse] = 1.0

        return amplitudes

    return signal