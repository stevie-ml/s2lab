"""
Dead Zone Era Trajectory: How does the poetic canon absorbed by GPT-2
manifest differently across literary eras?

Builds on word_s2_stability.py's three-tier model (Dead Zone / Contested / Live Zone).
For each literary era, computes the fraction of content tokens falling in each zone
and identifies the distinctive Dead Zone and Live Zone vocabulary per era.

Hypothesis (from word_s2_stability.md):
  - Victorian/Romantic poetry: highest Dead Zone density (they created the canonical vocabulary)
  - Modernist/Imagist: highest Live Zone density (Williams, Moore, Pound defamiliarize)
  - Contemporary: intermediate (mixed strategies)
"""

import json
from collections import defaultdict
import statistics

CORPUS_PATH = "results/corpus_results.json"
STABILITY_PATH = "results/word_s2_stability.json"
OUTPUT_PATH = "results/dead_zone_era_trajectory.json"

# Function words to exclude from zone analysis (they're Dead Zone for grammatical reasons)
FUNCTION_WORDS = {
    "the", "of", "and", "to", "in", "is", "it", "that", "was", "for",
    "on", "are", "as", "with", "his", "her", "they", "at", "be", "by",
    "not", "this", "but", "from", "or", "an", "which", "one", "had",
    "all", "were", "we", "when", "your", "can", "said", "there", "each",
    "she", "he", "my", "their", "its", "so", "if", "about", "who",
    "has", "than", "would", "will", "been", "have", "do", "what", "no",
    "you", "more", "into", "time", "could", "these", "two", "may", "then",
    "our", "some", "other", "him", "them", "am", "did", "how", "now",
    "also", "any", "both", "here", "just", "like", "own", "same", "too",
    "very", "well", "way", "even", "back", "after", "before", "again",
    "up", "out", "down", "off", "over", "under", "still",
}

# Load word stability data
with open(STABILITY_PATH) as f:
    stability = json.load(f)

all_words = stability["all_words"]

# Build zone sets (content words only, min 5 poems)
DEAD_THRESHOLD = -1.5
LIVE_THRESHOLD = 3.0

dead_zone_words = set()
live_zone_words = set()
for word, stats in all_words.items():
    if word in FUNCTION_WORDS:
        continue
    if stats["n_poems"] < 5:
        continue
    if stats["mean_s2"] <= DEAD_THRESHOLD:
        dead_zone_words.add(word)
    elif stats["mean_s2"] >= LIVE_THRESHOLD:
        live_zone_words.add(word)

print(f"Content Dead Zone words: {len(dead_zone_words)}")
print(f"Content Live Zone words: {len(live_zone_words)}")
print(f"Sample Dead: {sorted(dead_zone_words, key=lambda w: all_words[w]['mean_s2'])[:15]}")
print(f"Sample Live: {sorted(live_zone_words, key=lambda w: -all_words[w]['mean_s2'])[:15]}")

# Load corpus
with open(CORPUS_PATH) as f:
    data = json.load(f)

# Per-era accumulators
era_stats = defaultdict(lambda: {
    "poems": 0,
    "total_content_tokens": 0,
    "dead_tokens": 0,
    "live_tokens": 0,
    "dead_word_counts": defaultdict(int),
    "live_word_counts": defaultdict(int),
    "s2_values": [],
    "authors": set(),
})

# ERA normalization: group fine-grained eras into broad periods
ERA_MAP = {
    "ancient": "Pre-Modern",
    "renaissance": "Pre-Modern",
    "baroque": "Pre-Modern",
    "neoclassical": "Pre-Modern",
    "romantic": "Romantic",
    "victorian": "Victorian",
    "19th_century": "Victorian",
    "pre_raphaelite": "Victorian",
    "modernist": "Modernist",
    "imagist": "Modernist",
    "objectivist": "Modernist",
    "new_york_school": "Modernist",
    "language_poetry": "Modernist",
    "harlem_renaissance": "Harlem Renaissance",
    "mid_century": "Mid-Century",
    "confessional": "Mid-Century",
    "deep_image": "Mid-Century",
    "beat": "Mid-Century",
    "black_arts": "Mid-Century",
    "postmodern": "Contemporary",
    "contemporary": "Contemporary",
    "postcolonial": "Contemporary",
    "protest_political": "Contemporary",
    "social_media_poetry": "Contemporary",
    "instagram_poetry": "Contemporary",
    # Keep fixed forms under their era if possible, otherwise leave as-is
    "haiku": "Fixed Form",
    "sonnet": "Fixed Form",
    "ballad": "Fixed Form",
    "villanelle": "Fixed Form",
    "ghazal": "Fixed Form",
    "elegy": "Fixed Form",
    "fixed_form": "Fixed Form",
    "clerihew": "Fixed Form",
    "double_dactyl": "Fixed Form",
    "rondeau": "Fixed Form",
    "limerick": "Fixed Form",
    "nonsense": "Fixed Form",
    "parody": "Fixed Form",
    "parody_original": "Fixed Form",
    "concrete": "Experimental",
    "procedural": "Experimental",
    "found_poetry": "Experimental",
    "german_symbolist": "Non-English",
    "german_expressionist": "Non-English",
    "german_modernist": "Non-English",
    "persian": "Non-English",
    "korean_modernist": "Non-English",
    "japanese": "Non-English",
    "french_symbolist": "Non-English",
}

