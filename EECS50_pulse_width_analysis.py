"""Figure 6: detection rate by sampling frequency and pulse width.

Usage: python EECS50_pulse_width_analysis.py results/experiment.csv
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('csv_path', type=Path)
    args = parser.parse_args()
    counts = defaultdict(lambda: [0, 0])
    with args.csv_path.open(newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            width = int(row['pulse_width_ms'])
            rate = int(row['sampling_frequency_hz'])
            counts[(width, rate)][0] += 1
            if row['estimated_bpm'].strip():
                counts[(width, rate)][1] += 1

    fig, ax = plt.subplots(figsize=(9, 5.2))
    for width in sorted({k[0] for k in counts}):
        rates = sorted(rate for w, rate in counts if w == width)
        pct = [100 * counts[(width, rate)][1] / counts[(width, rate)][0] for rate in rates]
        ax.plot(rates, pct, marker='o', linewidth=2, label=f'{width} ms')
    ax.set(title='Effect of Pulse Width on BPM Detection Rate', xlabel='Sampling Rate (Hz)',
           ylabel='Detection Rate (%)', ylim=(0, 105))
    ax.set_xticks(sorted({k[1] for k in counts}))
    ax.legend(title='Beat Pulse Width')
    ax.grid(alpha=.3)
    fig.tight_layout()
    output = Path(__file__).with_name('EECS50_Figure6_pulse_width_detection.png')
    fig.savefig(output, dpi=200)
    print(f'Saved {output}')
    for (width, rate), (total, detected) in sorted(counts.items()):
        print(f'{width:3} ms | {rate:3} Hz | {detected:2}/{total:2} | {100*detected/total:.1f}%')


if __name__ == '__main__':
    main()
