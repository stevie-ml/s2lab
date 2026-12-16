"""
Prediction Space Turbulence and S2

For each pair of consecutive tokens, we measure Jaccard similarity between 
their top-10 prediction sets. Low Jaccard = "turbulent" (prediction landscape 
shifted dramatically). High Jaccard = "calm" (prediction landscape stable).

Then we ask: do high-S2 moments occur in calm or turbulent prediction water?

This extends prediction_space_displacement.md (which only looked at AROUND surprises)
to measure background turbulence at ALL positions and correlate with S2.
"""

import json
import numpy as np
from collections import defaultdict

def jaccard(set_a, set_b):
    if not set_a or not set_b:
        return 0.0
    inter = len(set_a & set_b)
    union = len(set_a | set_b)
    return inter / union if union > 0 else 0.0

with open('/home/user/s2lab/results/corpus_results.json') as f:
    corpus = json.load(f)

# Collect data: for each token, record its turbulence (Jaccard with next token's alts)
# and its S2 value. Filter out stanza artifacts.
records = []  # (poem_title, era, pos, s2, turbulence_before, turbulence_after, is_high_s2)

for poem in corpus:
    meta = poem['metadata']
    tokens = poem['tokens']
    era = meta.get('era', 'unknown')
    title = meta.get('title', 'unknown')
    
    # Build alternates sets for each token
    alt_sets = []
    for tok in tokens:
        alts = tok.get('alternatives', [])
        alt_set = frozenset(a['token'] for a in alts[:10])
        alt_sets.append(alt_set)
    
    n = len(tokens)
    # Build turbulence: Jaccard similarity between position t and t+1
    # turbulence = 1 - Jaccard (low Jaccard = high turbulence)
    turb_before = []  # turbulence AT t (Jaccard with t-1)
    turb_after = []   # turbulence AT t (Jaccard with t+1)
    
    for i in range(n):
        if i > 0:
            tb = 1.0 - jaccard(alt_sets[i], alt_sets[i-1])
        else:
            tb = None
        if i < n - 1:
            ta = 1.0 - jaccard(alt_sets[i], alt_sets[i+1])
        else:
            ta = None
        turb_before.append(tb)
        turb_after.append(ta)
    
    for i, tok in enumerate(tokens):
        # Filter stanza artifacts
        if tok.get('p_newline', 1.0) >= 0.9:
            continue
        s2 = tok.get('s2', 0)
        tb = turb_before[i]
        ta = turb_after[i]
        if tb is None or ta is None:
            continue
        records.append({
            'era': era,
            'title': title,
            's2': s2,
            'entropy': tok.get('entropy', 0),
            'surprisal': tok.get('surprisal', 0),
            'turb_before': tb,
            'turb_after': ta,
            'is_high_s2': s2 >= 3.0,
            'token': tok.get('token', ''),
        })

print(f"Total artifact-free tokens analyzed: {len(records)}")

# === 1. GLOBAL ANALYSIS: turbulence at high vs low S2 ===
high_s2 = [r for r in records if r['s2'] >= 3.0]
low_s2  = [r for r in records if r['s2'] < -2.0]
neutral = [r for r in records if -1.0 <= r['s2'] < 1.0]
all_r   = records

print(f"\nGroup sizes: high_s2={len(high_s2)}, neutral={len(neutral)}, low_s2={len(low_s2)}")

def stats(group, key):
    vals = [r[key] for r in group]
    return np.mean(vals), np.std(vals), np.median(vals)

print("\n=== Turbulence Before (Jaccard change from t-1 to t) ===")
print(f"{'Group':<20} {'Mean':>8} {'Std':>8} {'Median':>8}")
for name, group in [('All', all_r), ('High S2 (≥3)', high_s2), ('Neutral (-1,1)', neutral), ('Low S2 (<-2)', low_s2)]:
    m, s, med = stats(group, 'turb_before')
    print(f"{name:<20} {m:>8.4f} {s:>8.4f} {med:>8.4f}")

print("\n=== Turbulence After (Jaccard change from t to t+1) ===")
print(f"{'Group':<20} {'Mean':>8} {'Std':>8} {'Median':>8}")
for name, group in [('All', all_r), ('High S2 (≥3)', high_s2), ('Neutral (-1,1)', neutral), ('Low S2 (<-2)', low_s2)]:
    m, s, med = stats(group, 'turb_after')
    print(f"{name:<20} {m:>8.4f} {s:>8.4f} {med:>8.4f}")

# === 2. BINNED BY S2 ===
bins = [
    ('Extreme low (<-5)', lambda r: r['s2'] < -5),
    ('Low (-5 to -2)', lambda r: -5 <= r['s2'] < -2),
    ('Neg neutral (-2 to 0)', lambda r: -2 <= r['s2'] < 0),
    ('Pos neutral (0 to 2)', lambda r: 0 <= r['s2'] < 2),
    ('High (2 to 5)', lambda r: 2 <= r['s2'] < 5),
    ('Very high (5 to 10)', lambda r: 5 <= r['s2'] < 10),
    ('Extreme high (10+)', lambda r: r['s2'] >= 10),
]

print("\n=== Turbulence by S2 bin ===")
print(f"{'S2 bin':<30} {'n':>7} {'Turb_before':>13} {'Turb_after':>13}")
for label, cond in bins:
    group = [r for r in records if cond(r)]
    if len(group) < 10:
        continue
    tb = np.mean([r['turb_before'] for r in group])
    ta = np.mean([r['turb_after'] for r in group])
    print(f"{label:<30} {len(group):>7} {tb:>13.4f} {ta:>13.4f}")

# === 3. PRE-SURPRISE TURBULENCE WINDOW ===
# For each high-S2 event, what was the turbulence at t-3, t-2, t-1?
# Compare to baseline.
print("\n=== Turbulence trajectory around high-S2 events (pre-event window) ===")

