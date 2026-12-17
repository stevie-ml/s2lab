"""
Suspension Markers and S2: Em-Dash and Ellipsis as Syntactic Withholding Devices

Previous work (punctuation_vs_s2.md, Sep 2026, 89 poems) established that
punctuation tokens are highly predictable (S2 ≈ -1.54), and that post-punctuation
tokens are slightly suppressed. But it did not distinguish SUSPENSION markers
(— and ...) from TERMINAL markers (. ; :) or SEPARATING markers (,).

Suspension markers differ conceptually: they signal that the poet is WITHHOLDING
something, creating a gap between the syntactic expectation and the lexical fill.
This experiment tests whether suspension markers create elevated S2 in what follows.

Questions:
1. Do post-em-dash tokens have higher S2 than post-period or post-comma tokens?
2. Do ellipsis (...) tokens create higher post-suspension S2 than em-dash?
3. What SEMANTIC CONTENT follows suspension markers? (surprise nouns? adjectives?)
4. Does line-final suspension (dash/ellipsis at EOL) differ from mid-line suspension?
5. Per-poet analysis: who uses suspension to create the most surprise?
6. Era comparison: when did poets start using suspension informationally?
"""

import json
import re
from collections import defaultdict
import numpy as np

with open('/home/user/s2lab/results/corpus_results.json') as f:
    corpus = json.load(f)

# --- Token classifiers ---

def is_stanza_artifact(tok):
    return tok.get('p_newline', 0) >= 0.9

def is_newline(tok_str):
    return tok_str.strip() == '' and '\n' in tok_str

def classify_suspension(tok_str):
    """Return suspension type or None."""
    s = tok_str.strip()
    # Em-dash variants (GPT-2 tokenizes these variously)
    if s in {'—', '–', '--', '——'}:
        return 'em_dash'
    if s == '...':
        return 'ellipsis'
    # GPT-2 sometimes tokenizes ... as separate dots
    if s == '..' or s == '....':
        return 'ellipsis'
    return None

def classify_terminal(tok_str):
    """Return terminal punctuation type or None."""
    s = tok_str.strip()
    if s == '.':
        return 'period'
    if s in {',', ';'}:
        return 'comma_semi'
    if s == ':':
        return 'colon'
    if s in {'!', '?'}:
        return 'exclaim_question'
    return None

# --- Main collection ---

# For each punctuation event, record:
# - punct_type: em_dash / ellipsis / period / comma_semi / colon / exclaim_question
# - position_in_line: mid / end (is there a newline within 3 tokens after?)
# - post_s2: S2 of first content token after (skipping newlines, artifacts)
# - post_entropy: entropy of first content token after
# - post_token: the actual token that follows
# - poet / era / title

records = []

for poem in corpus:
    meta = poem['metadata']
    tokens = poem['tokens']
    era = meta.get('era', 'unknown')
    author = meta.get('author', 'Unknown')
    title = meta.get('title', '')
    lang = meta.get('language', 'en')

    if lang not in ('en', 'english', None, ''):
        continue

    n = len(tokens)

    for i, tok in enumerate(tokens):
        if is_stanza_artifact(tok):
            continue

        tok_str = tok['token']

        # Classify this token
        susp = classify_suspension(tok_str)
        term = classify_terminal(tok_str)

        punct_type = susp if susp else term
        if punct_type is None:
            continue

        # Find the NEXT content token (skip newlines and stanza artifacts)
        next_content = None
        next_idx = i + 1
        crossed_newline = False
        while next_idx < n:
            nt = tokens[next_idx]
            nt_str = nt['token']
            if '\n' in nt_str:
                crossed_newline = True
            elif is_stanza_artifact(nt):
                crossed_newline = True
            else:
                next_content = nt
                break
            next_idx += 1

        if next_content is None:
            continue

        # Position in line: does the punctuation appear at end of line?
        # Check if the token is followed by a newline within 2 positions
        line_final = False
        for j in range(i + 1, min(i + 3, n)):
            if '\n' in tokens[j]['token'] or is_stanza_artifact(tokens[j]):
                line_final = True
                break

        records.append({
            'punct_type': punct_type,
            'line_final': line_final,
            'crossed_newline': crossed_newline,
            'post_s2': next_content.get('s2', 0),
            'post_entropy': next_content.get('entropy', 0),
            'post_surprisal': next_content.get('surprisal', 0),
            'post_token': next_content['token'].strip().lower(),
            'poet': author,
            'era': era,
            'title': title,
        })

print(f"Total punctuation events: {len(records)}")

# --- Analysis 1: Mean S2 by punctuation type ---

by_type = defaultdict(list)
for r in records:
    by_type[r['punct_type']].append(r['post_s2'])

