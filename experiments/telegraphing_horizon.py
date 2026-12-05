"""
Telegraphing Horizon: How Far Back Does Poetic Surprise First Appear?

For every high-S2 token at position i, check whether that token appears
in GPT-2's top-10 alternatives at positions i-1, i-2, i-3, i-5, i-10.

This extends telegraphed_surprise.py (which only looked at t-1) to build
a "survival curve": at what lookback distance does the surprising word
first enter the prediction space?

Questions:
  - Is the t-1 anti-telegraphing result stable across all lookback distances?
  - Is there a "preparation window" further back where surprise words do appear?
  - Does the first-appearance distance vary by era, poet, or S2 magnitude?
"""

import json
from collections import defaultdict, Counter

RESULTS_PATH = "results/corpus_results.json"
S2_THRESHOLD = 2.0
P_NEWLINE_ARTIFACT = 0.9
MIN_TOKENS = 10
LOOKBACK_DISTANCES = [1, 2, 3, 5, 10]


def is_artifact(tok):
    return tok.get("p_newline", 0) >= P_NEWLINE_ARTIFACT


def is_whitespace_or_newline(tok):
    text = tok.get("token", "").strip()
    return len(text) == 0 or text == "\n"


def is_pure_punctuation(tok):
    text = tok.get("token", "").strip()
    return len(text) > 0 and all(c in '.,;:!?\'"-—()[]{}' for c in text)


def normalize_token(t):
    return t.strip().lower()


