"""
Dead Zone Analysis: Identifying tokens that are systematically never S2-positive in poetry.

The question: are there tokens that poets consistently write in a predictable way?
We call these "transparent" tokens - they carry no distinctive deviation from GPT-2's expectations.

Methodology:
- For each token type, compute fraction of occurrences with S2 > 0
- "Dead zone": tokens that are NEVER or almost never S2-positive (< 5% of occurrences)
- "Live zone": tokens that are ALMOST ALWAYS S2-positive (> 80% of occurrences)
- Cross with POS to find content words in dead zone (surprising!) and function words in live zone
- Compare dead/live zone token distributions across eras and poets
"""
import json
from collections import defaultdict
import re

# Load corpus
with open('results/corpus_results.json') as f:
    corpus = json.load(f)

# Gather all token occurrences
# token_string -> list of s2 values, with metadata
token_stats = defaultdict(lambda: {'s2_values': [], 'poems': [], 'eras': [], 'positions': []})

for poem in corpus:
    meta = poem['metadata']
    era = meta.get('era', 'unknown')
    title = meta.get('title', 'Unknown')

    for tok in poem['tokens']:
        t = tok['token']
        s2 = tok['s2']
        # Normalize token: strip leading space, lowercase for grouping
        t_norm = t.strip().lower()
        if not t_norm:
            continue
        # Exclude newline tokens
        if t_norm in ['\n', '\\n', '']:
            continue
        token_stats[t_norm]['s2_values'].append(s2)
        token_stats[t_norm]['poems'].append(title)
        token_stats[t_norm]['eras'].append(era)
        token_stats[t_norm]['positions'].append(tok['position'])

# Filter to tokens appearing at least 10 times for statistical reliability
min_occurrences = 10
filtered = {t: v for t, v in token_stats.items() if len(v['s2_values']) >= min_occurrences}

print(f"Total unique token types: {len(token_stats)}")
print(f"Token types with >= {min_occurrences} occurrences: {len(filtered)}")

# Compute stats for each token
token_analysis = {}
for t, v in filtered.items():
    s2_vals = v['s2_values']
    n = len(s2_vals)
    pos_ratio = sum(1 for s in s2_vals if s > 0) / n
    avg_s2 = sum(s2_vals) / n
    max_s2 = max(s2_vals)
    min_s2 = min(s2_vals)
    n_poems = len(set(v['poems']))

    token_analysis[t] = {
        'n': n,
        'n_poems': n_poems,
        'pos_ratio': pos_ratio,
        'avg_s2': avg_s2,
        'max_s2': max_s2,
        'min_s2': min_s2,
        'eras': list(set(v['eras']))
    }

# Dead zone: pos_ratio < 0.05 (almost never S2-positive)
dead_zone = {t: v for t, v in token_analysis.items() if v['pos_ratio'] < 0.05}
# Near-dead zone: pos_ratio < 0.15
near_dead = {t: v for t, v in token_analysis.items() if v['pos_ratio'] < 0.15}
# Live zone: pos_ratio > 0.80
live_zone = {t: v for t, v in token_analysis.items() if v['pos_ratio'] > 0.80}
# High-surprise zone: avg_s2 > 2.0 and pos_ratio > 0.60
high_surprise = {t: v for t, v in token_analysis.items() if v['avg_s2'] > 2.0 and v['pos_ratio'] > 0.60}

print(f"\nDead zone (pos_ratio < 5%): {len(dead_zone)} tokens")
print(f"Near-dead zone (pos_ratio < 15%): {len(near_dead)} tokens")
print(f"Live zone (pos_ratio > 80%): {len(live_zone)} tokens")
print(f"High-surprise (avg_s2 > 2 AND pos_ratio > 60%): {len(high_surprise)} tokens")

# Classify tokens (simple heuristics)
function_words = {
    'the', 'a', 'an', 'of', 'in', 'to', 'and', 'is', 'are', 'was', 'were',
    'it', 'i', 'my', 'me', 'we', 'you', 'he', 'she', 'they', 'on', 'at',
    'by', 'for', 'with', 'as', 'that', 'this', 'his', 'her', 'their', 'our',
    'from', 'be', 'been', 'have', 'had', 'has', 'do', 'did', 'will', 'would',
    'could', 'should', 'may', 'might', 'not', 'no', 'but', 'or', 'if', 'so',
    'than', 'then', 'when', 'where', 'what', 'who', 'which', 'up', 'out',
    'all', 'more', 'its', 'into', 'am', 'your', 'him', 'them', 'us', 'whom',
    'while', 'yet', 'though', 'although', 'whether', 'because', 'since'
}

