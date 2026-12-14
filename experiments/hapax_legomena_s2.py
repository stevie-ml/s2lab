"""
Hapax Legomena vs. Repeated Vocabulary: Does one-time use signal surprise?

Theory: Words used only once in a poem (hapax legomena) may be chosen
specifically for their surprise value, while repeated words anchor and
confirm semantic territory. If true, hapaxes should have higher S2 and
repeated words lower S2.

Also examines: how does S2 change across repeated occurrences of the
same token? (First occurrence vs. second vs. later — the "familiarity decay")
"""

import json
import re
from collections import defaultdict, Counter
import statistics
import numpy as np

RESULTS_PATH = "results/corpus_results.json"
OUTPUT_PATH = "results/hapax_legomena_s2.json"

ARTIFACT_TOKENS = {'\n', ' \n', '\n\n', ' –', ' —', '–', '—', '—', '–'}

def is_artifact(token: str) -> bool:
    if token.strip() in ('', '\n', '–', '—', '-', ',', '.', '!', '?', ';', ':', '"', "'", '(', ')'):
        return True
    if token in ARTIFACT_TOKENS:
        return True
    return False


def normalize_token(tok: str) -> str:
    """Lowercase and strip leading space for frequency counting."""
    return tok.strip().lower()


def analyze_poem(poem: dict) -> dict | None:
    tokens = poem.get("tokens", [])
    if len(tokens) < 15:
        return None

    meta = poem.get("metadata", {})

    # Build frequency table (normalized token → count)
    freq: Counter = Counter()
    clean_tokens = []
    for t in tokens:
        tok = t["token"]
        if is_artifact(tok):
            continue
        norm = normalize_token(tok)
        if not norm:
            continue
        freq[norm] += 1
        clean_tokens.append(t)

    if len(clean_tokens) < 10:
        return None

    # Classify each token by frequency tier
    # hapax = 1, low-repeat = 2-3, mid-repeat = 4-9, high-repeat = 10+
    hapax_s2, low_rep_s2, mid_rep_s2, high_rep_s2 = [], [], [], []

    # Track per-occurrence S2 (1st, 2nd, 3rd+)
    occurrence_tracker: dict = defaultdict(int)  # norm_token -> occurrence count
    occ1_s2, occ2_s2, occ3plus_s2 = [], [], []

    for t in clean_tokens:
        norm = normalize_token(t["token"])
        s2 = t["s2"]

        # Frequency tier
        f = freq[norm]
        if f == 1:
            hapax_s2.append(s2)
        elif f <= 3:
            low_rep_s2.append(s2)
        elif f <= 9:
            mid_rep_s2.append(s2)
        else:
            high_rep_s2.append(s2)

        # Occurrence tracking
        occurrence_tracker[norm] += 1
        occ = occurrence_tracker[norm]
        if occ == 1:
            occ1_s2.append(s2)
        elif occ == 2:
            occ2_s2.append(s2)
        else:
            occ3plus_s2.append(s2)

    def safe_mean(lst):
        return statistics.mean(lst) if lst else None

    hapax_ratio = len(hapax_s2) / len(clean_tokens) if clean_tokens else 0

    return {
        "title": meta.get("title", "?"),
        "author": meta.get("author", "?"),
        "era": meta.get("era", "?"),
        "year": meta.get("year"),
        "n_clean_tokens": len(clean_tokens),
        "hapax_ratio": round(hapax_ratio, 4),
        "freq_tiers": {
            "hapax_n": len(hapax_s2),
            "hapax_mean_s2": safe_mean(hapax_s2),
            "low_rep_n": len(low_rep_s2),
            "low_rep_mean_s2": safe_mean(low_rep_s2),
            "mid_rep_n": len(mid_rep_s2),
            "mid_rep_mean_s2": safe_mean(mid_rep_s2),
            "high_rep_n": len(high_rep_s2),
            "high_rep_mean_s2": safe_mean(high_rep_s2),
        },
        "occurrence_decay": {
            "occ1_n": len(occ1_s2),
            "occ1_mean_s2": safe_mean(occ1_s2),
            "occ2_n": len(occ2_s2),
            "occ2_mean_s2": safe_mean(occ2_s2),
            "occ3plus_n": len(occ3plus_s2),
            "occ3plus_mean_s2": safe_mean(occ3plus_s2),
        },
    }


