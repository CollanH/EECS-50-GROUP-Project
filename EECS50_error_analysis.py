"""Analyze EECS 50 rectangular-pulse sampling experiment CSV.

Run from any directory:
    python EECS50_error_analysis.py path/to/experiment.csv
Output files are written next to this script.
"""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('csv_path', type=Path, help='Path to results/experiment.csv')
    args = parser.parse_args()
    df = pd.read_csv(args.csv_path)
    df['absolute_error_bpm'] = (df['estimated_bpm'] - df['true_bpm']).abs()
    grouped = df.groupby('sampling_frequency_hz', as_index=False).agg(
        experiments=('true_bpm', 'size'),
        detected=('estimated_bpm', 'count'),
        mean_absolute_error_bpm=('absolute_error_bpm', 'mean'),
    )
    grouped['detection_rate_percent'] = 100 * grouped['detected'] / grouped['experiments']
    outdir = Path(__file__).resolve().parent
    grouped.to_csv(outdir / 'EECS50_error_analysis_summary.csv', index=False)
    for column, ylabel, title, name in [
        ('mean_absolute_error_bpm', 'Mean Absolute BPM Error',
         'BPM Error vs Sampling Rate (Successful Detections Only)', 'EECS50_bpm_error.png'),
        ('detection_rate_percent', 'Detection Rate (%)',
         'BPM Detection Rate vs Sampling Rate', 'EECS50_detection_rate.png'),
    ]:
        fig, ax = plt.subplots(figsize=(8, 4.6))
        ax.plot(grouped['sampling_frequency_hz'], grouped[column], marker='o')
        ax.set_xlabel('Sampling Rate (Hz)')
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.set_xticks(grouped['sampling_frequency_hz'])
        if column == 'detection_rate_percent':
            ax.set_ylim(0, 105)
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(outdir / name, dpi=180)
        plt.close(fig)
    print(grouped.round(3).to_string(index=False))


if __name__ == '__main__':
    main()
