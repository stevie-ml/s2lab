"""
Color Vocabulary S₂ Analysis
=============================
Do color words function as surprises or fulfillments in poetry?
Are common colors (red, blue) vs. rare/poetic colors (azure, vermilion)
treated differently by the language model — and do they fall
at different positions in the S₂ distribution?

Questions:
1. What is the mean S₂ of color tokens vs. all tokens?
2. Do rare/archaic colors have higher S₂ than common ones?
3. What does GPT-2 expect when poets write a color word?
   (The 'unsaid' — what category of word was suppressed?)
4. Per-era: which eras use colors as deviations vs. fulfillments?
"""

import json
import sys
import os
import re

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

RESULTS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "results", "corpus_results.json")
OUT_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "results", "color_vocabulary_s2.json")

# ── Color lexicon ──────────────────────────────────────────────────────────────
# Split into tiers: common, elevated, archaic/rare
COMMON_COLORS = {
    "red", "blue", "green", "yellow", "white", "black", "brown", "pink",
    "orange", "gray", "grey", "purple", "violet",
    # common compounds
    "dark", "pale", "light", "bright", "deep",
}

ELEVATED_COLORS = {
    "gold", "golden", "silver", "silvery", "crimson", "scarlet",
    "ivory", "ebony", "amber", "rose", "rosy", "russet", "tawny",
    "azure", "sapphire", "emerald", "jade", "coral", "lavender",
    "lilac", "maroon", "magenta", "turquoise", "indigo", "cobalt",
    "tan", "beige",
}

ARCHAIC_RARE_COLORS = {
    "vermilion", "vermillion", "cerulean", "ochre", "ocher", "sienna",
    "umber", "sable", "argent", "purpure", "puce", "fallow", "dun",
    "fulvous", "luteous", "aureate", "carmine", "nacre", "nacrous",
    "chalcedony", "cerise", "chartreuse", "mauve", "pewter",
    "blond", "blonde", "flaxen", "auburn",
}

ALL_COLORS = COMMON_COLORS | ELEVATED_COLORS | ARCHAIC_RARE_COLORS

def normalize(token):
    """Lowercase and strip leading space."""
    return token.lower().strip()

def classify_color(token):
    t = normalize(token)
    if t in COMMON_COLORS:
        return "common"
    if t in ELEVATED_COLORS:
        return "elevated"
    if t in ARCHAIC_RARE_COLORS:
        return "archaic"
    return None

