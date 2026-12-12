"""
Era-Dependent Vocabulary: Which words have stable vs. variable S2 across literary eras?

A word like "love" might have consistent S2 (always expected in poetry) across all eras.
A word like "electric" might be low-S2 in modernist poems but high-S2 in Victorian poems.

This experiment identifies:
1. Universal S2 anchors: words with LOW variance across eras (always expected or always surprising)
2. Era-shifting words: words with HIGH variance across eras (radically different roles in different periods)
3. The "ascent" and "descent" trajectories: words becoming MORE or LESS expected over literary time

Data: results/corpus_results.json
Output: results/era_vocabulary_variance.json
"""

import json
import sys
import re
from collections import defaultdict

# Load data
print("Loading corpus results...", file=sys.stderr)
with open("results/corpus_results.json") as f:
    data = json.load(f)

print(f"Loaded {len(data)} poems", file=sys.stderr)

# Era ordering for temporal analysis (approximate chronological order)
ERA_ORDER = [
    "ancient", "biblical", "old_english", "classical_chinese", "japanese_classical",
    "persian", "early_modern", "metaphysical", "18th_century", "romantic",
    "victorian", "19th_century", "harlem_renaissance", "modernist", "imagist",
    "objectivist", "surrealist", "mid_century", "confessional", "beat",
    "new_york_school", "black_arts", "postcolonial", "language", "contemporary",
    "social_media_poetry"
]

# Collect S2 values per (word, era)
word_era_s2 = defaultdict(lambda: defaultdict(list))
era_poem_counts = defaultdict(int)

for poem in data:
    era = poem["metadata"].get("era", "unknown")
    if not era or era == "unknown":
        continue
    era_poem_counts[era] += 1

    for tok in poem.get("tokens", []):
        # Skip stanza-break artifacts and punctuation
        if tok.get("p_newline", 0) >= 0.9:
            continue
        token_text = tok["token"].strip().lower()
        # Only alpha tokens of length 3+
        if not re.match(r'^[a-z]{3,}$', token_text):
            continue
        s2 = tok["s2"]
        word_era_s2[token_text][era].append(s2)

print(f"Collected S2 for {len(word_era_s2)} unique words", file=sys.stderr)

# Compute per-word, per-era mean S2
# Require a word to appear in at least N_MIN era-tokens per era
N_MIN = 3  # at least 3 occurrences in an era to count
N_ERAS_MIN = 4  # appear in at least 4 eras to analyze

word_era_means = {}
for word, era_dict in word_era_s2.items():
    era_means = {}
    for era, vals in era_dict.items():
        if len(vals) >= N_MIN:
            era_means[era] = sum(vals) / len(vals)
    if len(era_means) >= N_ERAS_MIN:
        word_era_means[word] = era_means

print(f"Words meeting criteria (≥{N_ERAS_MIN} eras, ≥{N_MIN} tokens/era): {len(word_era_means)}", file=sys.stderr)

# Compute variance across eras for each word
import statistics

word_stats = {}
for word, era_means in word_era_means.items():
    vals = list(era_means.values())
    mean_s2 = statistics.mean(vals)
    std_s2 = statistics.stdev(vals) if len(vals) > 1 else 0
    min_s2 = min(vals)
    max_s2 = max(vals)
    range_s2 = max_s2 - min_s2
    n_eras = len(vals)

    word_stats[word] = {
        "mean_s2": round(mean_s2, 4),
        "std_s2": round(std_s2, 4),
        "range_s2": round(range_s2, 4),
        "min_s2": round(min_s2, 4),
        "max_s2": round(max_s2, 4),
        "n_eras": n_eras,
        "era_means": {era: round(v, 4) for era, v in era_means.items()}
    }

# Sort by variance (most era-dependent)
sorted_by_variance = sorted(word_stats.items(), key=lambda x: x[1]["std_s2"], reverse=True)
sorted_by_stability = sorted(word_stats.items(), key=lambda x: x[1]["std_s2"])

# Most stable words (low variance across eras)
# Split into "universally cheap" (low mean S2) and "universally expensive" (high mean S2)
stable_words = [(w, s) for w, s in sorted_by_stability[:200]]
universally_cheap = sorted([(w, s) for w, s in stable_words if s["mean_s2"] < -0.3],
                           key=lambda x: x[1]["mean_s2"])[:20]
universally_expensive = sorted([(w, s) for w, s in stable_words if s["mean_s2"] > 0.5],
                                key=lambda x: x[1]["mean_s2"], reverse=True)[:20]

# Most era-variable words
era_shifters = sorted_by_variance[:50]