punctuation_tokens = set(t for t in token_analysis if re.match(r'^[^\w\s]+$', t))

def classify_token(t):
    if t in function_words:
        return 'function_word'
    if t in punctuation_tokens:
        return 'punctuation'
    if re.match(r'^\d+$', t):
        return 'numeral'
    if len(t) <= 2 and not t.isalpha():
        return 'other_short'
    return 'content_word'

# Content words in dead zone (surprising!)
print("\n=== DEAD ZONE: Content words that are NEVER S2-positive (pos_ratio < 5%) ===")
dead_content = {t: v for t, v in dead_zone.items() if classify_token(t) == 'content_word'}
dead_sorted = sorted(dead_content.items(), key=lambda x: x[1]['n'], reverse=True)
print(f"Content words in dead zone: {len(dead_content)}")
for t, v in dead_sorted[:25]:
    print(f"  '{t}': n={v['n']}, poems={v['n_poems']}, pos_ratio={v['pos_ratio']:.1%}, avg_s2={v['avg_s2']:.2f}")

print("\n=== NEAR-DEAD ZONE: Most common content words (pos_ratio < 15%) ===")
near_dead_content = {t: v for t, v in near_dead.items() if classify_token(t) == 'content_word'}
near_dead_sorted = sorted(near_dead_content.items(), key=lambda x: x[1]['n'], reverse=True)
for t, v in near_dead_sorted[:20]:
    print(f"  '{t}': n={v['n']}, poems={v['n_poems']}, pos_ratio={v['pos_ratio']:.1%}, avg_s2={v['avg_s2']:.2f}")

print("\n=== LIVE ZONE: Tokens that are ALMOST ALWAYS S2-positive (pos_ratio > 80%) ===")
live_sorted = sorted(live_zone.items(), key=lambda x: x[1]['n'], reverse=True)
print(f"Total live zone tokens: {len(live_zone)}")
for t, v in live_sorted[:25]:
    cat = classify_token(t)
    print(f"  '{t}' [{cat}]: n={v['n']}, poems={v['n_poems']}, pos_ratio={v['pos_ratio']:.1%}, avg_s2={v['avg_s2']:.2f}")

print("\n=== HIGHEST AVERAGE S2 (most reliably surprising tokens) ===")
high_avg_sorted = sorted(token_analysis.items(), key=lambda x: x[1]['avg_s2'], reverse=True)
for t, v in high_avg_sorted[:20]:
    if v['n'] >= 10:
        cat = classify_token(t)
        print(f"  '{t}' [{cat}]: n={v['n']}, avg_s2={v['avg_s2']:.2f}, pos_ratio={v['pos_ratio']:.1%}")

print("\n=== DISTRIBUTION OVERVIEW ===")
# Bin by pos_ratio
bins = [(0, 0.05), (0.05, 0.15), (0.15, 0.30), (0.30, 0.50), (0.50, 0.70), (0.70, 0.85), (0.85, 1.01)]
for lo, hi in bins:
    tokens_in_bin = [t for t, v in token_analysis.items() if lo <= v['pos_ratio'] < hi]
    content_in_bin = [t for t in tokens_in_bin if classify_token(t) == 'content_word']
    func_in_bin = [t for t in tokens_in_bin if classify_token(t) == 'function_word']
    print(f"  pos_ratio [{lo:.0%}-{hi:.0%}): {len(tokens_in_bin)} tokens ({len(content_in_bin)} content, {len(func_in_bin)} function)")

# Save results
results = {
    'total_token_types': len(token_stats),
    'filtered_token_types': len(filtered),
    'dead_zone_count': len(dead_zone),
    'near_dead_count': len(near_dead),
    'live_zone_count': len(live_zone),
    'dead_content_words': dead_sorted[:30],
    'near_dead_content_words': [(t, v) for t, v in near_dead_sorted[:30]],
    'live_zone_tokens': live_sorted[:30],
    'highest_avg_s2': [(t, v) for t, v in high_avg_sorted[:30] if v['n'] >= 10],
    'full_distribution': {
        t: {
            'n': v['n'],
            'pos_ratio': round(v['pos_ratio'], 4),
            'avg_s2': round(v['avg_s2'], 4),
            'max_s2': round(v['max_s2'], 4),
            'n_poems': v['n_poems']
        }
        for t, v in token_analysis.items()
    }
}

import os
os.makedirs('findings', exist_ok=True)
with open('findings/dead_zone_analysis.json', 'w') as f:
    json.dump(results, f, indent=2)

print("\nResults saved to findings/dead_zone_analysis.json")