def run():
    with open(RESULTS_PATH) as f:
        data = json.load(f)

    # For each lookback distance d, track:
    #   - spikes where target appeared in alternatives at distance d (cumulative: at ANY d' <= d)
    #   - spikes where target appeared NEWLY at exactly distance d (not at any smaller d')
    horizon_cumulative = {d: 0 for d in LOOKBACK_DISTANCES}
    horizon_first_appearance = {d: 0 for d in LOOKBACK_DISTANCES}
    horizon_never = 0  # never appears at any lookback distance

    # Also track: at exactly which distance the word FIRST appears
    first_dist_counter = Counter()  # distance -> count (0 = never found)

    # Baseline (t-1 only, to replicate the original finding)
    baseline_total = 0
    baseline_telegraphed = 0

    # By S2 magnitude
    s2_buckets = {
        "2-3": {d: 0 for d in LOOKBACK_DISTANCES + ["total", "never"]},
        "3-5": {d: 0 for d in LOOKBACK_DISTANCES + ["total", "never"]},
        "5-10": {d: 0 for d in LOOKBACK_DISTANCES + ["total", "never"]},
        "10+": {d: 0 for d in LOOKBACK_DISTANCES + ["total", "never"]},
    }

    # By era (cumulative at each lookback)
    era_stats = defaultdict(lambda: {
        "total": 0,
        **{d: 0 for d in LOOKBACK_DISTANCES},
        "never": 0
    })

    # Examples: tokens where first appearance is at d=5 or d=10 (interesting cases)
    distant_telegraphed_examples = []
    pure_ambush_examples = []

    total_spikes = 0

    for poem in data:
        meta = poem["metadata"]
        era = meta.get("era", "unknown")
        tokens = poem["tokens"]

        if len(tokens) < MIN_TOKENS:
            continue

        # Build a list of clean tokens for lookback
        # We need position-indexed access, including artifact positions
        # (lookback may cross into artifact positions, which is fine)

        for i, tok in enumerate(tokens):
            # Skip artifact, whitespace, punctuation
            if is_artifact(tok):
                continue
            if is_whitespace_or_newline(tok):
                continue
            if is_pure_punctuation(tok):
                continue

            s2 = tok.get("s2", 0)
            if s2 < S2_THRESHOLD:
                continue
            if i == 0:
                continue

            actual_text = normalize_token(tok["token"])
            total_spikes += 1

            # Determine S2 bucket
            if s2 < 3:
                bucket = "2-3"
            elif s2 < 5:
                bucket = "3-5"
            elif s2 < 10:
                bucket = "5-10"
            else:
                bucket = "10+"

            era_stats[era]["total"] += 1
            s2_buckets[bucket]["total"] += 1

            # For each lookback distance, check if actual_text appears in alternatives
            first_appearance_dist = None  # first distance where the word appears
            cumulative_found = set()

            for d in LOOKBACK_DISTANCES:
                # Look at position i - d (may be out of bounds)
                lookback_idx = i - d
                if lookback_idx < 0:
                    continue
                lookback_tok = tokens[lookback_idx]
                # Allow lookback through artifact positions (we look at their alternatives)
                alts = lookback_tok.get("alternatives", [])
                found_at_d = any(normalize_token(a["token"]) == actual_text for a in alts)

                if found_at_d:
                    cumulative_found.add(d)
                    # Track first appearance (smallest d where word appears)
                    if first_appearance_dist is None:
                        first_appearance_dist = d

                    # Collect example for distant telegraphing (d >= 5, not at d=1,2,3)
                    if d >= 5 and 1 not in cumulative_found and 2 not in cumulative_found and 3 not in cumulative_found:
                        if len(distant_telegraphed_examples) < 15:
                            distant_telegraphed_examples.append({
                                "s2": round(s2, 2),
                                "first_dist": d,
                                "token": tok["token"],
                                "lookback_token": lookback_tok["token"],
                                "lookback_top3": [a["token"] for a in alts[:3]],
                                "era": era,
                                "title": meta.get("title", ""),
                                "author": meta.get("author", ""),
                            })

            # Cumulative counts: at distance d, word appeared at ANY d' <= d
            for d in LOOKBACK_DISTANCES:
                if any(d_prime in cumulative_found for d_prime in LOOKBACK_DISTANCES if d_prime <= d):
                    horizon_cumulative[d] += 1
                    era_stats[era][d] += 1
                    s2_buckets[bucket][d] += 1

            # First-appearance tracking
            if first_appearance_dist is not None:
                first_dist_counter[first_appearance_dist] += 1
                horizon_first_appearance[first_appearance_dist] += 1
            else:
                horizon_never += 1
                first_dist_counter[0] += 1  # 0 = never
                era_stats[era]["never"] += 1
                s2_buckets[bucket]["never"] += 1
                if len(pure_ambush_examples) < 10:
                    pure_ambush_examples.append({
                        "s2": round(s2, 2),
                        "token": tok["token"],
                        "era": era,
                        "title": meta.get("title", ""),
                        "author": meta.get("author", ""),
                        "prev_token": tokens[i-1]["token"] if i >= 1 else "",
                        "prev_top3": [a["token"] for a in tokens[i-1].get("alternatives", [])[:3]] if i >= 1 else [],
                    })

        # Baseline: non-spike positions at t-1 (to replicate original finding)
        for i, tok in enumerate(tokens):
            if is_artifact(tok) or is_whitespace_or_newline(tok) or is_pure_punctuation(tok):
                continue
            s2 = tok.get("s2", 0)
            if s2 >= S2_THRESHOLD or s2 < -5:
                continue
            if i == 0:
                continue
            prev_tok = tokens[i - 1]
            actual_text = normalize_token(tok["token"])
            alts = prev_tok.get("alternatives", [])
            baseline_total += 1
            if any(normalize_token(a["token"]) == actual_text for a in alts):
                baseline_telegraphed += 1

    # Build era-level horizon rates
    era_horizon_rates = []
    for era, stats in era_stats.items():
        if stats["total"] < 10:
            continue
        total = stats["total"]
        row = {
            "era": era,
            "total": total,
            "never_pct": round(100 * stats["never"] / total, 1),
        }
        for d in LOOKBACK_DISTANCES:
            row[f"d{d}_pct"] = round(100 * stats[d] / total, 1)
        era_horizon_rates.append(row)
    era_horizon_rates.sort(key=lambda x: x["d1_pct"])

    baseline_rate = round(baseline_telegraphed / baseline_total, 4) if baseline_total > 0 else 0

    # Survival curve: fraction of spikes NOT yet "accounted for" at each lookback
    survival_curve = {}
    for d in LOOKBACK_DISTANCES:
        found_rate = round(horizon_cumulative[d] / total_spikes, 4) if total_spikes > 0 else 0
        survival_curve[d] = {
            "found_rate": found_rate,
            "unfound_pct": round(100 * (1 - found_rate), 1),
            "count": horizon_cumulative[d],
        }

    result = {
        "summary": {
            "total_spikes": total_spikes,
            "s2_threshold": S2_THRESHOLD,
            "lookback_distances": LOOKBACK_DISTANCES,
            "baseline_rate_t1": baseline_rate,
            "baseline_telegraphed": baseline_telegraphed,
            "baseline_total": baseline_total,
            "never_found": horizon_never,
            "never_pct": round(100 * horizon_never / total_spikes, 1) if total_spikes else 0,
        },
        "survival_curve": survival_curve,
        "first_appearance_distribution": {
            "0_never": first_dist_counter[0],
            **{str(d): first_dist_counter[d] for d in LOOKBACK_DISTANCES}
        },
        "s2_bucket_rates": {
            bucket: {
                "total": stats["total"],
                "never_pct": round(100 * stats["never"] / stats["total"], 1) if stats["total"] else 0,
                **{
                    f"d{d}_pct": round(100 * stats[d] / stats["total"], 1) if stats["total"] else 0
                    for d in LOOKBACK_DISTANCES
                }
            }
            for bucket, stats in s2_buckets.items()
        },
        "era_horizon_rates": era_horizon_rates,
        "distant_telegraphed_examples": sorted(distant_telegraphed_examples, key=lambda x: -x["s2"])[:10],
        "pure_ambush_examples": sorted(pure_ambush_examples, key=lambda x: -x["s2"])[:10],
    }

    out_path = "results/telegraphing_horizon.json"
    with open(out_path, "w") as f:
        json.dump(result, f, indent=2)

    print(f"Results saved to {out_path}")
    return result