# Temporal trajectory: words that shift from low to high S2 (or high to low) over time
# Use chronological era ordering
def era_to_rank(era):
    try:
        return ERA_ORDER.index(era)
    except ValueError:
        return len(ERA_ORDER)

# For words with temporal data, compute slope (early eras vs late eras)
era_trajectories = []
for word, stats in word_era_means.items():
    ordered = [(era_to_rank(era), s2) for era, s2 in stats.items()]
    ordered.sort(key=lambda x: x[0])
    # Need at least 3 chronologically ordered eras to compute trajectory
    if len(ordered) < 3:
        continue
    # Simple slope: mean of late-half S2 minus mean of early-half S2
    mid = len(ordered) // 2
    early_mean = sum(s2 for _, s2 in ordered[:mid]) / mid
    late_mean = sum(s2 for _, s2 in ordered[mid:]) / (len(ordered) - mid)
    slope = late_mean - early_mean
    era_trajectories.append({
        "word": word,
        "slope": round(slope, 4),
        "early_mean": round(early_mean, 4),
        "late_mean": round(late_mean, 4),
        "n_eras": len(ordered),
        "overall_mean": word_stats[word]["mean_s2"],
        "std_s2": word_stats[word]["std_s2"]
    })

# Ascending words (becoming more surprising in modern poetry)
ascending = sorted([t for t in era_trajectories if t["slope"] > 0.5],
                   key=lambda x: x["slope"], reverse=True)[:20]

# Descending words (becoming less surprising / more expected in modern poetry)
descending = sorted([t for t in era_trajectories if t["slope"] < -0.5],
                    key=lambda x: x["slope"])[:20]

# Compile results
results = {
    "summary": {
        "total_unique_words": len(word_era_s2),
        "words_with_sufficient_coverage": len(word_era_means),
        "era_poem_counts": dict(era_poem_counts),
        "criteria": f"≥{N_MIN} tokens/era, ≥{N_ERAS_MIN} eras"
    },
    "most_era_variable": [
        {"word": w, **s} for w, s in era_shifters
    ],
    "universally_cheap": [
        {"word": w, **s} for w, s in universally_cheap
    ],
    "universally_expensive": [
        {"word": w, **s} for w, s in universally_expensive
    ],
    "ascending_words": ascending,
    "descending_words": descending,
    "all_word_stats": {w: s for w, s in sorted_by_variance[:500]}
}

# Save
with open("results/era_vocabulary_variance.json", "w") as f:
    json.dump(results, f, indent=2)

print("Saved to results/era_vocabulary_variance.json", file=sys.stderr)

# Print summary
print("\n=== TOP ERA-VARIABLE WORDS ===")
print(f"{'Word':<20} {'Std S2':>8} {'Range':>8} {'Mean S2':>8} {'N eras':>7}")
print("-" * 55)
for w, s in era_shifters[:25]:
    print(f"{w:<20} {s['std_s2']:>8.3f} {s['range_s2']:>8.3f} {s['mean_s2']:>8.3f} {s['n_eras']:>7}")

print("\n=== UNIVERSALLY CHEAP WORDS (consistent low S2 across eras) ===")
print(f"{'Word':<20} {'Mean S2':>8} {'Std S2':>8} {'N eras':>7}")
print("-" * 47)
for w, s in universally_cheap[:15]:
    print(f"{w:<20} {s['mean_s2']:>8.3f} {s['std_s2']:>8.3f} {s['n_eras']:>7}")

print("\n=== UNIVERSALLY EXPENSIVE WORDS (consistent high S2 across eras) ===")
print(f"{'Word':<20} {'Mean S2':>8} {'Std S2':>8} {'N eras':>7}")
print("-" * 47)
for w, s in universally_expensive[:15]:
    print(f"{w:<20} {s['mean_s2']:>8.3f} {s['std_s2']:>8.3f} {s['n_eras']:>7}")

print("\n=== ASCENDING WORDS (becoming more surprising in modern poetry) ===")
print(f"{'Word':<20} {'Slope':>8} {'Early':>8} {'Late':>8}")
print("-" * 47)
for t in ascending[:15]:
    print(f"{t['word']:<20} {t['slope']:>8.3f} {t['early_mean']:>8.3f} {t['late_mean']:>8.3f}")

print("\n=== DESCENDING WORDS (becoming less surprising / more expected) ===")
print(f"{'Word':<20} {'Slope':>8} {'Early':>8} {'Late':>8}")
print("-" * 47)
for t in descending[:15]:
    print(f"{t['word']:<20} {t['slope']:>8.3f} {t['early_mean']:>8.3f} {t['late_mean']:>8.3f}")
