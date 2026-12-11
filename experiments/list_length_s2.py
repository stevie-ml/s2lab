"""
List Length and S2: Bicolon vs Tricolon vs Tetracolon
======================================================
The tricolon_effect.md found that for "A, B, and C" lists:
  - S2(B) > S2(C) globally
  - Modernists front-load surprise (C), Romantics peak at B, Early Moderns at A
  - H(C) is 1.1 bits HIGHER than H(A) — lists expand entropy

This experiment extends to lists of 2 (bicolon: "A and B") and 4 (tetracolon:
"A, B, C, and D") to test:
  - Bicolon: Does S2(B) > S2(A)? The classical "climax" predicts it.
  - Tetracolon: Does surprise peak at 3rd or 4th item? Both "rule of three" and
    "save the best for last" predict position 4; but the tricolon finding suggests
    surprise may peak earlier.
  - Cross-length: Does adding more items DILUTE or CONCENTRATE surprise? Is the
    overall mean S2 of list items higher in longer or shorter lists?

Also tests the ENTROPY pattern: does entropy increase or decrease through the
positions of each list length?
"""

import json
import re
from collections import defaultdict

CORPUS_PATH = "results/corpus_results.json"
OUT_PATH = "results/list_length_s2.json"
P_NEWLINE_THRESHOLD = 0.9


def load_corpus():
    with open(CORPUS_PATH) as f:
        return json.load(f)


def reconstruct_text_with_positions(tokens):
    text = ""
    char_to_idx = []
    for i, tok in enumerate(tokens):
        t = tok['token']
        for _ in t:
            char_to_idx.append(i)
        text += t
    return text, char_to_idx


def find_first_content_token_in_span(tokens, start_char, end_char, char_to_idx):
    seen = set()
    for ci in range(start_char, min(end_char, len(char_to_idx))):
        ti = char_to_idx[ci]
        if ti in seen:
            continue
        seen.add(ti)
        tok = tokens[ti]
        if tok['token'].strip() and tok.get('p_newline', 0) < P_NEWLINE_THRESHOLD:
            return ti
    return None


def extract_list_hits(poem, n_items):
    """
    Extract list patterns of exactly n_items items.
    n_items=2: "A and B" or "A or B"
    n_items=3: "A, B, and C"
    n_items=4: "A, B, C, and D"
    """
    tokens = poem['tokens']
    text, char_to_idx = reconstruct_text_with_positions(tokens)
    hits = []

    if n_items == 2:
        # "A and B" — but NOT preceded by a comma (to exclude "A, B, and ...")
        # Match "X and/or Y" where X doesn't contain commas or newlines
        pattern = re.compile(
            r'(?<![,])\s*([A-Za-z][^,\n]{1,50}?)\s+'
            r'(?:and|or)\s+'
            r'([A-Za-z][^,\n.!?]{1,50})',
            re.IGNORECASE
        )
        for m in pattern.finditer(text):
            # Ensure no commas in the matched spans (to avoid "A, B, and C" false positives)
            if ',' in m.group(1) or ',' in m.group(2):
                continue
            groups = [(m.start(1), m.end(1)), (m.start(2), m.end(2))]
            tis = [find_first_content_token_in_span(tokens, s, e, char_to_idx)
                   for s, e in groups]
            if any(ti is None for ti in tis):
                continue
            if tis[0] == tis[1]:
                continue
            toks = [tokens[ti] for ti in tis]
            hits.append({
                'phrase': m.group(0)[:100],
                'positions': [t['position'] for t in toks],
                's2': [t['s2'] for t in toks],
                'h': [t['entropy'] for t in toks],
                'tokens': [t['token'].strip() for t in toks],
                'title': poem['metadata']['title'],
                'author': poem['metadata']['author'],
                'era': poem['metadata'].get('era', 'unknown'),
            })

    elif n_items == 3:
        pattern = re.compile(
            r'([A-Za-z][^,\n]{1,50}),\s*'
            r'([A-Za-z][^,\n]{1,50}),\s*'
            r'(?:and|or)\s+'
            r'([A-Za-z][^,\n.!?]{1,50})',
            re.IGNORECASE
        )
        for m in pattern.finditer(text):
            groups = [(m.start(i+1), m.end(i+1)) for i in range(3)]
            tis = [find_first_content_token_in_span(tokens, s, e, char_to_idx)
                   for s, e in groups]
            if any(ti is None for ti in tis):
                continue
            if tis[0] == tis[1] or tis[1] == tis[2]:
                continue
            toks = [tokens[ti] for ti in tis]
            hits.append({
                'phrase': m.group(0)[:100],
                'positions': [t['position'] for t in toks],
                's2': [t['s2'] for t in toks],
                'h': [t['entropy'] for t in toks],
                'tokens': [t['token'].strip() for t in toks],
                'title': poem['metadata']['title'],
                'author': poem['metadata']['author'],
                'era': poem['metadata'].get('era', 'unknown'),
            })

    elif n_items == 4:
        pattern = re.compile(
            r'([A-Za-z][^,\n]{1,50}),\s*'
            r'([A-Za-z][^,\n]{1,50}),\s*'
            r'([A-Za-z][^,\n]{1,50}),\s*'
            r'(?:and|or)\s+'
            r'([A-Za-z][^,\n.!?]{1,50})',
            re.IGNORECASE
        )
        for m in pattern.finditer(text):
            groups = [(m.start(i+1), m.end(i+1)) for i in range(4)]
            tis = [find_first_content_token_in_span(tokens, s, e, char_to_idx)
                   for s, e in groups]
            if any(ti is None for ti in tis):
                continue
            # Check for distinct token positions
            if len(set(tis)) < 4:
                continue
            toks = [tokens[ti] for ti in tis]
            hits.append({
                'phrase': m.group(0)[:120],
                'positions': [t['position'] for t in toks],
                's2': [t['s2'] for t in toks],
                'h': [t['entropy'] for t in toks],
                'tokens': [t['token'].strip() for t in toks],
                'title': poem['metadata']['title'],
                'author': poem['metadata']['author'],
                'era': poem['metadata'].get('era', 'unknown'),
            })

    return hits


