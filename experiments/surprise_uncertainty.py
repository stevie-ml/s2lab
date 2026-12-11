"""
S2 'Uncertainty Principle' Analysis
=====================================
For each poem, we compute (mean_s2, std_s2) — a 2D point in surprise space.
The quadrant a poem falls in defines its strategic mode:
  Q1 (+mean, +std): "High-tension" — consistently surprising AND volatile
  Q2 (-mean, +std): "Ambush" — usually conformist but with sharp spikes
  Q3 (-mean, -std): "Smooth" — conformist and consistent
  Q4 (+mean, -std): "Persistent" — above-average surprise but stable

We then test whether eras, poets, and genres cluster in surprise space.
"""

import json
import sys
import os
from collections import defaultdict

RESULTS_PATH = os.path.join(os.path.dirname(__file__), "..", "results", "corpus_results.json")


def load_data():
    with open(RESULTS_PATH) as f:
        return json.load(f)


def classify_quadrant(mean_s2, std_s2, global_mean, global_std):
    """Assign quadrant label based on deviations from corpus mean."""
    high_mean = mean_s2 > global_mean
    high_std = std_s2 > global_std
    if high_mean and high_std:
        return "Q1_high_tension"
    elif not high_mean and high_std:
        return "Q2_ambush"
    elif not high_mean and not high_std:
        return "Q3_smooth"
    else:
        return "Q4_persistent"


def analyze(data):
    poems = []
    for item in data:
        meta = item["metadata"]
        summary = item["summary"]
        # Also compute from token-level data for accuracy
        tokens = item.get("tokens", [])
        s2_vals = [t["s2"] for t in tokens if t.get("p_newline", 1.0) < 0.9]
        if len(s2_vals) < 5:
            s2_vals = [t["s2"] for t in tokens]
        if not s2_vals:
            continue
        mean_s2 = sum(s2_vals) / len(s2_vals)
        variance = sum((x - mean_s2) ** 2 for x in s2_vals) / len(s2_vals)
        std_s2 = variance ** 0.5
        poems.append({
            "title": meta["title"],
            "author": meta["author"],
            "era": meta.get("era", "unknown"),
            "year": meta.get("year", 0),
            "mean_s2": mean_s2,
            "std_s2": std_s2,
            "n_tokens": len(s2_vals),
        })

    # Global stats
    all_means = [p["mean_s2"] for p in poems]
    all_stds = [p["std_s2"] for p in poems]
    global_mean = sum(all_means) / len(all_means)
    global_std = sum(all_stds) / len(all_stds)

    # Assign quadrants
    for p in poems:
        p["quadrant"] = classify_quadrant(p["mean_s2"], p["std_s2"], global_mean, global_std)

    # --- Era analysis ---
    era_buckets = defaultdict(list)
    for p in poems:
        era_buckets[p["era"]].append(p)

    era_stats = []
    for era, ps in era_buckets.items():
        if len(ps) < 2:
            continue
        means = [p["mean_s2"] for p in ps]
        stds = [p["std_s2"] for p in ps]
        avg_mean = sum(means) / len(means)
        avg_std = sum(stds) / len(stds)
        q_counts = defaultdict(int)
        for p in ps:
            q_counts[p["quadrant"]] += 1
        dominant_q = max(q_counts, key=lambda k: q_counts[k])
        era_stats.append({
            "era": era,
            "n": len(ps),
            "avg_mean_s2": round(avg_mean, 4),
            "avg_std_s2": round(avg_std, 4),
            "dominant_quadrant": dominant_q,
            "q1_pct": round(100 * q_counts["Q1_high_tension"] / len(ps), 1),
            "q2_pct": round(100 * q_counts["Q2_ambush"] / len(ps), 1),
            "q3_pct": round(100 * q_counts["Q3_smooth"] / len(ps), 1),
            "q4_pct": round(100 * q_counts["Q4_persistent"] / len(ps), 1),
        })
    era_stats.sort(key=lambda x: x["avg_mean_s2"], reverse=True)

    # --- Author analysis ---
    author_buckets = defaultdict(list)
    for p in poems:
        author_buckets[p["author"]].append(p)

    author_stats = []
    for author, ps in author_buckets.items():
        if len(ps) < 2:
            continue
        means = [p["mean_s2"] for p in ps]
        stds = [p["std_s2"] for p in ps]
        avg_mean = sum(means) / len(means)
        avg_std = sum(stds) / len(stds)
        q_counts = defaultdict(int)
        for p in ps:
            q_counts[p["quadrant"]] += 1
        dominant_q = max(q_counts, key=lambda k: q_counts[k])
        author_stats.append({
            "author": author,
            "n": len(ps),
            "avg_mean_s2": round(avg_mean, 4),
            "avg_std_s2": round(avg_std, 4),
            "dominant_quadrant": dominant_q,
        })
    author_stats.sort(key=lambda x: x["avg_std_s2"], reverse=True)

    # --- Extreme poems ---
    # Highest mean S2 (most persistently surprising)
    highest_mean = sorted(poems, key=lambda p: p["mean_s2"], reverse=True)[:10]
    # Highest std S2 (most volatile / ambush-style)
    highest_std = sorted(poems, key=lambda p: p["std_s2"], reverse=True)[:10]
    # Lowest std (smoothest)
    lowest_std = sorted(poems, key=lambda p: p["std_s2"])[:10]

    # --- Quadrant breakdown ---
    quad_counts = defaultdict(int)
    for p in poems:
        quad_counts[p["quadrant"]] += 1

    # --- Mean vs Std correlation ---
    n = len(poems)
    mx = sum(p["mean_s2"] for p in poems) / n
    sx = sum(p["std_s2"] for p in poems) / n
    cov = sum((p["mean_s2"] - mx) * (p["std_s2"] - sx) for p in poems) / n
    var_m = sum((p["mean_s2"] - mx) ** 2 for p in poems) / n
    var_s = sum((p["std_s2"] - sx) ** 2 for p in poems) / n
    corr = cov / ((var_m * var_s) ** 0.5) if var_m > 0 and var_s > 0 else 0

    return {
        "corpus_summary": {
            "n_poems": len(poems),
            "global_mean_s2": round(global_mean, 4),
            "global_std_s2": round(global_std, 4),
            "mean_std_correlation": round(corr, 4),
        },
        "quadrant_distribution": {k: v for k, v in quad_counts.items()},
        "era_stats": era_stats,
        "top_authors_by_volatility": author_stats[:20],
        "most_persistent_surprise": [
            {"title": p["title"], "author": p["author"], "era": p["era"],
             "mean_s2": round(p["mean_s2"], 4), "std_s2": round(p["std_s2"], 4), "quadrant": p["quadrant"]}
            for p in highest_mean
        ],
        "most_volatile": [
            {"title": p["title"], "author": p["author"], "era": p["era"],
             "mean_s2": round(p["mean_s2"], 4), "std_s2": round(p["std_s2"], 4), "quadrant": p["quadrant"]}
            for p in highest_std
        ],
        "smoothest": [
            {"title": p["title"], "author": p["author"], "era": p["era"],
             "mean_s2": round(p["mean_s2"], 4), "std_s2": round(p["std_s2"], 4), "quadrant": p["quadrant"]}
            for p in lowest_std
        ],
        "per_poem_data": [
            {"title": p["title"], "author": p["author"], "era": p["era"],
             "mean_s2": round(p["mean_s2"], 4), "std_s2": round(p["std_s2"], 4),
             "quadrant": p["quadrant"], "n_tokens": p["n_tokens"]}
            for p in sorted(poems, key=lambda x: x["mean_s2"])
        ],
    }