def main():
    with open(RESULTS_PATH) as f:
        corpus = json.load(f)

    print(f"Loaded {len(corpus)} poems")

    results = []
    for poem in corpus:
        lang = poem.get("metadata", {}).get("language", "en")
        if lang != "en":
            continue
        r = analyze_poem(poem)
        if r:
            results.append(r)

    print(f"Analyzed {len(results)} poems")

    # --- Global aggregation ---
    all_hapax, all_low_rep, all_mid_rep, all_high_rep = [], [], [], []
    all_occ1, all_occ2, all_occ3plus = [], [], []

    for r in results:
        ft = r["freq_tiers"]
        od = r["occurrence_decay"]
        if ft["hapax_mean_s2"] is not None:
            all_hapax.append((ft["hapax_n"], ft["hapax_mean_s2"]))
        if ft["low_rep_mean_s2"] is not None:
            all_low_rep.append((ft["low_rep_n"], ft["low_rep_mean_s2"]))
        if ft["mid_rep_mean_s2"] is not None:
            all_mid_rep.append((ft["mid_rep_n"], ft["mid_rep_mean_s2"]))
        if ft["high_rep_mean_s2"] is not None:
            all_high_rep.append((ft["high_rep_n"], ft["high_rep_mean_s2"]))
        if od["occ1_mean_s2"] is not None:
            all_occ1.append((od["occ1_n"], od["occ1_mean_s2"]))
        if od["occ2_mean_s2"] is not None:
            all_occ2.append((od["occ2_n"], od["occ2_mean_s2"]))
        if od["occ3plus_mean_s2"] is not None:
            all_occ3plus.append((od["occ3plus_n"], od["occ3plus_mean_s2"]))

    def weighted_mean(pairs):
        if not pairs:
            return None
        total_n = sum(n for n, _ in pairs)
        total_s = sum(n * s for n, s in pairs)
        return total_s / total_n if total_n > 0 else None

    global_freq_summary = {
        "hapax": {
            "n_poems": len(all_hapax),
            "weighted_mean_s2": weighted_mean(all_hapax),
        },
        "low_repeat_2_3": {
            "n_poems": len(all_low_rep),
            "weighted_mean_s2": weighted_mean(all_low_rep),
        },
        "mid_repeat_4_9": {
            "n_poems": len(all_mid_rep),
            "weighted_mean_s2": weighted_mean(all_mid_rep),
        },
        "high_repeat_10plus": {
            "n_poems": len(all_high_rep),
            "weighted_mean_s2": weighted_mean(all_high_rep),
        },
    }

    global_occurrence_summary = {
        "first_occurrence": {
            "n_poems": len(all_occ1),
            "weighted_mean_s2": weighted_mean(all_occ1),
        },
        "second_occurrence": {
            "n_poems": len(all_occ2),
            "weighted_mean_s2": weighted_mean(all_occ2),
        },
        "third_plus_occurrence": {
            "n_poems": len(all_occ3plus),
            "weighted_mean_s2": weighted_mean(all_occ3plus),
        },
    }

    # --- Era-level breakdown ---
    era_data = defaultdict(lambda: {"hapax": [], "repeat": [], "poems": []})
    for r in results:
        era = r["era"]
        ft = r["freq_tiers"]
        era_data[era]["poems"].append(r["title"])
        if ft["hapax_mean_s2"] is not None and ft["hapax_n"] >= 3:
            era_data[era]["hapax"].append((ft["hapax_n"], ft["hapax_mean_s2"]))
        # Combine all repeat tiers
        for key in ("low_rep", "mid_rep", "high_rep"):
            n = ft.get(f"{key}_n", 0)
            s = ft.get(f"{key}_mean_s2")
            if s is not None and n >= 3:
                era_data[era]["repeat"].append((n, s))

    era_summary = {}
    for era, d in era_data.items():
        wm_hapax = weighted_mean(d["hapax"])
        wm_repeat = weighted_mean(d["repeat"])
        if wm_hapax is not None and wm_repeat is not None:
            era_summary[era] = {
                "n_poems": len(d["poems"]),
                "hapax_weighted_mean_s2": round(wm_hapax, 4),
                "repeat_weighted_mean_s2": round(wm_repeat, 4),
                "hapax_advantage": round(wm_hapax - wm_repeat, 4),
            }

    # Sort by hapax_advantage
    era_summary_sorted = dict(sorted(
        era_summary.items(), key=lambda x: x[1]["hapax_advantage"], reverse=True
    ))

    # --- Hapax ratio vs poem-level mean S2 correlation ---
    hapax_ratio_vs_s2 = []
    for r in results:
        hapax_ratio_vs_s2.append({
            "hapax_ratio": r["hapax_ratio"],
            "poem_mean_s2": statistics.mean(
                [t for t in [r["freq_tiers"]["hapax_mean_s2"],
                              r["freq_tiers"]["low_rep_mean_s2"],
                              r["freq_tiers"]["mid_rep_mean_s2"],
                              r["freq_tiers"]["high_rep_mean_s2"]]
                 if t is not None]
            ) if any(r["freq_tiers"][k] is not None for k in ["hapax_mean_s2", "low_rep_mean_s2", "mid_rep_mean_s2", "high_rep_mean_s2"]) else None,
            "era": r["era"],
            "title": r["title"],
        })

    # Pearson correlation between hapax_ratio and overall mean s2
    valid_pairs = [(x["hapax_ratio"], x["poem_mean_s2"]) for x in hapax_ratio_vs_s2 if x["poem_mean_s2"] is not None]
    if len(valid_pairs) > 10:
        xs = [p[0] for p in valid_pairs]
        ys = [p[1] for p in valid_pairs]
        n = len(xs)
        mx, my = sum(xs)/n, sum(ys)/n
        cov = sum((x-mx)*(y-my) for x,y in zip(xs,ys)) / n
        sx = (sum((x-mx)**2 for x in xs)/n)**0.5
        sy = (sum((y-my)**2 for y in ys)/n)**0.5
        pearson_r = cov / (sx * sy) if sx > 0 and sy > 0 else 0.0
    else:
        pearson_r = 0.0

    # --- Top & bottom poems by hapax advantage ---
    poems_with_advantage = []
    for r in results:
        ft = r["freq_tiers"]
        hapax_ms = ft["hapax_mean_s2"]
        # Weighted repeat mean
        rep_parts = []
        for key in ("low_rep", "mid_rep", "high_rep"):
            n = ft.get(f"{key}_n", 0)
            s = ft.get(f"{key}_mean_s2")
            if s is not None and n >= 3:
                rep_parts.append((n, s))
        rep_wm = weighted_mean(rep_parts)
        if hapax_ms is not None and rep_wm is not None and ft["hapax_n"] >= 5:
            poems_with_advantage.append({
                "title": r["title"],
                "author": r["author"],
                "era": r["era"],
                "hapax_mean_s2": round(hapax_ms, 4),
                "repeat_mean_s2": round(rep_wm, 4),
                "advantage": round(hapax_ms - rep_wm, 4),
                "hapax_ratio": r["hapax_ratio"],
            })

    poems_with_advantage.sort(key=lambda x: x["advantage"], reverse=True)

    output = {
        "n_poems_analyzed": len(results),
        "global_frequency_tier_summary": {
            k: {kk: round(vv, 4) if isinstance(vv, float) else vv for kk, vv in v.items()}
            for k, v in global_freq_summary.items()
        },
        "global_occurrence_decay_summary": {
            k: {kk: round(vv, 4) if isinstance(vv, float) else vv for kk, vv in v.items()}
            for k, v in global_occurrence_summary.items()
        },
        "era_summary": era_summary_sorted,
        "hapax_ratio_vs_poem_mean_s2_pearson_r": round(pearson_r, 4),
        "top20_poems_hapax_advantage": poems_with_advantage[:20],
        "bottom20_poems_hapax_advantage": poems_with_advantage[-20:],
        "per_poem_results": results[:100],  # first 100 for inspection
    }

    with open(OUTPUT_PATH, "w") as f:
        json.dump(output, f, indent=2)

    print(f"\nResults saved to {OUTPUT_PATH}")

    # Print summary
    print("\n=== GLOBAL FREQUENCY TIER SUMMARY ===")
    for tier, d in global_freq_summary.items():
        wm = d["weighted_mean_s2"]
        wm_str = f"{wm:+.4f}" if wm is not None else "N/A"
        print(f"  {tier:25s}: mean S2 = {wm_str}  (n poems = {d['n_poems']})")

    print("\n=== OCCURRENCE DECAY (1st → 2nd → 3rd+) ===")
    for occ, d in global_occurrence_summary.items():
        wm = d["weighted_mean_s2"]
        wm_str = f"{wm:+.4f}" if wm is not None else "N/A"
        print(f"  {occ:25s}: mean S2 = {wm_str}  (n poems = {d['n_poems']})")

    print("\n=== ERA SUMMARY (hapax advantage = hapax S2 - repeat S2) ===")
    for era, d in list(era_summary_sorted.items())[:15]:
        print(f"  {era:25s}: hapax={d['hapax_weighted_mean_s2']:+.4f}  repeat={d['repeat_weighted_mean_s2']:+.4f}  adv={d['hapax_advantage']:+.4f}  (n={d['n_poems']})")

    print(f"\n=== HAPAX RATIO vs POEM MEAN S2: Pearson r = {pearson_r:.4f} ===")

    print("\n=== TOP 10 POEMS BY HAPAX ADVANTAGE ===")
    for p in poems_with_advantage[:10]:
        print(f"  [{p['era']}] {p['author']}: {p['title']}")
        print(f"    hapax S2={p['hapax_mean_s2']:+.4f}, repeat S2={p['repeat_mean_s2']:+.4f}, adv={p['advantage']:+.4f}, ratio={p['hapax_ratio']:.2f}")


if __name__ == "__main__":
    main()