for poem in data:
    meta = poem.get("metadata", {})
    raw_era = meta.get("era", "unknown").lower().strip()
    era = ERA_MAP.get(raw_era, raw_era)
    author = meta.get("author", "unknown")

    es = era_stats[era]
    es["poems"] += 1
    es["authors"].add(author)

    for tok in poem.get("tokens", []):
        p_newline = tok.get("p_newline", 0)
        if p_newline is not None and p_newline > 0.9:
            continue

        s2 = tok.get("s2")
        token_text = tok.get("token", "")
        clean = token_text.strip().lower().strip(".,;:!?\"'()[]{}—-")
        if not clean or len(clean) < 2 or clean in FUNCTION_WORDS:
            continue

        if s2 is not None:
            es["total_content_tokens"] += 1
            es["s2_values"].append(s2)

            if clean in dead_zone_words:
                es["dead_tokens"] += 1
                es["dead_word_counts"][clean] += 1
            elif clean in live_zone_words:
                es["live_tokens"] += 1
                es["live_word_counts"][clean] += 1

# Compute ratios and summaries
results = {}

# ERA sort order for display
ERA_ORDER = [
    "Pre-Modern", "Romantic", "Victorian", "Harlem Renaissance",
    "Modernist", "Mid-Century", "Contemporary", "Experimental",
    "Fixed Form", "Non-English",
]

print("\n=== DEAD ZONE ERA TRAJECTORY ===")
print(f"{'Era':<22} {'Poems':>6} {'DZ%':>6} {'LZ%':>6} {'LZ/DZ':>7} {'AvgS2':>7} | Top Dead Zone words")
print("-" * 100)

for era in ERA_ORDER:
    es = era_stats.get(era)
    if not es or es["total_content_tokens"] < 100:
        continue

    n = es["total_content_tokens"]
    dead_pct = es["dead_tokens"] / n * 100
    live_pct = es["live_tokens"] / n * 100
    ratio = live_pct / dead_pct if dead_pct > 0 else float("inf")
    avg_s2 = statistics.mean(es["s2_values"]) if es["s2_values"] else 0

    # Top dead zone words for this era
    top_dead = sorted(es["dead_word_counts"].items(), key=lambda x: -x[1])[:5]
    top_live = sorted(es["live_word_counts"].items(), key=lambda x: -x[1])[:5]

    top_dead_str = ", ".join(f"{w}({c})" for w, c in top_dead)

    print(f"{era:<22} {es['poems']:>6} {dead_pct:>5.1f}% {live_pct:>5.1f}% {ratio:>7.2f} {avg_s2:>7.3f} | {top_dead_str}")

    results[era] = {
        "poems": es["poems"],
        "total_content_tokens": n,
        "dead_pct": round(dead_pct, 3),
        "live_pct": round(live_pct, 3),
        "live_to_dead_ratio": round(ratio, 3),
        "avg_s2": round(avg_s2, 3),
        "top_dead_words": dict(top_dead),
        "top_live_words": dict(top_live),
        "authors": sorted(es["authors"]),
    }

# Also produce per-era top-5 Dead Zone and Live Zone words with their S2
print("\n=== TOP DEAD ZONE WORDS PER ERA ===")
for era in ERA_ORDER:
    if era not in results:
        continue
    top_dead = list(results[era]["top_dead_words"].items())[:5]
    top_live = list(results[era]["top_live_words"].items())[:5]
    print(f"\n{era}:")
    print(f"  DEAD: {', '.join(f'{w}({c})' for w, c in top_dead)}")
    print(f"  LIVE: {', '.join(f'{w}({c})' for w, c in top_live)}")

# Cross-era comparison: which content words are UNIQUELY dead in one era?
# (high dead-word count relative to other eras)
print("\n=== ERA-DISTINCTIVE DEAD ZONE WORDS ===")
word_era_counts = defaultdict(lambda: defaultdict(int))
for era in ERA_ORDER:
    es = era_stats.get(era)
    if not es:
        continue
    for w, c in es["dead_word_counts"].items():
        word_era_counts[w][era] += c

for era in ERA_ORDER:
    if era not in results:
        continue
    # Find words that appear proportionally MORE in this era's dead zone vs others
    era_total = sum(era_stats[era]["dead_word_counts"].values()) if era in era_stats else 1
    distinctive = []
    for w in era_stats[era]["dead_word_counts"]:
        era_count = era_stats[era]["dead_word_counts"][w]
        total_count = sum(word_era_counts[w].values())
        era_share = era_count / max(total_count, 1)
        era_proportion = era_count / max(era_total, 1)
        # distinctiveness = era_share * frequency
        if era_share > 0.4 and era_proportion > 0.005:
            distinctive.append((w, era_share, era_count))
    distinctive.sort(key=lambda x: -x[1] * x[2])
    if distinctive:
        print(f"{era}: {', '.join(f'{w}({c}, {s:.0%})' for w, s, c in distinctive[:6])}")

# Save results
output = {
    "dead_zone_words": sorted(dead_zone_words),
    "live_zone_words": sorted(live_zone_words),
    "era_stats": results,
    "meta": {
        "dead_threshold": DEAD_THRESHOLD,
        "live_threshold": LIVE_THRESHOLD,
        "corpus_size": len(data),
        "analysis_date": "2026-12-04",
    }
}
with open(OUTPUT_PATH, "w") as f:
    json.dump(output, f, indent=2)
print(f"\nSaved to {OUTPUT_PATH}")
