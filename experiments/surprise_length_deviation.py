"""
Surprise and Length Deviation: When poets surprise us, do they choose
shorter or longer words than GPT-2 predicted?

New question (Nov 2026): Word-length analysis of S2 looks at whether longer
words have higher S2. But we ask a different question: at HIGH-S2 positions,
is the actual word choice SHORTER or LONGER than the model's top alternative?

This "length deviation" (len_actual - len_predicted_top) measures whether
poetic surprise tends toward compression (shorter, punchier) or expansion
(longer, more elaborate). We split by era, by rank zone, and by S2 level.
"""

import json
import numpy as np
from collections import defaultdict

def token_char_len(tok):
    """Clean token length in characters (strip leading space)."""
    return len(tok.strip())

def run():
    with open("results/corpus_results.json") as f:
        data = json.load(f)

    results = {
        "s2_bin_length_dev": [],       # (s2_bin, mean_len_dev, n)
        "rank_zone_length_dev": [],    # (rank_zone, mean_len_dev, n)
        "era_stats": {},               # era -> {mean_len_dev, compression_ratio, n}
        "poet_stats": {},              # poet -> stats
        "top_compression_tokens": [],  # high-S2, actual shorter than predicted
        "top_expansion_tokens": [],    # high-S2, actual longer than predicted
        "metadata": {}
    }

    # Collect per-token data
    all_tokens = []

    for poem in data:
        meta = poem.get("metadata", {})
        era = meta.get("era", "unknown")
        author = meta.get("author", "unknown")

        for tok in poem.get("tokens", []):
            if tok.get("p_newline", 0) >= 0.9:
                continue  # skip stanza-break artifacts

            alts = tok.get("alternatives", [])
            if not alts:
                continue

            actual = tok["token"]
            top_pred = alts[0]["token"]
            s2 = tok["s2"]
            rank = tok.get("rank", 999)
            surprisal = tok["surprisal"]
            entropy = tok["entropy"]

            len_actual = token_char_len(actual)
            len_pred = token_char_len(top_pred)

            if len_pred == 0:
                continue

            len_dev = len_actual - len_pred
            # positive = actual longer than predicted
            # negative = actual shorter than predicted

            all_tokens.append({
                "s2": s2,
                "surprisal": surprisal,
                "entropy": entropy,
                "rank": rank,
                "actual": actual,
                "top_pred": top_pred,
                "len_actual": len_actual,
                "len_pred": len_pred,
                "len_dev": len_dev,
                "len_ratio": len_actual / max(len_pred, 1),
                "era": era,
                "author": author,
            })

    # === S2 bin analysis ===
    s2_bins = {
        "very_negative (<-5)": (-999, -5),
        "negative (-5 to -1)": (-5, -1),
        "near_zero (-1 to 1)": (-1, 1),
        "positive (1 to 5)": (1, 5),
        "high (5 to 10)": (5, 10),
        "very_high (>10)": (10, 999),
    }
    for label, (lo, hi) in s2_bins.items():
        group = [t for t in all_tokens if lo <= t["s2"] < hi]
        if group:
            devs = [t["len_dev"] for t in group]
            results["s2_bin_length_dev"].append({
                "bin": label,
                "mean_len_dev": round(np.mean(devs), 3),
                "std_len_dev": round(np.std(devs), 3),
                "pct_compression": round(100 * sum(1 for d in devs if d < 0) / len(devs), 1),
                "pct_expansion": round(100 * sum(1 for d in devs if d > 0) / len(devs), 1),
                "pct_equal": round(100 * sum(1 for d in devs if d == 0) / len(devs), 1),
                "n": len(group),
            })

    # === Rank zone analysis ===
    rank_zones = {
        "exact_match (rank 1)": (1, 1),
        "near_miss (rank 2-5)": (2, 5),
        "moderate (rank 6-20)": (6, 20),
        "distant (rank 21-100)": (21, 100),
        "extreme (rank >100)": (101, 99999),
    }
    for label, (lo, hi) in rank_zones.items():
        group = [t for t in all_tokens if lo <= t["rank"] <= hi]
        if group:
            devs = [t["len_dev"] for t in group]
            results["rank_zone_length_dev"].append({
                "zone": label,
                "mean_len_dev": round(np.mean(devs), 3),
                "pct_compression": round(100 * sum(1 for d in devs if d < 0) / len(devs), 1),
                "pct_expansion": round(100 * sum(1 for d in devs if d > 0) / len(devs), 1),
                "mean_s2": round(np.mean([t["s2"] for t in group]), 3),
                "n": len(group),
            })

    # === Era analysis ===
    era_groups = defaultdict(list)
    for t in all_tokens:
        era_groups[t["era"]].append(t)

    for era, group in era_groups.items():
        if len(group) < 20:
            continue
        devs = [t["len_dev"] for t in group]
        # Only look at high-S2 tokens (s2 > 2) for the compressed/expanded measure
        high_s2 = [t for t in group if t["s2"] > 2]
        high_devs = [t["len_dev"] for t in high_s2] if high_s2 else devs
        results["era_stats"][era] = {
            "mean_len_dev_all": round(np.mean(devs), 3),
            "mean_len_dev_high_s2": round(np.mean(high_devs), 3),
            "pct_compression_high_s2": round(
                100 * sum(1 for d in high_devs if d < 0) / len(high_devs), 1
            ) if high_devs else 0,
            "n_all": len(group),
            "n_high_s2": len(high_s2),
        }

    # === Poet analysis ===
    poet_groups = defaultdict(list)
    for t in all_tokens:
        poet_groups[t["author"]].append(t)

    for poet, group in poet_groups.items():
        high_s2 = [t for t in group if t["s2"] > 2]
        if len(high_s2) < 10:
            continue
        devs = [t["len_dev"] for t in high_s2]
        results["poet_stats"][poet] = {
            "mean_len_dev_high_s2": round(np.mean(devs), 3),
            "pct_compression": round(100 * sum(1 for d in devs if d < 0) / len(devs), 1),
            "pct_expansion": round(100 * sum(1 for d in devs if d > 0) / len(devs), 1),
            "n_high_s2": len(high_s2),
        }

    # === Most dramatic compression/expansion examples ===
    high_s2_tokens = [t for t in all_tokens if t["s2"] > 5]
    compressions = sorted(high_s2_tokens, key=lambda t: t["len_dev"])[:20]
    expansions = sorted(high_s2_tokens, key=lambda t: -t["len_dev"])[:20]

    results["top_compression_tokens"] = [
        {
            "actual": t["actual"],
            "predicted": t["top_pred"],
            "len_dev": t["len_dev"],
            "s2": round(t["s2"], 2),
            "era": t["era"],
            "author": t["author"],
        }
        for t in compressions
    ]
    results["top_expansion_tokens"] = [
        {
            "actual": t["actual"],
            "predicted": t["top_pred"],
            "len_dev": t["len_dev"],
            "s2": round(t["s2"], 2),
            "era": t["era"],
            "author": t["author"],
        }
        for t in expansions
    ]

    results["metadata"] = {
        "total_tokens_analyzed": len(all_tokens),
        "total_high_s2": len([t for t in all_tokens if t["s2"] > 2]),
        "overall_mean_len_dev": round(np.mean([t["len_dev"] for t in all_tokens]), 4),
        "overall_pct_compression": round(
            100 * sum(1 for t in all_tokens if t["len_dev"] < 0) / len(all_tokens), 2
        ),
        "overall_pct_expansion": round(
            100 * sum(1 for t in all_tokens if t["len_dev"] > 0) / len(all_tokens), 2
        ),
        "overall_pct_equal": round(
            100 * sum(1 for t in all_tokens if t["len_dev"] == 0) / len(all_tokens), 2
        ),
    }

    with open("results/surprise_length_deviation.json", "w") as f:
        json.dump(results, f, indent=2)
    print("Done. Wrote results/surprise_length_deviation.json")
    print(f"Analyzed {len(all_tokens):,} tokens")
    print(f"Overall mean length deviation: {results['metadata']['overall_mean_len_dev']}")
    print(f"Compression: {results['metadata']['overall_pct_compression']}%  "
          f"Expansion: {results['metadata']['overall_pct_expansion']}%  "
          f"Equal: {results['metadata']['overall_pct_equal']}%")

if __name__ == "__main__":
    run()
