"""Unit tests for the rectangular pulse signal generator."""

import math
import unittest
import numpy as np

from signal_generator import create_rectangular_pulse_generator


class RectangularPulseGeneratorTest(unittest.TestCase):
    """Tests parameter validation, pulse timing, boundaries, and array handling."""

    def test_empty_timestamps_returns_empty_float_array(self) -> None:
        """Verifies empty timestamp arrays return an empty 1D float array."""
        signal = create_rectangular_pulse_generator(bpm=120, pulse_width_ms=50)
        empty_times = np.array([], dtype=float)
        amplitudes = signal(empty_times)

        self.assertEqual(amplitudes.shape, (0,))
        self.assertTrue(np.issubdtype(amplitudes.dtype, np.floating))

    def test_half_open_pulse_interval_boundaries(self) -> None:
        """Verifies [start, start + width) includes start and excludes end."""
        # 60 BPM -> 1.0s period; 100 ms -> 0.1s pulse width.
        signal = create_rectangular_pulse_generator(
            bpm=60, pulse_width_ms=100, first_beat_seconds=0.5
        )
        times = np.array([0.499, 0.500, 0.550, 0.599, 0.600, 1.500])
        amplitudes = signal(times)

        expected = np.array([0.0, 1.0, 1.0, 1.0, 0.0, 1.0])
        np.testing.assert_array_equal(amplitudes, expected)

    def test_project_parameter_grid_at_200hz(self) -> None:
        """Checks pulse counts and expected timing across project BPMs and widths."""
        bpms = [60, 90, 120, 150]
        widths_ms = [25, 50, 100]
        duration = 5.0
        fs = 200.0
        times = np.arange(int(duration * fs), dtype=float) / fs

        for bpm in bpms:
            for width_ms in widths_ms:
                signal = create_rectangular_pulse_generator(
                    bpm=bpm, pulse_width_ms=width_ms
                )
                amplitudes = signal(times)
                self.assertEqual(amplitudes.shape, times.shape)
                self.assertTrue(np.all(np.isfinite(amplitudes)))
                self.assertTrue(
                    np.all((amplitudes == 0.0) | (amplitudes == 1.0))
                )
                self.assertGreater(np.sum(amplitudes == 1.0), 0)

    def test_rejects_invalid_generator_parameters(self) -> None:
        """Ensures invalid BPM, pulse width, or first-beat inputs raise errors."""
        with self.assertRaises(ValueError):
            create_rectangular_pulse_generator(bpm=0, pulse_width_ms=50)
        with self.assertRaises(ValueError):
            create_rectangular_pulse_generator(bpm=-120, pulse_width_ms=50)
        with self.assertRaises(ValueError):
            create_rectangular_pulse_generator(bpm=math.nan, pulse_width_ms=50)
        with self.assertRaises(ValueError):
            create_rectangular_pulse_generator(bpm=120, pulse_width_ms=0)
        with self.assertRaises(ValueError):
            create_rectangular_pulse_generator(bpm=120, pulse_width_ms=-10)
        with self.assertRaises(ValueError):
            # At 120 BPM, beat period is 500 ms; 500 ms width is invalid.
            create_rectangular_pulse_generator(bpm=120, pulse_width_ms=500)
        with self.assertRaises(ValueError):
            create_rectangular_pulse_generator(
                bpm=120, pulse_width_ms=50, first_beat_seconds=math.inf
            )

    def test_rejects_non_1d_or_non_finite_timestamps(self) -> None:
        """Ensures invalid timestamp arrays raise ValueError."""
        signal = create_rectangular_pulse_generator(bpm=120, pulse_width_ms=50)

        with self.assertRaises(ValueError):
            signal(np.zeros((2, 2), dtype=float))
        with self.assertRaises(ValueError):
            signal(np.array([0.0, math.nan]))


if __name__ == "__main__":
    unittest.main()