# Build per-poem token sequences
poem_data = {}
for poem in corpus:
    title = poem['metadata']['title']
    tokens = poem['tokens']
    # Store turbulence for each token position
    alt_sets = [frozenset(a['token'] for a in t.get('alternatives', [])[:10]) for t in tokens]
    n = len(tokens)
    turbs = []
    for i in range(n):
        if i > 0 and i < n-1:
            tb = 1.0 - jaccard(alt_sets[i], alt_sets[i-1])
            ta = 1.0 - jaccard(alt_sets[i], alt_sets[i+1])
        elif i == 0:
            tb = None
            ta = 1.0 - jaccard(alt_sets[i], alt_sets[i+1]) if n > 1 else None
        else:  # last
            tb = 1.0 - jaccard(alt_sets[i], alt_sets[i-1])
            ta = None
        turbs.append({'turb_before': tb, 'turb_after': ta, 
                      's2': tokens[i]['s2'], 
                      'p_newline': tokens[i].get('p_newline', 0)})
    poem_data[title] = turbs

# Collect windows
pre_window = defaultdict(list)   # lag -> turbulence values before high-S2 events
post_window = defaultdict(list)
baseline_window = defaultdict(list)

for poem in corpus:
    title = poem['metadata']['title']
    turbs = poem_data.get(title, [])
    n = len(turbs)
    for i in range(n):
        t = turbs[i]
        if t['p_newline'] >= 0.9:
            continue
        
        is_high = t['s2'] >= 3.0
        is_baseline = -0.5 <= t['s2'] < 0.5
        
        # Look at turbulence before this token (at positions i-k)
        for lag in range(1, 6):
            j = i - lag
            if j >= 0 and turbs[j]['turb_before'] is not None:
                if is_high:
                    pre_window[-lag].append(turbs[j]['turb_before'])
                if is_baseline:
                    baseline_window[-lag].append(turbs[j]['turb_before'])
        
        # Look at turbulence after
        for lag in range(1, 6):
            j = i + lag
            if j < n and turbs[j]['turb_after'] is not None:
                if is_high:
                    post_window[lag].append(turbs[j]['turb_after'])
                if is_baseline:
                    baseline_window[lag].append(turbs[j]['turb_after'])

print(f"\n{'Lag':<8} {'High-S2 pre':>14} {'Baseline pre':>14} {'Delta':>10}")
for lag in range(-5, 0):
    if pre_window[lag]:
        hp = np.mean(pre_window[lag])
        bp = np.mean(baseline_window[lag])
        print(f"{lag:<8} {hp:>14.4f} {bp:>14.4f} {hp-bp:>+10.4f}")

print(f"\n{'Lag':<8} {'High-S2 post':>14} {'Baseline post':>14} {'Delta':>10}")
for lag in range(1, 6):
    if post_window[lag]:
        hp = np.mean(post_window[lag])
        bp = np.mean(baseline_window[lag])
        print(f"{lag:<8} {hp:>14.4f} {bp:>14.4f} {hp-bp:>+10.4f}")

# === 4. ERA ANALYSIS: Calm vs turbulent poets ===
era_groups = defaultdict(list)
for r in records:
    era_groups[r['era']].append(r)

print("\n=== Turbulence profile by era (sorted by pre-surprise turbulence) ===")
print(f"{'Era':<30} {'n':>6} {'Baseline turb':>14} {'High-S2 turb':>14} {'Delta':>10}")
era_results = []
for era, group in era_groups.items():
    if len(group) < 50:
        continue
    high = [r for r in group if r['s2'] >= 3.0]
    base = [r for r in group if -0.5 <= r['s2'] < 0.5]
    if len(high) < 10 or len(base) < 10:
        continue
    h_turb = np.mean([r['turb_before'] for r in high])
    b_turb = np.mean([r['turb_before'] for r in base])
    era_results.append((era, len(group), b_turb, h_turb, h_turb - b_turb))

era_results.sort(key=lambda x: x[4], reverse=True)
for row in era_results:
    print(f"{row[0]:<30} {row[1]:>6} {row[2]:>14.4f} {row[3]:>14.4f} {row[4]:>+10.4f}")

# Save results
output = {
    'total_tokens': len(records),
    'high_s2_tokens': len(high_s2),
    'global_turb_before': {
        'all': float(np.mean([r['turb_before'] for r in records])),
        'high_s2': float(np.mean([r['turb_before'] for r in high_s2])),
        'neutral': float(np.mean([r['turb_before'] for r in neutral])),
        'low_s2': float(np.mean([r['turb_before'] for r in low_s2])),
    },
    'global_turb_after': {
        'all': float(np.mean([r['turb_after'] for r in records])),
        'high_s2': float(np.mean([r['turb_after'] for r in high_s2])),
        'neutral': float(np.mean([r['turb_after'] for r in neutral])),
        'low_s2': float(np.mean([r['turb_after'] for r in low_s2])),
    },
    'era_profiles': [
        {'era': row[0], 'n': row[1], 'baseline_turb': row[2], 
         'high_s2_turb': row[3], 'delta': row[4]}
        for row in era_results
    ],
    'pre_surprise_window': {str(k): float(np.mean(v)) for k, v in pre_window.items() if v},
    'baseline_pre_window': {str(k): float(np.mean(v)) for k, v in baseline_window.items() if v},
    'post_surprise_window': {str(k): float(np.mean(v)) for k, v in post_window.items() if v},
}

with open('/home/user/s2lab/results/prediction_turbulence.json', 'w') as f:
    json.dump(output, f, indent=2)

print(f"\nResults saved to results/prediction_turbulence.json")
