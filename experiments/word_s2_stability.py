"""
Word-level S2 stability: which words are consistently surprising vs consistently expected?

For each word type with >=5 appearances across different poems, compute:
- mean S2 across appearances
- std S2 (stability: low std = consistent, high std = context-dependent)
- fraction of appearances that are +S2

This creates a "lexical S2 profile" distinct from previous work which focused on poem-level volatility.
"""

import json
import re
from collections import defaultdict
import statistics

with open("results/corpus_results.json") as f:
    data = json.load(f)

# collect per-word S2 values: word_text -> list of (s2, poem_id)
word_appearances = defaultdict(list)
word_poem_ids = defaultdict(set)

for poem_idx, poem in enumerate(data):
    meta = poem.get("metadata", {})
    era = meta.get("era", "unknown")
    author = meta.get("author", "unknown")
    poem_id = poem_idx

    for tok in poem.get("tokens", []):
        s2 = tok.get("s2")
        p_newline = tok.get("p_newline", 0)
        token_text = tok.get("token", "")

        # skip artifact tokens (stanza breaks)
        if p_newline is not None and p_newline > 0.9:
            continue
        # skip empty or pure whitespace
        clean = token_text.strip()
        if not clean:
            continue
        # normalize: lowercase, strip leading/trailing punctuation
        word = clean.lower().strip(".,;:!?\"'()[]{}—-")
        if not word or len(word) < 2:
            continue

        if s2 is not None:
            word_appearances[word].append(s2)
            word_poem_ids[word].add(poem_id)

# filter to words appearing in at least 5 different poems
min_poems = 5
stable_words = {w: vals for w, vals in word_appearances.items()
                if len(word_poem_ids[w]) >= min_poems}

print(f"Total unique word types: {len(word_appearances)}")
print(f"Word types in >= {min_poems} poems: {len(stable_words)}")

# compute stats per word
word_stats = {}
for word, vals in stable_words.items():
    n = len(vals)
    mean_s2 = statistics.mean(vals)
    std_s2 = statistics.stdev(vals) if n >= 2 else 0
    pos_frac = sum(1 for v in vals if v > 0) / n
    word_stats[word] = {
        "n": n,
        "n_poems": len(word_poem_ids[word]),
        "mean_s2": round(mean_s2, 3),
        "std_s2": round(std_s2, 3),
        "pos_frac": round(pos_frac, 3),
        "max_s2": round(max(vals), 3),
        "min_s2": round(min(vals), 3),
    }

# -- Most stable HIGH-S2 words (consistently surprising, low std) --
print("\n=== MOST STABLE HIGH-S2 WORDS (consistent surprise, low volatility) ===")
print("(mean_s2 > 1.5, std_s2 < 3.0, n_poems >= 5)")
high_stable = [(w, s) for w, s in word_stats.items()
               if s["mean_s2"] > 1.5 and s["std_s2"] < 3.0]
high_stable.sort(key=lambda x: -x[1]["mean_s2"])
print(f"{'Word':<20} {'n':>5} {'n_poems':>8} {'mean_s2':>9} {'std_s2':>8} {'pos%':>7}")
for w, s in high_stable[:25]:
    print(f"{w:<20} {s['n']:>5} {s['n_poems']:>8} {s['mean_s2']:>9.3f} {s['std_s2']:>8.3f} {s['pos_frac']*100:>6.1f}%")

# -- Most stable LOW-S2 words (consistently expected, low std) --
print("\n=== MOST STABLE LOW-S2 WORDS (consistent conformity, low volatility) ===")
print("(mean_s2 < -2.0, std_s2 < 3.0, n_poems >= 5)")
low_stable = [(w, s) for w, s in word_stats.items()
              if s["mean_s2"] < -2.0 and s["std_s2"] < 3.0]
low_stable.sort(key=lambda x: x[1]["mean_s2"])
print(f"{'Word':<20} {'n':>5} {'n_poems':>8} {'mean_s2':>9} {'std_s2':>8} {'pos%':>7}")
for w, s in low_stable[:25]:
    print(f"{w:<20} {s['n']:>5} {s['n_poems']:>8} {s['mean_s2']:>9.3f} {s['std_s2']:>8.3f} {s['pos_frac']*100:>6.1f}%")

