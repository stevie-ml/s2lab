"""
Bifurcation Topology: Mapping the probability landscape at poetic deviation points.

Three distinct mechanisms can produce a high-S2 token:

1. AMBUSH: Model was confident (low entropy), poet chose something rare.
   Low entropy → poet reversed a strong expectation.
   Signature: entropy < 3.0 bits, S2 > 1.5 bits.

2. BINARY FORK: Model was torn between exactly 2 alternatives (top-2 dominate).
   Poet stepped between two clear pathways.
   Signature: entropy >= 3.0, top-2 probability mass >= 0.50.

3. SEMANTIC FOG: Probability mass spread over many options.
   Poet operates in genuinely open territory.
   Signature: entropy >= 3.0, top-2 probability mass < 0.35.

This extends ambush_vs_fog_classification.md by analyzing the
DISTRIBUTION SHAPE rather than the semantic category of suppressions.
"""

import json
from collections import defaultdict
import statistics

STANZA_BREAK_TOKENS = {'\n', '\n\n', '<newline>', 'Ċ', 'ĊĊ'}
PUNCT_ONLY = set('.,!?;:\'"()-—–…\'"`')

S2_THRESHOLD = 1.5
ENTROPY_THRESHOLD = 3.0
BINARY_THRESHOLD = 0.50   # top-2 prob sum to classify as binary fork
FOG_THRESHOLD = 0.35      # top-2 prob below this = fog


def is_stanza_artifact(tok_data: dict) -> bool:
    """Filter stanza-break artifacts.

    Catches both:
    1. Actual newline tokens that are themselves high-S2
    2. Non-newline tokens where the model EXPECTED a newline (p_newline high)
       — these masquerade as "ambush" because model was confident about \n but poet wrote a word.
    """
    tok = tok_data.get('token', '')
    p_nl = tok_data.get('p_newline', 0)
    # If the model was expecting a newline at this position, it's an artifact
    if p_nl > 0.30:
        return True
    # Actual newline/blank tokens
    return tok.strip() == '' or tok in STANZA_BREAK_TOKENS


def classify_topology(tok_data: dict) -> str:
    """Classify the probability landscape shape at a token position."""
    entropy = tok_data.get('entropy', 0)
    s2 = tok_data.get('s2', 0)
    alternatives = tok_data.get('alternatives', [])

    if s2 <= S2_THRESHOLD:
        return 'low_s2'

    if is_stanza_artifact(tok_data):
        return 'artifact'

    top2_prob = sum(a['prob'] for a in alternatives[:2]) if len(alternatives) >= 2 else 0

    if entropy < ENTROPY_THRESHOLD:
        return 'ambush'
    elif top2_prob >= BINARY_THRESHOLD:
        return 'binary_fork'
    elif top2_prob < FOG_THRESHOLD:
        return 'semantic_fog'
    else:
        return 'mixed'


def analyze_corpus():
    with open('results/corpus_results.json') as f:
        corpus = json.load(f)

    era_stats = defaultdict(lambda: {'ambush': 0, 'binary_fork': 0, 'semantic_fog': 0,
                                      'mixed': 0, 'total_high_s2': 0, 'total_tokens': 0})
    poet_stats = defaultdict(lambda: {'ambush': 0, 'binary_fork': 0, 'semantic_fog': 0,
                                       'mixed': 0, 'total_high_s2': 0, 'total_tokens': 0})
    type_counts = {'ambush': 0, 'binary_fork': 0, 'semantic_fog': 0, 'mixed': 0}
    type_s2_values = defaultdict(list)
    type_entropy_values = defaultdict(list)
    type_top1_examples = defaultdict(list)   # (token, top1_pred, top2_pred, s2, poem_title)

    overall_total = 0
    overall_high_s2 = 0

    for poem in corpus:
        meta = poem.get('metadata', {})
        era = meta.get('era', 'unknown')
        author = meta.get('author', 'unknown')
        title = meta.get('title', '')[:40]

        for tok in poem.get('tokens', []):
            ttype = classify_topology(tok)
            overall_total += 1
            era_stats[era]['total_tokens'] += 1
            poet_stats[author]['total_tokens'] += 1

            if ttype in ('ambush', 'binary_fork', 'semantic_fog', 'mixed'):
                type_counts[ttype] += 1
                type_s2_values[ttype].append(tok['s2'])
                type_entropy_values[ttype].append(tok['entropy'])
                era_stats[era][ttype] += 1
                era_stats[era]['total_high_s2'] += 1
                poet_stats[author][ttype] += 1
                poet_stats[author]['total_high_s2'] += 1
                overall_high_s2 += 1

                # Collect examples
                alts = tok.get('alternatives', [])
                top1 = alts[0]['token'] if alts else '?'
                top2 = alts[1]['token'] if len(alts) > 1 else '?'
                if len(type_top1_examples[ttype]) < 15:
                    type_top1_examples[ttype].append({
                        'token': tok['token'],
                        'top1': top1,
                        'top2': top2,
                        's2': tok['s2'],
                        'entropy': tok['entropy'],
                        'title': title,
                        'author': author,
                    })

    return {
        'type_counts': type_counts,
        'type_s2_values': type_s2_values,
        'type_entropy_values': type_entropy_values,
        'type_top1_examples': type_top1_examples,
        'era_stats': dict(era_stats),
        'poet_stats': dict(poet_stats),
        'overall_total': overall_total,
        'overall_high_s2': overall_high_s2,
    }