def mean(xs):
    return sum(xs) / len(xs) if xs else float('nan')

def median(xs):
    if not xs:
        return float('nan')
    s = sorted(xs)
    n = len(s)
    return (s[n//2] if n % 2 else (s[n//2-1] + s[n//2]) / 2)


def analyze_list_set(hits, n_items, label):
    """Compute stats across all hits for a list of length n_items."""
    if not hits:
        print(f"  No {label} hits found.")
        return {}

    n = len(hits)
    # S2 by position (0-indexed internally, 1-indexed in output)
    pos_s2 = [[h['s2'][i] for h in hits] for i in range(n_items)]
    pos_h  = [[h['h'][i] for h in hits] for i in range(n_items)]

    print(f"\n--- {label} (n={n}) ---")
    print(f"  {'Pos':<6} {'Mean S2':>8} {'Median S2':>10} {'Mean H':>8}")
    for i in range(n_items):
        print(f"  {i+1:<6} {mean(pos_s2[i]):>8.3f} {median(pos_s2[i]):>10.3f} {mean(pos_h[i]):>8.3f}")

    # Which position has max S2?
    max_counts = [0] * n_items
    for h in hits:
        max_pos = h['s2'].index(max(h['s2']))
        max_counts[max_pos] += 1
    print(f"\n  Max S2 position distribution:")
    for i in range(n_items):
        print(f"    Position {i+1}: {max_counts[i]}/{n} = {100*max_counts[i]/n:.1f}%")

    # Entropy trend: last vs first
    h_last_lt_first = sum(1 for h in hits if h['h'][-1] < h['h'][0])
    print(f"\n  H(last) < H(first) [model MORE confident at end]: {h_last_lt_first}/{n} = {100*h_last_lt_first/n:.1f}%")

    # Top hits by last-position S2
    top_hits = sorted(hits, key=lambda h: h['s2'][-1], reverse=True)[:5]
    print(f"\n  Top 5 by S2(last):")
    for h in top_hits:
        s2_str = " → ".join(f"{s:.2f}" for s in h['s2'])
        print(f"    [{h['author']}] S2={s2_str} | {h['phrase'][:80]}")

    # Overall mean S2 across all positions
    all_s2 = [s for h in hits for s in h['s2']]
    print(f"\n  Overall mean S2 across all positions: {mean(all_s2):.3f}")

    return {
        'n': n,
        'by_position': [
            {
                'pos': i + 1,
                'mean_s2': mean(pos_s2[i]),
                'median_s2': median(pos_s2[i]),
                'mean_h': mean(pos_h[i]),
            }
            for i in range(n_items)
        ],
        'max_pos_distribution': [
            {'pos': i + 1, 'count': max_counts[i], 'pct': 100 * max_counts[i] / n}
            for i in range(n_items)
        ],
        'h_last_lt_first_pct': 100 * h_last_lt_first / n,
        'overall_mean_s2': mean(all_s2),
        'top_hits': [
            {
                's2': h['s2'],
                'tokens': h['tokens'],
                'phrase': h['phrase'],
                'author': h['author'],
                'era': h['era'],
            }
            for h in top_hits
        ],
    }


def analyze_by_era(hits, n_items, min_era_hits=4):
    """Break down max-position distribution and mean S2 by era."""
    era_data = defaultdict(list)
    for h in hits:
        era_data[h['era']].append(h)

    rows = []
    for era, era_hits in era_data.items():
        if len(era_hits) < min_era_hits:
            continue
        last_pos_max = sum(1 for h in era_hits if h['s2'].index(max(h['s2'])) == n_items - 1)
        rows.append({
            'era': era,
            'n': len(era_hits),
            'last_max_pct': 100 * last_pos_max / len(era_hits),
            'mean_s2_by_pos': [
                mean([h['s2'][i] for h in era_hits]) for i in range(n_items)
            ],
        })
    rows.sort(key=lambda r: r['last_max_pct'], reverse=True)
    return rows


def main():
    corpus = load_corpus()
    en_poems = [p for p in corpus if p['metadata'].get('language', 'en') == 'en']
    print(f"English poems in corpus: {len(en_poems)}")

    all_bicolon = []
    all_tricolon = []
    all_tetracolon = []

    for poem in en_poems:
        all_bicolon.extend(extract_list_hits(poem, 2))
        all_tricolon.extend(extract_list_hits(poem, 3))
        all_tetracolon.extend(extract_list_hits(poem, 4))

    print(f"\nHits: bicolon={len(all_bicolon)}, tricolon={len(all_tricolon)}, tetracolon={len(all_tetracolon)}")

    bi_stats  = analyze_list_set(all_bicolon, 2, "BICOLON (A and B)")
    tri_stats = analyze_list_set(all_tricolon, 3, "TRICOLON (A, B, and C)")
    tet_stats = analyze_list_set(all_tetracolon, 4, "TETRACOLON (A, B, C, and D)")

    # Cross-length comparison: overall mean S2 vs list length
    print("\n=== CROSS-LENGTH SUMMARY ===")
    print(f"{'List length':<14} {'n':>5} {'Mean S2 (all pos)':>18} {'H-increase pct':>15}")
    for label, stats, n_items in [
        ("Bicolon (2)", bi_stats, 2),
        ("Tricolon (3)", tri_stats, 3),
        ("Tetracolon (4)", tet_stats, 4),
    ]:
        h_inc = 100 - stats.get('h_last_lt_first_pct', 50)
        print(f"{label:<14} {stats.get('n', 0):>5} {stats.get('overall_mean_s2', 0):>18.3f} {h_inc:>14.1f}%")

    # S2 at the FINAL position across list lengths
    print(f"\nS2 at final position (the 'climax' test):")
    for label, stats in [("Bicolon B", bi_stats), ("Tricolon C", tri_stats), ("Tetracolon D", tet_stats)]:
        if stats and stats.get('by_position'):
            last = stats['by_position'][-1]
            print(f"  {label}: mean S2 = {last['mean_s2']:.3f}  (H={last['mean_h']:.3f})")

    # Era breakdowns
    print("\n=== BICOLON by ERA (last-position max %) ===")
    bi_era = analyze_by_era(all_bicolon, 2)
    for r in bi_era[:8]:
        s2_str = "  ".join(f"P{i+1}:{v:.2f}" for i, v in enumerate(r['mean_s2_by_pos']))
        print(f"  {r['era']:<20} n={r['n']:>3}  last_max={r['last_max_pct']:>5.1f}%  {s2_str}")

    print("\n=== TETRACOLON by ERA (last-position max %) ===")
    tet_era = analyze_by_era(all_tetracolon, 4)
    for r in tet_era[:8]:
        s2_str = "  ".join(f"P{i+1}:{v:.2f}" for i, v in enumerate(r['mean_s2_by_pos']))
        print(f"  {r['era']:<20} n={r['n']:>3}  last_max={r['last_max_pct']:>5.1f}%  {s2_str}")

    # Save results
    result = {
        'bicolon': bi_stats,
        'tricolon': tri_stats,
        'tetracolon': tet_stats,
        'bicolon_by_era': bi_era,
        'tetracolon_by_era': tet_era,
    }
    with open(OUT_PATH, 'w') as f:
        json.dump(result, f, indent=2)
    print(f"\nResults saved to {OUT_PATH}")


if __name__ == '__main__':
    main()