# -- Most context-DEPENDENT words (high std, meaningful mean) --
print("\n=== MOST CONTEXT-DEPENDENT WORDS (high S2 volatility) ===")
print("(std_s2 > 5.0, n_poems >= 10, |mean_s2| > 0)")
volatile = [(w, s) for w, s in word_stats.items()
            if s["std_s2"] > 5.0 and s["n_poems"] >= 10]
volatile.sort(key=lambda x: -x[1]["std_s2"])
print(f"{'Word':<20} {'n':>5} {'n_poems':>8} {'mean_s2':>9} {'std_s2':>8} {'pos%':>7}")
for w, s in volatile[:25]:
    print(f"{w:<20} {s['n']:>5} {s['n_poems']:>8} {s['mean_s2']:>9.3f} {s['std_s2']:>8.3f} {s['pos_frac']*100:>6.1f}%")

# -- Global summary statistics --
all_means = [s["mean_s2"] for s in word_stats.values()]
all_stds = [s["std_s2"] for s in word_stats.values()]
print(f"\n=== DISTRIBUTION SUMMARY ===")
print(f"Mean of word mean_s2: {statistics.mean(all_means):.3f}")
print(f"Std of word mean_s2: {statistics.stdev(all_means):.3f}")
print(f"Mean of word std_s2: {statistics.mean(all_stds):.3f}")
print(f"Std of word std_s2: {statistics.stdev(all_stds):.3f}")

# -- S2 stability by POS-category (heuristic: common function words vs assumed content) --
function_words = {"the", "of", "and", "to", "in", "is", "it", "that", "was", "for",
                  "on", "are", "as", "with", "his", "her", "they", "at", "be", "by",
                  "not", "this", "but", "from", "or", "an", "which", "one", "had",
                  "all", "were", "we", "when", "your", "can", "said", "there", "each",
                  "she", "he", "my", "their", "its", "so", "if", "about", "who",
                  "has", "than", "would", "will", "been", "have", "do", "what", "no",
                  "you", "more", "into", "time", "could", "these", "two", "may", "then",
                  "our", "its", "some", "other", "him", "them"}

func_stats = [(w, s) for w, s in word_stats.items() if w in function_words]
content_stats = [(w, s) for w, s in word_stats.items() if w not in function_words and s["n_poems"] >= 5]

if func_stats:
    func_means = [s["mean_s2"] for _, s in func_stats]
    func_stds = [s["std_s2"] for _, s in func_stats]
    print(f"\n=== FUNCTION WORDS (n={len(func_stats)}) ===")
    print(f"  Mean S2: {statistics.mean(func_means):.3f}")
    print(f"  Mean std: {statistics.mean(func_stds):.3f}")

if content_stats:
    content_means = [s["mean_s2"] for _, s in content_stats]
    content_stds = [s["std_s2"] for _, s in content_stats]
    print(f"\n=== CONTENT WORDS (n={len(content_stats)}) ===")
    print(f"  Mean S2: {statistics.mean(content_means):.3f}")
    print(f"  Mean std: {statistics.mean(content_stds):.3f}")

# Save results
output = {
    "summary": {
        "total_word_types": len(word_appearances),
        "word_types_in_5plus_poems": len(stable_words),
        "mean_word_mean_s2": round(statistics.mean(all_means), 3),
        "mean_word_std_s2": round(statistics.mean(all_stds), 3),
        "function_word_mean_s2": round(statistics.mean([s["mean_s2"] for _, s in func_stats]), 3) if func_stats else None,
        "content_word_mean_s2": round(statistics.mean([s["mean_s2"] for _, s in content_stats]), 3) if content_stats else None,
    },
    "stable_high_s2": [{"word": w, **s} for w, s in high_stable[:40]],
    "stable_low_s2": [{"word": w, **s} for w, s in low_stable[:40]],
    "volatile_words": [{"word": w, **s} for w, s in volatile[:40]],
    "all_words": {w: s for w, s in word_stats.items()},
}

with open("results/word_s2_stability.json", "w") as f:
    json.dump(output, f, indent=2)

print("\nSaved: results/word_s2_stability.json")
