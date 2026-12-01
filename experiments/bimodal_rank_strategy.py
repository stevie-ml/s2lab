"""
Bimodal Rank Strategy Across Eras

Tests whether Beat poetry's unusual bimodal pattern (high rank-1 + high radical,
low near-miss) is unique to oral/performative traditions or a broader phenomenon.

Builds on: findings/near_miss_pairs.md (2026-11-28)
Metric: rank zone distribution + Sarle's bimodality coefficient (b = (skew^2 + 1) / kurtosis)
"""

import json
import math
import statistics
from collections import defaultdict


def load_data():
    with open("results/corpus_results.json") as f:
        return json.load(f)


def rank_zone(rank):
    if rank == 1:
        return "rank1"
    elif rank <= 5:
        return "near_miss"
    elif rank <= 10:
        return "in_menu"
    elif rank <= 50:
        return "fringe"
    else:
        return "radical"


def sarle_bimodality(values):
    """
    Sarle's b = (skew^2 + 1) / kurtosis.
    b > 0.555 suggests bimodality (threshold = 5/9).
    For discrete rank distributions we work with the zone-binned proportions.
    """
    n = len(values)
    if n < 4:
        return None
    mu = statistics.mean(values)
    try:
        sigma = statistics.stdev(values)
    except statistics.StatisticsError:
        return None
    if sigma == 0:
        return None

    skew = (sum((v - mu) ** 3 for v in values) / n) / (sigma ** 3)
    kurt = (sum((v - mu) ** 4 for v in values) / n) / (sigma ** 4)

    if kurt <= 0:
        return None
    return (skew ** 2 + 1) / kurt


def analyze_era(tokens):
    """Return rank zone proportions and bimodality metrics for a list of token dicts."""
    zones = {"rank1": 0, "near_miss": 0, "in_menu": 0, "fringe": 0, "radical": 0}
    rank_values = []

    for tok in tokens:
        r = tok.get("rank", 999)
        if r is None:
            r = 999
        rank_values.append(r)
        zones[rank_zone(r)] += 1

    n = len(rank_values)
    if n == 0:
        return None

    pct = {k: v / n for k, v in zones.items()}

    # Bimodality score: (rank1_pct + radical_pct) / (near_miss_pct + 0.001)
    bimodal_score = (pct["rank1"] + pct["radical"]) / (pct["near_miss"] + 0.001)

    # Sarle's b on log(rank) to handle the long tail
    log_ranks = [math.log(r + 1) for r in rank_values]
    sarle_b = sarle_bimodality(log_ranks)

    # Average S2 by rank zone
    s2_by_zone = defaultdict(list)
    for tok in tokens:
        r = tok.get("rank", 999)
        if r is None:
            r = 999
        s2 = tok.get("s2", 0)
        s2_by_zone[rank_zone(r)].append(s2)

    avg_s2_by_zone = {z: (sum(v) / len(v) if v else 0) for z, v in s2_by_zone.items()}

    return {
        "n": n,
        "rank1_pct": pct["rank1"],
        "near_miss_pct": pct["near_miss"],
        "in_menu_pct": pct["in_menu"],
        "fringe_pct": pct["fringe"],
        "radical_pct": pct["radical"],
        "bimodal_score": bimodal_score,
        "sarle_b": sarle_b,
        "avg_rank": sum(rank_values) / len(rank_values),
        "avg_s2_rank1": avg_s2_by_zone["rank1"],
        "avg_s2_radical": avg_s2_by_zone["radical"],
        "s2_gap_radical_rank1": avg_s2_by_zone["radical"] - avg_s2_by_zone["rank1"],
    }


def main():
    data = load_data()

    era_tokens = defaultdict(list)

    for poem in data:
        era = poem["metadata"].get("era", "unknown")
        lang = poem["metadata"].get("language", "en")
        if lang != "en":
            continue

        for tok in poem.get("tokens", []):
            if tok.get("p_newline", 0) >= 0.9:
                continue
            era_tokens[era].append(tok)

    results = {}
    for era, tokens in era_tokens.items():
        if len(tokens) < 50:
            continue
        r = analyze_era(tokens)
        if r:
            results[era] = r

    # Sort by bimodality score descending
    sorted_eras = sorted(results.items(), key=lambda x: x[1]["bimodal_score"], reverse=True)

    output = {
        "era_results": {era: stats for era, stats in sorted_eras},
        "sorted_by_bimodality": [(era, stats["bimodal_score"]) for era, stats in sorted_eras],
        "bimodality_threshold": 5 / 9,  # Sarle's standard threshold
    }

    with open("results/bimodal_rank_strategy.json", "w") as f:
        json.dump(output, f, indent=2)

    print(f"\nAnalyzed {len(results)} eras")
    print(f"\nTop 15 most bimodal eras (by rank1+radical / near_miss score):\n")
    print(f"{'Era':<25} {'Rank1':>7} {'NearMiss':>9} {'Radical':>8} {'BimodalScore':>13} {'SarleB':>8}")
    print("-" * 75)
    for era, stats in sorted_eras[:20]:
        sb = f"{stats['sarle_b']:.3f}" if stats["sarle_b"] is not None else "  N/A"
        print(
            f"{era:<25} {stats['rank1_pct']:>6.1%} {stats['near_miss_pct']:>8.1%} "
            f"{stats['radical_pct']:>7.1%} {stats['bimodal_score']:>13.2f} {sb:>8}"
        )

    print("\n\nBottom 10 (least bimodal / most even distribution):\n")
    for era, stats in sorted_eras[-10:]:
        sb = f"{stats['sarle_b']:.3f}" if stats["sarle_b"] is not None else "  N/A"
        print(
            f"{era:<25} {stats['rank1_pct']:>6.1%} {stats['near_miss_pct']:>8.1%} "
            f"{stats['radical_pct']:>7.1%} {stats['bimodal_score']:>13.2f} {sb:>8}"
        )

    print("\n\nS2 gap between radical and rank-1 choices, by era:\n")
    s2_gap_sorted = sorted(results.items(), key=lambda x: x[1]["s2_gap_radical_rank1"], reverse=True)
    for era, stats in s2_gap_sorted[:15]:
        print(
            f"{era:<25}  Radical avg S2: {stats['avg_s2_radical']:+.3f}  "
            f"Rank1 avg S2: {stats['avg_s2_rank1']:+.3f}  "
            f"Gap: {stats['s2_gap_radical_rank1']:+.3f}"
        )

    return output


if __name__ == "__main__":
    main()
