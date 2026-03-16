"""Visualise the typical rating curve within Codeforces contests."""

import sys
from collections import defaultdict

import matplotlib.pyplot as plt
import numpy as np

from cf_api import load_problems


def main() -> None:
    problems = load_problems()

    # Group rated problems by contestId, keyed by index (A, B, C, …)
    contests: dict[int, dict[str, int]] = defaultdict(dict)
    for p in problems:
        if "rating" in p and "contestId" in p:
            contests[p["contestId"]][p["index"]] = p["rating"]

    # Only keep "normal" contests (indices A–H, ignore unusual ones like A1/A2)
    normal_indices = list("ABCDEFGH")
    index_set = set(normal_indices)

    # For each position, collect the ratings across all contests
    ratings_by_pos: dict[str, list[int]] = {idx: [] for idx in normal_indices}
    contest_sizes: list[int] = []

    for cid, probs in contests.items():
        keys = sorted(k for k in probs if k in index_set)
        if len(keys) < 2:
            continue
        contest_sizes.append(len(keys))
        for k in keys:
            ratings_by_pos[k].append(probs[k])

    # Also collect ratings by *position number* (1st problem, 2nd, 3rd…)
    # regardless of letter, to see the curve by ordinal position
    max_pos = 8
    ratings_by_ordinal: dict[int, list[int]] = {i: [] for i in range(1, max_pos + 1)}
    for cid, probs in contests.items():
        keys = sorted(k for k in probs if k in index_set)
        if len(keys) < 2:
            continue
        for i, k in enumerate(keys):
            if i + 1 <= max_pos:
                ratings_by_ordinal[i + 1].append(probs[k])

    # ---------- Plotting ----------
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Codeforces Contest Rating Curves", fontsize=15, fontweight="bold")

    # 1. Box plot by problem letter
    ax = axes[0, 0]
    letters_with_data = [idx for idx in normal_indices if ratings_by_pos[idx]]
    box_data = [ratings_by_pos[idx] for idx in letters_with_data]
    bp = ax.boxplot(box_data, labels=letters_with_data, patch_artist=True, showfliers=False)
    for patch, color in zip(bp["boxes"], plt.cm.viridis(np.linspace(0.2, 0.9, len(bp["boxes"])))):
        patch.set_facecolor(color)
    ax.set_xlabel("Problem Index")
    ax.set_ylabel("Rating")
    ax.set_title("Rating distribution by problem letter")
    ax.grid(axis="y", alpha=0.3)

    # 2. Median + IQR by problem letter
    ax = axes[0, 1]
    medians = [np.median(ratings_by_pos[idx]) for idx in letters_with_data]
    q25 = [np.percentile(ratings_by_pos[idx], 25) for idx in letters_with_data]
    q75 = [np.percentile(ratings_by_pos[idx], 75) for idx in letters_with_data]
    x = np.arange(len(letters_with_data))
    ax.fill_between(x, q25, q75, alpha=0.25, color="steelblue", label="IQR (25th–75th)")
    ax.plot(x, medians, "o-", color="steelblue", linewidth=2, label="Median")
    ax.set_xticks(x)
    ax.set_xticklabels(letters_with_data)
    ax.set_xlabel("Problem Index")
    ax.set_ylabel("Rating")
    ax.set_title("Median rating curve (with IQR)")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    # 3. Violin plot by ordinal position
    ax = axes[1, 0]
    positions_with_data = [i for i in range(1, max_pos + 1) if ratings_by_ordinal[i]]
    violin_data = [ratings_by_ordinal[i] for i in positions_with_data]
    parts = ax.violinplot(violin_data, positions=positions_with_data, showmedians=True, showextrema=False)
    for pc in parts["bodies"]:
        pc.set_facecolor("steelblue")
        pc.set_alpha(0.5)
    ax.set_xlabel("Problem position (1st, 2nd, …)")
    ax.set_ylabel("Rating")
    ax.set_title("Rating distribution by ordinal position")
    ax.set_xticks(positions_with_data)
    ax.grid(axis="y", alpha=0.3)

    # 4. Contest size distribution
    ax = axes[1, 1]
    sizes, counts = np.unique(contest_sizes, return_counts=True)
    ax.bar(sizes, counts, color="steelblue", edgecolor="white")
    ax.set_xlabel("Number of problems (A–H)")
    ax.set_ylabel("Number of contests")
    ax.set_title(f"Contest size distribution ({len(contest_sizes)} contests)")
    ax.set_xticks(sizes)
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig("rating_curves.png", dpi=150)
    print("Saved rating_curves.png", file=sys.stderr)
    plt.show()


if __name__ == "__main__":
    main()
