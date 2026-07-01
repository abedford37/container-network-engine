"""End to end: generate a network, optimize, compare to first-come, and plot."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict
from container_engine import generate, evaluate, coverage_by_building
from container_engine.demand import required_table
from container_engine.optimize import schedule

ASSETS = pathlib.Path(__file__).resolve().parents[1] / "assets"
BLUE, GOLD, INK, MUTE = "#0055FF", "#E2AD28", "#1A1A1A", "#666666"


def cumulative_by_day(data, required, strategy, horizon):
    res = schedule(data, required, strategy)
    per_day = defaultdict(float)
    for a in res.assignments:
        per_day[a["day"]] += a["coverage"]
    cum, run = [], 0.0
    for d in range(horizon):
        run += per_day.get(d, 0.0)
        cum.append(run)
    return cum


def main():
    d = generate()
    print("Home split:", d["items"]["home"].value_counts().to_dict())
    comp = evaluate(d)
    print("\nGreedy vs FIFO (service level 0.95):\n", comp.to_string())
    print("\nCoverage by building (greedy):\n", coverage_by_building(d).to_string())

    required = required_table(d["demand"], 0.95)
    total = sum(required.values())
    g = cumulative_by_day(d, required, "greedy", d["horizon"])
    f = cumulative_by_day(d, required, "fifo", d["horizon"])

    fig, ax = plt.subplots(1, 2, figsize=(13, 4.4))
    days = range(d["horizon"])
    ax[0].plot(days, np.array(g) / total, color=BLUE, lw=2, marker="o", ms=4, label="optimizer")
    ax[0].plot(days, np.array(f) / total, color=GOLD, lw=2, marker="s", ms=4, label="first-come baseline")
    ax[0].set_title("Cumulative demand coverage")
    ax[0].set_xlabel("day"); ax[0].set_ylabel("share of service-level demand covered")
    ax[0].legend(frameon=False); ax[0].spines[["top", "right"]].set_visible(False)

    cb = coverage_by_building(d)
    ax[1].bar(range(len(cb)), cb["rate"], color=[BLUE, GOLD][:len(cb)])
    ax[1].set_xticks(range(len(cb))); ax[1].set_xticklabels(cb.index)
    ax[1].set_ylim(0, 1); ax[1].set_title("Coverage rate by building (optimizer)")
    ax[1].set_ylabel("covered / required"); ax[1].spines[["top", "right"]].set_visible(False)
    for i, v in enumerate(cb["rate"]):
        ax[1].text(i, v + 0.02, f"{v:.0%}", ha="center", color=INK)
    plt.tight_layout(); plt.savefig(ASSETS / "coverage.png", dpi=130); plt.close()
    print("\nSaved assets/coverage.png")


if __name__ == "__main__":
    main()
