"""
S2 Variance Decomposition: Within-Poet vs. Between-Poem Analysis

For each poet with 3+ poems, compute an ANOVA-like variance decomposition:
  - Within-poem variance: how much S2 varies token-to-token inside a single poem
  - Between-poem variance: how much the per-poem mean S2 varies across the poet's work
  - ICC (Intraclass Correlation Coefficient) = between / (between + within)

High ICC → poet's poems are distinguishable from each other (between-poem structure dominates)
Low ICC  → variation is mostly local/token-level (poems are internally noisy, not distinctly profiled)

This tells us: does a poet's "information fingerprint" live at the POEM level or the TOKEN level?
"""

import json
from collections import defaultdict
import math

RESULTS_PATH = "results/corpus_results.json"
OUTPUT_PATH = "results/s2_variance_decomposition.json"
ARTIFACT_THRESHOLD = 0.9  # exclude p_newline > this (stanza-break artifact)
MIN_POEMS = 3
MIN_TOKENS_PER_POEM = 20


def load_data():
    with open(RESULTS_PATH) as f:
        return json.load(f)


def get_clean_s2(poem_data):
    """Return list of S2 values excluding stanza-break artifact tokens."""
    tokens = poem_data.get("tokens", [])
    clean = []
    for tok in tokens:
        p_nl = tok.get("p_newline", 0.0)
        if p_nl >= ARTIFACT_THRESHOLD:
            continue
        s2 = tok.get("s2")
        if s2 is not None and not math.isnan(s2) and not math.isinf(s2):
            clean.append(s2)
    return clean


def mean(vals):
    return sum(vals) / len(vals) if vals else 0.0


def variance(vals):
    if len(vals) < 2:
        return 0.0
    m = mean(vals)
    return sum((v - m) ** 2 for v in vals) / (len(vals) - 1)


def compute_icc(poem_means, poem_vars, poem_ns):
    """
    One-way ANOVA ICC (ICC(1,1)):
      MS_between = SS_between / df_between
      MS_within  = SS_within / df_within
      ICC = (MS_between - MS_within) / (MS_between + (k-1)*MS_within)
    where k = avg group size (tokens per poem).
    """
    k = len(poem_means)
    if k < 2:
        return None, None, None

    grand_mean = sum(m * n for m, n in zip(poem_means, poem_ns)) / sum(poem_ns)

    # SS_between: weighted by group size
    ss_between = sum(n * (m - grand_mean) ** 2 for m, n in zip(poem_means, poem_ns))
    df_between = k - 1

    # SS_within: sum of within-group variances * (n-1)
    ss_within = sum(v * (n - 1) for v, n in zip(poem_vars, poem_ns))
    df_within = sum(poem_ns) - k

    ms_between = ss_between / df_between if df_between > 0 else 0
    ms_within = ss_within / df_within if df_within > 0 else 0

    if ms_between + ms_within == 0:
        return 0.0, ms_between, ms_within

    # Average group size (harmonic-adjusted for unbalanced design)
    n_avg = (sum(poem_ns) - sum(n ** 2 / sum(poem_ns) for n in poem_ns)) / (k - 1)

    icc = (ms_between - ms_within) / (ms_between + (n_avg - 1) * ms_within)
    return icc, ms_between, ms_within


def main():
    data = load_data()

    # Group by poet
    by_poet = defaultdict(list)
    for poem in data:
        meta = poem.get("metadata", {})
        author = meta.get("author", "Unknown")
        era = meta.get("era", "unknown")
        title = meta.get("title", "Untitled")
        s2_vals = get_clean_s2(poem)
        if len(s2_vals) >= MIN_TOKENS_PER_POEM:
            by_poet[author].append({
                "title": title,
                "era": era,
                "s2_vals": s2_vals,
                "mean_s2": mean(s2_vals),
                "var_s2": variance(s2_vals),
                "n": len(s2_vals),
            })

    results = []

    for author, poems in by_poet.items():
        if len(poems) < MIN_POEMS:
            continue

        poem_means = [p["mean_s2"] for p in poems]
        poem_vars = [p["var_s2"] for p in poems]
        poem_ns = [p["n"] for p in poems]

        icc, ms_between, ms_within = compute_icc(poem_means, poem_vars, poem_ns)
        if icc is None:
            continue

        grand_mean = mean(poem_means)
        grand_var = variance(poem_means)

        results.append({
            "author": author,
            "n_poems": len(poems),
            "total_tokens": sum(poem_ns),
            "grand_mean_s2": round(grand_mean, 4),
            "between_poem_variance": round(grand_var, 4),
            "avg_within_poem_variance": round(mean(poem_vars), 4),
            "ms_between": round(ms_between, 4),
            "ms_within": round(ms_within, 4),
            "icc": round(max(icc, -1.0), 4),  # clip at -1 (can be neg if model assumptions violated)
            "poems": [
                {
                    "title": p["title"],
                    "era": p["era"],
                    "mean_s2": round(p["mean_s2"], 4),
                    "std_s2": round(p["var_s2"] ** 0.5, 4),
                    "n_tokens": p["n"],
                }
                for p in sorted(poems, key=lambda x: x["mean_s2"], reverse=True)
            ],
        })

    # Sort by ICC descending (most between-poem differentiated first)
    results.sort(key=lambda x: -x["icc"])

    output = {
        "n_poets_analyzed": len(results),
        "min_poems_threshold": MIN_POEMS,
        "min_tokens_threshold": MIN_TOKENS_PER_POEM,
        "poets": results,
        "summary": {
            "high_icc_poets": [r["author"] for r in results if r["icc"] > 0.1],
            "low_icc_poets": [r["author"] for r in results if r["icc"] < 0.0],
            "mean_icc": round(mean([r["icc"] for r in results]), 4),
            "median_icc": round(sorted([r["icc"] for r in results])[len(results) // 2], 4) if results else 0,
        }
    }

    with open(OUTPUT_PATH, "w") as f:
        json.dump(output, f, indent=2)

    print(f"Analyzed {len(results)} poets with {MIN_POEMS}+ poems")
    print(f"Mean ICC: {output['summary']['mean_icc']}")
    print(f"Median ICC: {output['summary']['median_icc']}")
    print(f"\nTop 10 poets by ICC (most between-poem differentiated):")
    for r in results[:10]:
        print(f"  {r['author']}: ICC={r['icc']:.3f}, n={r['n_poems']} poems, "
              f"MS_between={r['ms_between']:.3f}, MS_within={r['ms_within']:.3f}")
    print(f"\nBottom 5 poets by ICC (most within-poem uniform):")
    for r in results[-5:]:
        print(f"  {r['author']}: ICC={r['icc']:.3f}, n={r['n_poems']} poems")


if __name__ == "__main__":
    main()