def main():
    with open(RESULTS_PATH) as f:
        corpus = json.load(f)

    color_tokens = []          # all individual color-token observations
    era_color_stats = {}       # era -> list of s2 values
    author_color_stats = {}    # author -> list of s2 values
    tier_stats = {             # tier -> list of s2 values
        "common": [],
        "elevated": [],
        "archaic": [],
    }
    # For each color, collect all S2 observations
    per_color_s2 = {}

    poems_with_colors = 0
    total_poems = 0

    for poem in corpus:
        total_poems += 1
        meta = poem.get("metadata", {})
        era = meta.get("era", "unknown")
        author = meta.get("author", "Unknown")
        title = meta.get("title", "")
        tokens = poem.get("tokens", [])

        poem_colors_found = False

        for tok in tokens:
            raw_token = tok.get("token", "")
            s2 = tok.get("s2", 0)
            surprisal = tok.get("surprisal", 0)
            entropy = tok.get("entropy", 0)
            prob = tok.get("prob", 0)
            rank = tok.get("rank", 999)
            alternatives = tok.get("alternatives", [])
            p_newline = tok.get("p_newline", 0)

            tier = classify_color(raw_token)
            if tier is None:
                continue

            # Skip likely stanza-break artifacts
            if p_newline > 0.9:
                continue

            norm = normalize(raw_token)
            poem_colors_found = True

            # Top alternative (what GPT-2 expected instead)
            top_alt = alternatives[0]["token"].strip() if alternatives else ""
            top_alt_prob = alternatives[0]["prob"] if alternatives else 0

            obs = {
                "token": norm,
                "tier": tier,
                "s2": s2,
                "surprisal": surprisal,
                "entropy": entropy,
                "prob": prob,
                "rank": rank,
                "top_alt": top_alt,
                "top_alt_prob": top_alt_prob,
                "era": era,
                "author": author,
                "title": title,
            }

            color_tokens.append(obs)
            tier_stats[tier].append(s2)

            era_color_stats.setdefault(era, []).append(s2)
            author_color_stats.setdefault(author, []).append(s2)
            per_color_s2.setdefault(norm, []).append(s2)

        if poem_colors_found:
            poems_with_colors += 1

    # ── Aggregate tier statistics ──────────────────────────────────────────────
    def stats(vals):
        if not vals:
            return {"n": 0, "mean": None, "pct_positive": None, "max": None}
        n = len(vals)
        return {
            "n": n,
            "mean": round(sum(vals) / n, 3),
            "pct_positive": round(sum(1 for v in vals if v > 0) / n * 100, 1),
            "max": round(max(vals), 2),
            "min": round(min(vals), 2),
        }

    tier_summary = {tier: stats(vals) for tier, vals in tier_stats.items()}

    # Baseline: overall corpus S2
    all_s2 = []
    for poem in corpus:
        for tok in poem.get("tokens", []):
            if tok.get("p_newline", 0) < 0.9:
                all_s2.append(tok["s2"])
    baseline = stats(all_s2)

    # ── Top color words by mean S2 ─────────────────────────────────────────────
    color_summary = []
    for color, vals in per_color_s2.items():
        if len(vals) >= 3:
            color_summary.append({
                "color": color,
                **stats(vals),
            })
    color_summary.sort(key=lambda x: x["mean"] or -999, reverse=True)

    # ── Era summary ───────────────────────────────────────────────────────────
    era_summary = {era: stats(vals) for era, vals in era_color_stats.items()}
    era_summary_sorted = sorted(
        [(era, v) for era, v in era_summary.items() if v["n"] >= 3],
        key=lambda x: x[1]["mean"] or -999,
        reverse=True
    )

    # ── Author summary ────────────────────────────────────────────────────────
    author_summary = {author: stats(vals) for author, vals in author_color_stats.items()}
    author_sorted = sorted(
        [(a, v) for a, v in author_summary.items() if v["n"] >= 3],
        key=lambda x: x[1]["mean"] or -999,
        reverse=True
    )

    # ── Top surprising color tokens (highest S2) ───────────────────────────────
    top_surprises = sorted(
        [t for t in color_tokens if t["s2"] > 0],
        key=lambda x: x["s2"],
        reverse=True
    )[:20]

    # ── What categories does GPT-2 predict when a color appears? ─────────────
    # Collect the top alternatives at color-token positions
    alt_distribution = {}
    for tok in color_tokens:
        alt = tok["top_alt"].strip().lower()
        if alt:
            alt_distribution[alt] = alt_distribution.get(alt, 0) + 1
    top_alternatives = sorted(alt_distribution.items(), key=lambda x: x[1], reverse=True)[:20]

    result = {
        "total_poems": total_poems,
        "poems_with_colors": poems_with_colors,
        "total_color_tokens": len(color_tokens),
        "baseline_s2": baseline,
        "tier_summary": tier_summary,
        "top_color_words": color_summary[:30],
        "era_summary": {e: v for e, v in era_summary_sorted},
        "author_summary": {a: v for a, v in author_sorted[:20]},
        "top_surprise_moments": [
            {k: v for k, v in t.items()}
            for t in top_surprises
        ],
        "top_alternatives_at_color_positions": [
            {"token": a, "count": c} for a, c in top_alternatives
        ],
    }

    with open(OUT_PATH, "w") as f:
        json.dump(result, f, indent=2)

    print(f"Color vocabulary analysis complete.")
    print(f"Poems analyzed: {total_poems}, with colors: {poems_with_colors}")
    print(f"Color tokens found: {len(color_tokens)}")
    print(f"\nBaseline mean S2: {baseline['mean']}")
    print(f"\nTier S2 means:")
    for tier, s in tier_summary.items():
        print(f"  {tier:12s}: {s['mean']} (n={s['n']}, {s['pct_positive']}% positive)")
    print(f"\nTop color words by mean S2:")
    for c in color_summary[:10]:
        print(f"  {c['color']:15s}: {c['mean']} (n={c['n']})")

if __name__ == "__main__":
    main()
