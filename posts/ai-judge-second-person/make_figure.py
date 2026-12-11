"""Draw fig-lean.png from fig-data.csv.

fig-data.csv holds the rows of the samescore MT-Bench example this figure needs.
If it is missing, the script rebuilds it from the example's published table:
https://github.com/zl1212-ship-it/samescore/tree/main/examples/mtbench
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
DATA = HERE / "fig-data.csv"
SOURCE = (
    "https://raw.githubusercontent.com/zl1212-ship-it/samescore/main/"
    "examples/mtbench/results/equal_score.csv"
)
NAMES = {
    "gpt-4": "GPT-4",
    "gpt-3.5-turbo": "GPT-3.5",
    "claude-v1": "Claude-v1",
    "vicuna-13b-v1.2": "Vicuna-13B",
    "alpaca-13b": "Alpaca-13B",
    "llama-13b": "LLaMA-13B",
}
SCORERS = [
    ("gpt-4 judge", "GPT-4 as judge", "#2a78d6", "o"),
    ("claude-haiku-5-5 judge", "Claude Haiku 5.5 as judge", "#eb6834", "s"),
    ("second person", "A second person in the judge's place", "#1baf7a", "D"),
]


def build_data():
    """Keep the rows the figure needs from the example's table of results."""
    table = pd.read_csv(SOURCE)
    judge = table[table["quantity"] == "equal-score gap, double-rated rows"]
    rows = []
    for name, label in (("gpt-4 (published)", "gpt-4 judge"),
                        ("claude-haiku-5-5", "claude-haiku-5-5 judge")):  # fmt: skip
        part = judge[judge["judge"] == name].assign(scorer=label)
        rows.append(part)
    person = table[
        (table["quantity"] == "second human at equal score")
        & (table["judge"] == "gpt-4 (published)")
    ].assign(scorer="second person")
    rows.append(person)
    columns = ["scorer", "answers_by", "estimate", "ci_low", "ci_high"]
    pd.concat(rows)[columns].to_csv(DATA, index=False)


def main():
    if not DATA.exists():
        build_data()
    data = pd.read_csv(DATA)
    person = data[data["scorer"] == "second person"].set_index("answers_by")["estimate"]
    order = person.sort_values().index.tolist()  # weakest at the bottom

    ink, muted, grid, surface = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    fig, ax = plt.subplots(figsize=(7.6, 5.4), dpi=200)
    fig.patch.set_facecolor(surface)
    ax.set_facecolor(surface)

    offsets = {"gpt-4 judge": 0.24, "claude-haiku-5-5 judge": 0.0, "second person": -0.24}
    for key, label, color, marker in SCORERS:
        part = data[data["scorer"] == key].set_index("answers_by").loc[order]
        y = [i + offsets[key] for i in range(len(order))]
        ax.hlines(y, part["ci_low"], part["ci_high"], color=color, linewidth=2, zorder=2)
        ax.scatter(part["estimate"], y, s=58, color=color, marker=marker, label=label,
                   edgecolors=surface, linewidths=1.5, zorder=3)  # fmt: skip

    ax.axvline(0, color=muted, linewidth=1, zorder=1)
    ax.set_yticks(range(len(order)), [NAMES[m] for m in order], color=ink)
    ax.set_ylim(-0.6, len(order) - 0.4)
    ax.set_xlim(-0.6, 0.6)
    ax.set_xticks([-0.5, -0.25, 0, 0.25, 0.5])
    ax.tick_params(axis="x", colors=muted)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=grid, linewidth=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(grid)
    ax.set_xlabel(
        "Lean toward that model's answers at equal human verdicts\n"
        "(mean verdict on a scale from -1 to +1, minus the same for other matchups)",
        color=muted,
        fontsize=10,
    )
    fig.text(
        0.02, 0.975, "Who favors which model's answers, when a person gave the same verdict",
        ha="left", va="top", fontsize=13, color=ink,
    )  # fmt: skip
    fig.text(
        0.02, 0.925,
        "MT-Bench, 960 items with votes from two or more people. Dots are estimates,\n"
        "lines are 95% intervals from resampling the 80 questions.",
        ha="left", va="top", fontsize=10, color=muted,
    )  # fmt: skip
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(
        handles, labels, loc="upper left", bbox_to_anchor=(0.012, 0.845), ncol=3,
        frameon=False, fontsize=9.5, handletextpad=0.3, columnspacing=1.1, labelcolor=ink,
    )  # fmt: skip
    fig.subplots_adjust(left=0.16, right=0.97, top=0.77, bottom=0.15)
    fig.savefig(HERE / "fig-lean.png", facecolor=surface)
    print("wrote fig-lean.png")


if __name__ == "__main__":
    main()