print("\n=== Post-Punctuation S2 by Type ===")
type_stats = {}
for ptype, vals in sorted(by_type.items(), key=lambda x: -np.mean(x[1])):
    m = np.mean(vals)
    se = np.std(vals) / np.sqrt(len(vals))
    type_stats[ptype] = {'mean': m, 'std': np.std(vals), 'n': len(vals), 'se': se}
    print(f"  {ptype:20s}: n={len(vals):4d}  mean S2={m:+.3f}  ±{se:.3f}")

# --- Analysis 2: Suspension vs. non-suspension ---

susp_s2 = [r['post_s2'] for r in records if r['punct_type'] in ('em_dash', 'ellipsis')]
non_susp_s2 = [r['post_s2'] for r in records if r['punct_type'] not in ('em_dash', 'ellipsis')]

print(f"\n=== Suspension vs. Non-Suspension ===")
print(f"  Suspension    n={len(susp_s2):4d}  mean S2={np.mean(susp_s2):+.3f}  std={np.std(susp_s2):.3f}")
print(f"  Non-susp.     n={len(non_susp_s2):4d}  mean S2={np.mean(non_susp_s2):+.3f}  std={np.std(non_susp_s2):.3f}")
lift = np.mean(susp_s2) - np.mean(non_susp_s2)
print(f"  Suspension lift: {lift:+.3f}")

# --- Analysis 3: Line-final vs. mid-line suspension ---

for ptype in ('em_dash', 'ellipsis'):
    ptype_records = [r for r in records if r['punct_type'] == ptype]
    if not ptype_records:
        continue
    final_s2 = [r['post_s2'] for r in ptype_records if r['line_final']]
    mid_s2 = [r['post_s2'] for r in ptype_records if not r['line_final']]
    print(f"\n=== {ptype}: Line-Final vs. Mid-Line ===")
    if final_s2:
        print(f"  Line-final:  n={len(final_s2):3d}  mean S2={np.mean(final_s2):+.3f}")
    if mid_s2:
        print(f"  Mid-line:    n={len(mid_s2):3d}  mean S2={np.mean(mid_s2):+.3f}")

# --- Analysis 4: Top words following suspension markers ---

print("\n=== Most Common Tokens After Em-Dash ===")
dash_tokens = defaultdict(int)
for r in records:
    if r['punct_type'] == 'em_dash':
        dash_tokens[r['post_token']] += 1
top_dash = sorted(dash_tokens.items(), key=lambda x: -x[1])[:20]
for tok, cnt in top_dash:
    # get mean S2 for this token after dash
    s2_vals = [r['post_s2'] for r in records if r['punct_type'] == 'em_dash' and r['post_token'] == tok]
    print(f"  {repr(tok):15s}: {cnt:3d}x  avg post-S2={np.mean(s2_vals):+.2f}")

print("\n=== Most Common Tokens After Ellipsis ===")
ellip_tokens = defaultdict(int)
for r in records:
    if r['punct_type'] == 'ellipsis':
        ellip_tokens[r['post_token']] += 1
top_ellip = sorted(ellip_tokens.items(), key=lambda x: -x[1])[:15]
for tok, cnt in top_ellip:
    s2_vals = [r['post_s2'] for r in records if r['punct_type'] == 'ellipsis' and r['post_token'] == tok]
    print(f"  {repr(tok):15s}: {cnt:3d}x  avg post-S2={np.mean(s2_vals):+.2f}")

# --- Analysis 5: Per-poet suspension S2 lift ---

poet_susp = defaultdict(list)
poet_baseline = defaultdict(list)
for r in records:
    poet = r['poet']
    if r['punct_type'] in ('em_dash', 'ellipsis'):
        poet_susp[poet].append(r['post_s2'])
    else:
        poet_baseline[poet].append(r['post_s2'])

print("\n=== Per-Poet Suspension S2 Lift (min 5 suspension events) ===")
poet_lifts = []
for poet in poet_susp:
    if len(poet_susp[poet]) < 5:
        continue
    if poet not in poet_baseline or len(poet_baseline[poet]) < 10:
        continue
    susp_mean = np.mean(poet_susp[poet])
    base_mean = np.mean(poet_baseline[poet])
    lift = susp_mean - base_mean
    poet_lifts.append((poet, len(poet_susp[poet]), susp_mean, base_mean, lift))

poet_lifts.sort(key=lambda x: -x[4])
print(f"{'Poet':30s} {'n_susp':>7} {'susp_S2':>8} {'base_S2':>8} {'lift':>7}")
for poet, n, sm, bm, lift in poet_lifts[:20]:
    print(f"  {poet:28s} {n:7d} {sm:+8.3f} {bm:+8.3f} {lift:+7.3f}")