if __name__ == "__main__":
    print("Loading corpus data...")
    data = load_data()
    print(f"Loaded {len(data)} poems. Analyzing...")
    results = analyze(data)
    out_path = os.path.join(os.path.dirname(__file__), "..", "results", "surprise_uncertainty.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Results saved to {out_path}")

    # Print summary
    cs = results["corpus_summary"]
    print(f"\nCorpus: {cs['n_poems']} poems")
    print(f"Global mean S2: {cs['global_mean_s2']}")
    print(f"Global std S2: {cs['global_std_s2']}")
    print(f"Mean-Std correlation: {cs['mean_std_correlation']}")

    print("\nQuadrant Distribution:")
    for q, n in results["quadrant_distribution"].items():
        print(f"  {q}: {n}")

    print("\nTop 5 eras by mean S2:")
    for e in results["era_stats"][:5]:
        print(f"  {e['era']}: mean={e['avg_mean_s2']}, std={e['avg_std_s2']}, dominant={e['dominant_quadrant']}")

    print("\nMost volatile poems:")
    for p in results["most_volatile"][:5]:
        print(f"  '{p['title']}' ({p['author']}) std={p['std_s2']}, mean={p['mean_s2']}, {p['quadrant']}")

    print("\nMost persistently surprising:")
    for p in results["most_persistent_surprise"][:5]:
        print(f"  '{p['title']}' ({p['author']}) mean={p['mean_s2']}, std={p['std_s2']}, {p['quadrant']}")
