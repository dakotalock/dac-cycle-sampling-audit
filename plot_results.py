"""Render the published error figure from the benchmark CSV. Optional dependency: matplotlib."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    root = Path(__file__).resolve().parent / "results"
    with (root / "design_metrics.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    data = {(int(r["assays"]), r["design"], r["method"]): float(r["rmse_percent_of_total"]) for r in rows}
    matplotlib.rcParams.update({"svg.hashsalt": "cof999-sampling-v1", "svg.fonttype": "none",
                                "font.family": "DejaVu Sans", "font.size": 10})
    with plt.rc_context({"axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False}):
        fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.2), sharey=True)
        groups = ["simple_random", "blocked_random", "systematic_random_start"]
        labels = ["Random across all cycles", "Random within time blocks", "Regular, random start"]
        for ax, n in zip(axes, (5, 10)):
            for pos, group in zip([2, 1, 0], groups):
                raw = data[n, group, "uptake_only"]
                aided = data[n, group, "rh_assisted"]
                ax.plot([raw, aided], [pos, pos], color="#919da4", linewidth=2.4, zorder=1)
                ax.scatter(raw, pos, color="#54546e", marker="o", s=58, label="Uptake only" if pos == 2 else None)
                ax.scatter(aided, pos, color="#0b705e", marker="D", s=51, label="With humidity" if pos == 2 else None)
            ax.set_xlim(0, 2.8)
            ax.set_ylim(-0.5, 2.6)
            ax.set_xticks([0, 0.5, 1, 1.5, 2, 2.5], ["0", "0.5", "1", "1.5", "2", "2.5"])
            ax.set_yticks([2, 1, 0], labels)
            ax.set_axisbelow(True)
            ax.grid(axis="x", color="#dde1e3", linewidth=0.7)
            ax.tick_params(axis="y", length=0)
            ax.set_title(f"{n} assays / 50 cycles", loc="left", fontweight="bold", fontsize=12)
        axes[1].legend(loc="lower right", bbox_to_anchor=(1.03, 1.25), ncol=2, frameon=False, fontsize=9)
        fig.text(0.20, 0.92, "Error in cumulative CO₂ uptake", fontsize=15, fontweight="bold")
        fig.text(0.20, 0.055, "Design RMSE (% of the measured 50-cycle total). Smaller is better.", fontsize=10)
        fig.subplots_adjust(left=0.20, right=0.985, bottom=0.20, top=0.74, wspace=0.15)
        fig.savefig(root / "sampling-error.svg", facecolor="white", metadata={
            "Date": None, "Title": "Sampling error on fifty held-out outdoor COF-999 cycles",
            "Description": "At ten assays humidity lowers random-block RMSE and raises every-fifth-cycle RMSE. All values in design_metrics.csv."})
        plt.close(fig)


if __name__ == "__main__":
    main()