# Bottom lifts
print("\n  ... (lowest lifts) ...")
for poet, n, sm, bm, lift in poet_lifts[-10:]:
    print(f"  {poet:28s} {n:7d} {sm:+8.3f} {bm:+8.3f} {lift:+7.3f}")

# --- Analysis 6: Dickinson specifically ---

dickinson_susp = [r for r in records if 'dickinson' in r['poet'].lower() and r['punct_type'] == 'em_dash']
dickinson_baseline = [r for r in records if 'dickinson' in r['poet'].lower() and r['punct_type'] not in ('em_dash', 'ellipsis')]

print(f"\n=== Emily Dickinson Em-Dash Analysis ===")
print(f"  Total em-dash events: {len(dickinson_susp)}")
if dickinson_susp:
    d_s2 = [r['post_s2'] for r in dickinson_susp]
    b_s2 = [r['post_s2'] for r in dickinson_baseline]
    print(f"  Post-em-dash S2:   mean={np.mean(d_s2):+.3f}  std={np.std(d_s2):.3f}")
    if b_s2:
        print(f"  Baseline S2:       mean={np.mean(b_s2):+.3f}  std={np.std(b_s2):.3f}")
        print(f"  Dickinson em-dash lift: {np.mean(d_s2) - np.mean(b_s2):+.3f}")

    # Line-final vs mid-line Dickinson
    d_final = [r['post_s2'] for r in dickinson_susp if r['line_final']]
    d_mid = [r['post_s2'] for r in dickinson_susp if not r['line_final']]
    if d_final:
        print(f"  Line-final em-dash: n={len(d_final)}, mean={np.mean(d_final):+.3f}")
    if d_mid:
        print(f"  Mid-line em-dash:   n={len(d_mid)}, mean={np.mean(d_mid):+.3f}")

# --- Analysis 7: Era comparison for suspension usage ---

print("\n=== Suspension Usage Rate and S2 Lift by Era ===")
era_total_tokens = defaultdict(int)
era_susp_events = defaultdict(list)
era_nonsup_events = defaultdict(list)

for poem in corpus:
    meta = poem['metadata']
    era = meta.get('era', 'unknown')
    lang = meta.get('language', 'en')
    if lang not in ('en', 'english', None, ''):
        continue
    era_total_tokens[era] += len([t for t in poem['tokens'] if not is_stanza_artifact(t)])

for r in records:
    if r['punct_type'] in ('em_dash', 'ellipsis'):
        era_susp_events[r['era']].append(r['post_s2'])
    else:
        era_nonsup_events[r['era']].append(r['post_s2'])

print(f"{'Era':25s} {'n_susp':>7} {'rate/1k':>8} {'susp_S2':>8} {'base_S2':>8} {'lift':>7}")
era_rows = []
for era in era_susp_events:
    total = era_total_tokens.get(era, 0)
    n_susp = len(era_susp_events[era])
    rate = (n_susp / total * 1000) if total > 0 else 0
    susp_mean = np.mean(era_susp_events[era])
    base_mean = np.mean(era_nonsup_events.get(era, [0]))
    lift = susp_mean - base_mean
    era_rows.append((era, n_susp, rate, susp_mean, base_mean, lift))

era_rows.sort(key=lambda x: -x[2])
for era, n, rate, sm, bm, lift in era_rows:
    if n >= 3:
        print(f"  {era:23s} {n:7d} {rate:8.1f} {sm:+8.3f} {bm:+8.3f} {lift:+7.3f}")

# --- Save results ---

results = {
    'n_records': len(records),
    'type_stats': type_stats,
    'suspension_mean_s2': float(np.mean(susp_s2)) if susp_s2 else None,
    'non_suspension_mean_s2': float(np.mean(non_susp_s2)) if non_susp_s2 else None,
    'suspension_lift': float(np.mean(susp_s2) - np.mean(non_susp_s2)) if susp_s2 and non_susp_s2 else None,
    'poet_lifts': [
        {'poet': p, 'n_susp': n, 'susp_s2': float(sm), 'base_s2': float(bm), 'lift': float(lift)}
        for p, n, sm, bm, lift in poet_lifts
    ],
    'era_suspension': [
        {'era': era, 'n': n, 'rate_per_1k': float(rate), 'susp_s2': float(sm), 'base_s2': float(bm), 'lift': float(lift)}
        for era, n, rate, sm, bm, lift in era_rows if n >= 3
    ],
    'top_post_dash_tokens': [{'token': tok, 'count': cnt} for tok, cnt in top_dash[:30]],
}

with open('/home/user/s2lab/results/suspension_markers_s2.json', 'w') as f:
    json.dump(results, f, indent=2)

print("\nResults saved to results/suspension_markers_s2.json")
