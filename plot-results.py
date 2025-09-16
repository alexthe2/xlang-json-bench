#!/usr/bin/env python3
"""Parse bench logs and create a CSV + bar chart.

Usage:
  python3 plot-results.py results
  python3 plot-results.py results/python.txt results/cpp.txt results/rust.txt

Outputs (in the same directory as the first input if a directory, else current dir):
  benchmark_results.csv
  benchmark_plot.png
"""
import argparse
import os
import re
from pathlib import Path
import csv
from typing import List, Tuple

import matplotlib.pyplot as plt

LINE_RE = re.compile(r'^(py|cpp|rs)\s+(.+?)\s+([0-9.,]+)\s+items/s\s*$', re.IGNORECASE)

def parse_logs(paths: List[Path]) -> List[Tuple[str, str, float]]:
    rows = []
    for p in paths:
        if not p.exists():
            continue
        with p.open('r', encoding='utf-8', errors='replace') as f:
            for line in f:
                m = LINE_RE.match(line.strip())
                if m:
                    lang, name, rate = m.groups()
                    rate = float(rate.replace(',', ''))
                    rows.append((lang.lower(), name.strip(), rate))
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inputs', nargs='+', help='results directory and/or log files')
    ap.add_argument('--outdir', default=None, help='output directory (default: results dir or cwd)')
    args = ap.parse_args()

    paths: List[Path] = []
    for s in args.inputs:
        p = Path(s)
        if p.is_dir():
            # collect *.txt within
            paths.extend(sorted(p.glob('*.txt')))
        else:
            paths.append(p)

    rows = parse_logs(paths)
    if not rows:
        print('No benchmark lines found. Did you run runall.sh?')
        return

    # Determine output dir
    if args.outdir:
        outdir = Path(args.outdir)
    else:
        # If first arg is a directory, use it; otherwise use cwd
        outdir = Path(args.inputs[0]) if Path(args.inputs[0]).is_dir() else Path('.')
    outdir.mkdir(parents=True, exist_ok=True)

    # Write CSV
    csv_path = outdir / 'benchmark_results.csv'
    with csv_path.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['language', 'library', 'items_per_sec'])
        for lang, name, rate in rows:
            w.writerow([lang, name, f'{rate:.3f}'])
    print(f'Wrote {csv_path}')

        # Prepare plot
    labels = [f'{lang.upper()} • {lib}' for lang, lib, _ in rows]
    values = [rate for _, _, rate in rows]
    langs = [lang for lang, _, _ in rows]

    # Use a color-blind friendly palette
    cb_palette = {
        "py": "#E69F00",  # orange
        "cpp": "#56B4E9", # blue
        "rs": "#009E73",  # green
    }
    colors = [cb_palette.get(lang, "#999999") for lang in langs]

    # Single plot
    plt.figure(figsize=(max(8, len(labels) * 0.6), 5))
    bars = plt.bar(labels, values, color=colors)

    # Add text labels above each bar
    for bar, value in zip(bars, values):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{((value // 1000)):.0f}k",
            ha="center", va="bottom", fontsize=9
        )

    plt.xticks(rotation=30, ha="right")
    plt.ylabel("Items per second")
    plt.title("Cross-language JSON deserialization throughput")

    # Add legend for language groups
    from matplotlib.patches import Patch
    legend_handles = [Patch(color=color, label=lang.upper()) for lang, color in cb_palette.items()]
    plt.legend(handles=legend_handles, title="Language")

    plt.tight_layout()

    png_path = outdir / "benchmark_plot.png"
    plt.savefig(png_path, dpi=150)
    print(f"Wrote {png_path}")


if __name__ == '__main__':
    main()
