"""Analyze sampling-offset sensitivity in EECS 50 experiment results.

Usage:
    python EECS50_sampling_offset_analysis.py results/experiment.csv

Requires: pandas, matplotlib.
"""

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd


def main(csv_path: Path) -> None:
    data = pd.read_csv(csv_path)
    needed = {"offset_fraction", "sampling_frequency_hz", "estimated_bpm"}
    missing = needed.difference(data.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    data["detected"] = data["estimated_bpm"].notna()
    grouped = (
        data.groupby(["sampling_frequency_hz", "offset_fraction"], as_index=False)
        .agg(trials=("detected", "size"), detected=("detected", "sum"))
    )
    grouped["detection_rate_percent"] = (
        100 * grouped["detected"] / grouped["trials"]
    )
    grouped.to_csv("EECS50_sampling_offset_summary.csv", index=False)

    fig, ax = plt.subplots(figsize=(9, 5.25))
    for sampling_hz in (5, 10, 20):
        subset = grouped[grouped["sampling_frequency_hz"] == sampling_hz]
        ax.plot(
            subset["offset_fraction"] * 100,
            subset["detection_rate_percent"],
            marker="o", markersize=3.5, linewidth=1.8,
            label=f"{sampling_hz} Hz",
        )
    ax.axhline(100, linestyle="--", alpha=0.65,
               label="50, 100, 200 Hz (all 100%)")
    ax.set(
        title="Effect of Sampling Offset on BPM Detection Rate",
        xlabel="Offset Within One Sampling Interval (%)",
        ylabel="Detection Rate (%)",
        xlim=(-1, 100), ylim=(0, 105),
    )
    ax.set_xticks(range(0, 101, 10))
    ax.grid(True, alpha=0.25)
    ax.legend(loc="lower left", frameon=True)
    fig.tight_layout()
    output = Path("EECS50_Figure7_sampling_offset_detection.png")
    fig.savefig(output, dpi=200)
    print(f"Saved {output} and EECS50_sampling_offset_summary.csv")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python EECS50_sampling_offset_analysis.py path/to/experiment.csv")
    main(Path(sys.argv[1]))