if __name__ == "__main__":
    result = run()
    s = result["summary"]

    print(f"\nTotal spikes (s2>{s['s2_threshold']}, clean): {s['total_spikes']}")
    print(f"Baseline telegraphing rate (t-1): {s['baseline_rate_t1']*100:.1f}%")
    print(f"\nSurvival curve: fraction found at each lookback distance")
    print(f"{'Distance':>10} {'Found rate':>12} {'Never yet %':>13}")
    for d, v in result["survival_curve"].items():
        print(f"  t-{d:<6} {v['found_rate']*100:>10.1f}%  {v['unfound_pct']:>11.1f}%")

    print(f"\nNever found at any lookback: {s['never_found']} ({s['never_pct']}%)")

    print(f"\nFirst-appearance distribution:")
    fad = result["first_appearance_distribution"]
    total = s["total_spikes"]
    print(f"  Never found:  {fad['0_never']:>5} ({100*fad['0_never']/total:.1f}%)")
    for d in LOOKBACK_DISTANCES:
        cnt = fad[str(d)]
        print(f"  First at t-{d}: {cnt:>5} ({100*cnt/total:.1f}%)")

    print(f"\nBy S2 magnitude (cumulative found at t-10):")
    for bucket, v in result["s2_bucket_rates"].items():
        d10 = v.get("d10_pct", 0)
        print(f"  {bucket}: found={d10}%, never={v['never_pct']}% (n={v['total']})")

    print(f"\nEra horizon rates (sorted by d1 rate, ascending = least telegraphed at t-1):")
    for row in result["era_horizon_rates"][:8]:
        print(f"  {row['era']:25s}: t-1={row['d1_pct']}% t-5={row['d5_pct']}% t-10={row['d10_pct']}% never={row['never_pct']}%")