def compute_ratio(stats: dict, key: str) -> float:
    total = stats.get('total_high_s2', 0)
    return stats[key] / total if total > 0 else 0


def main():
    print("Computing bifurcation topology across corpus...")
    results = analyze_corpus()

    # Save results
    # Prune for JSON serialization
    save_data = {
        'type_counts': results['type_counts'],
        'type_mean_s2': {k: statistics.mean(v) if v else 0
                         for k, v in results['type_s2_values'].items()},
        'type_mean_entropy': {k: statistics.mean(v) if v else 0
                               for k, v in results['type_entropy_values'].items()},
        'overall_total': results['overall_total'],
        'overall_high_s2': results['overall_high_s2'],
    }

    with open('results/bifurcation_topology.json', 'w') as f:
        json.dump(save_data, f, indent=2)

    # --- Report ---
    tc = results['type_counts']
    total_hs2 = sum(tc.values())

    print(f"\n=== BIFURCATION TOPOLOGY RESULTS ===")
    print(f"Total high-S2 tokens (S2>{S2_THRESHOLD}, artifact-free): {total_hs2}")
    print()
    print(f"{'Type':<15} {'Count':>7} {'%':>7} {'Mean S2':>9} {'Mean H':>9}")
    print("-" * 50)
    for ttype in ('ambush', 'binary_fork', 'semantic_fog', 'mixed'):
        count = tc.get(ttype, 0)
        pct = 100 * count / total_hs2 if total_hs2 else 0
        mean_s2 = statistics.mean(results['type_s2_values'][ttype]) if results['type_s2_values'][ttype] else 0
        mean_h = statistics.mean(results['type_entropy_values'][ttype]) if results['type_entropy_values'][ttype] else 0
        print(f"  {ttype:<13} {count:>7,} {pct:>6.1f}%  {mean_s2:>8.2f}  {mean_h:>8.2f}")

    # --- Era breakdown ---
    print("\n=== TOPOLOGY BY ERA (eras with ≥ 50 high-S2 tokens) ===")
    print(f"{'Era':<25} {'n':>5} {'Ambush%':>9} {'Fork%':>7} {'Fog%':>7}")
    print("-" * 55)
    era_rows = []
    for era, stats in results['era_stats'].items():
        n = stats['total_high_s2']
        if n < 50:
            continue
        ambush_r = 100 * compute_ratio(stats, 'ambush')
        fork_r = 100 * compute_ratio(stats, 'binary_fork')
        fog_r = 100 * compute_ratio(stats, 'semantic_fog')
        era_rows.append((era, n, ambush_r, fork_r, fog_r))
    era_rows.sort(key=lambda x: -x[2])  # sort by ambush %
    for era, n, a, f, g in era_rows[:25]:
        print(f"  {era:<23} {n:>5}  {a:>7.1f}%  {f:>5.1f}%  {g:>5.1f}%")

    # --- Poet breakdown ---
    print("\n=== TOPOLOGY BY POET (poets with ≥ 30 high-S2 tokens) ===")
    print(f"{'Poet':<35} {'n':>5} {'Ambush%':>9} {'Fork%':>7} {'Fog%':>7} {'Dominant'}  ")
    print("-" * 75)
    poet_rows = []
    for poet, stats in results['poet_stats'].items():
        n = stats['total_high_s2']
        if n < 30:
            continue
        ambush_r = compute_ratio(stats, 'ambush')
        fork_r = compute_ratio(stats, 'binary_fork')
        fog_r = compute_ratio(stats, 'semantic_fog')
        dominant = max([('ambush', ambush_r), ('fork', fork_r), ('fog', fog_r)], key=lambda x: x[1])[0]
        poet_rows.append((poet, n, ambush_r, fork_r, fog_r, dominant))
    poet_rows.sort(key=lambda x: -x[2])  # sort by ambush %
    for poet, n, a, f, g, dom in poet_rows[:20]:
        print(f"  {poet[:33]:<33} {n:>5}  {100*a:>7.1f}%  {100*f:>5.1f}%  {100*g:>5.1f}%  {dom}")

    # --- Examples per type ---
    print("\n=== EXAMPLE TOKENS BY TYPE ===")
    for ttype in ('ambush', 'binary_fork', 'semantic_fog'):
        print(f"\n--- {ttype.upper()} (top 8 examples) ---")
        examples = sorted(results['type_top1_examples'][ttype], key=lambda x: -x['s2'])[:8]
        for ex in examples:
            print(f"  Wrote: {repr(ex['token']):<20} Top1: {repr(ex['top1']):<20} "
                  f"Top2: {repr(ex['top2']):<20} S2={ex['s2']:.2f}  H={ex['entropy']:.2f}")
            print(f"         [{ex['author'][:30]} | {ex['title']}]")

    print("\nDone.")
    return results


if __name__ == '__main__':
    main()
