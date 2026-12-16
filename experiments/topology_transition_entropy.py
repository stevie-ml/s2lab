"""
Topology Transition Entropy: Stylistic Coherence as Predictability of Surprise

Extends topology_transitions.md (Dec 13) to ask:
  How *predictable* is each poet's sequence of surprise types?

For each poet we compute their personal 4x4 topology transition matrix,
then calculate the conditional entropy H(next_topo | current_topo).

  - Low entropy => poet's surprise sequences are stereotyped (predictable style)
  - High entropy => poet switches topology types unpredictably (varied surprise)

Topologies: Ambush / Binary Fork / Semantic Fog / Mixed
(defined identically to topology_transitions.py)

New metrics:
  1. Per-poet conditional transition entropy (the main new measure)
  2. Per-source entropy: H(next | Ambush), H(next | Fog), etc.
  3. "Coherence rank": poets sorted from most→least topologically predictable
  4. Era-level aggregation: which literary movements show highest coherence?
  5. Entropy vs. Ambush% scatter: does high-ambush style come with more order?
  6. Stationary distribution per poet: what topology equilibrium does their
     Markov chain converge to?
"""

import json
import math
from collections import defaultdict


S2_THRESHOLD = 1.5
ENTROPY_THRESHOLD = 3.0
BINARY_THRESHOLD = 0.50
FOG_THRESHOLD = 0.35
MIN_EVENTS = 25   # require >=25 high-S2 events for per-poet entropy


def is_artifact(tok):
    if tok.get('p_newline', 0) > 0.30:
        return True
    t = tok.get('token', '').strip()
    return not t


def classify_topology(tok):
    entropy = tok.get('entropy', 0)
    alternatives = tok.get('alternatives', [])
    top2 = sum(a['prob'] for a in alternatives[:2]) if len(alternatives) >= 2 else 0
    if entropy <= ENTROPY_THRESHOLD:
        return 'ambush'
    elif top2 >= BINARY_THRESHOLD:
        return 'binary_fork'
    elif top2 < FOG_THRESHOLD:
        return 'semantic_fog'
    else:
        return 'mixed'


def row_entropy(row_dict, topo_types):
    """Shannon entropy of a probability distribution (row of transition matrix)."""
    h = 0.0
    for t in topo_types:
        p = row_dict.get(t, 0.0)
        if p > 0:
            h -= p * math.log2(p)
    return h


def conditional_entropy(trans_matrix, topo_types, weight_by_frequency=None):
    """
    H(next | current) = sum_from p(from) * H(next | from)
    If weight_by_frequency supplied, use it; else uniform over source types.
    """
    total_h = 0.0
    total_w = 0.0
    for from_t in topo_types:
        w = weight_by_frequency.get(from_t, 1.0) if weight_by_frequency else 1.0
        h = row_entropy(trans_matrix.get(from_t, {}), topo_types)
        total_h += w * h
        total_w += w
    return total_h / total_w if total_w > 0 else 0.0


def stationary_distribution(trans_matrix, topo_types, n_iter=1000):
    """
    Compute stationary distribution of a row-stochastic Markov chain
    via power iteration.
    """
    # start with uniform
    dist = {t: 1.0 / len(topo_types) for t in topo_types}
    for _ in range(n_iter):
        new_dist = {t: 0.0 for t in topo_types}
        for from_t in topo_types:
            row = trans_matrix.get(from_t, {})
            for to_t in topo_types:
                new_dist[to_t] += dist[from_t] * row.get(to_t, 0.0)
        dist = new_dist
    return dist


def build_trans_matrix(counts, topo_types):
    """Row-normalize transition counts to probabilities."""
    matrix = {}
    for from_t in topo_types:
        total = sum(counts.get(from_t, {}).values())
        if total == 0:
            matrix[from_t] = {t: 0.0 for t in topo_types}
        else:
            matrix[from_t] = {
                to_t: counts[from_t].get(to_t, 0) / total
                for to_t in topo_types
            }
    return matrix


def main():
    with open('results/corpus_results.json') as f:
        corpus = json.load(f)

    topo_types = ['ambush', 'binary_fork', 'semantic_fog', 'mixed']

    # Per-poet data: transition counts + topology frequency counts
    poet_trans_counts = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    poet_topo_counts  = defaultdict(lambda: defaultdict(int))
    poet_era          = {}   # author -> era

    # Era data
    era_trans_counts = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    era_topo_counts  = defaultdict(lambda: defaultdict(int))

    poems_used = 0

    for poem in corpus:
        lang = poem['metadata'].get('language', 'en')
        if lang not in ('en', 'english', ''):
            continue
        tokens = poem['tokens']
        if len(tokens) < 20:
            continue

        author = poem['metadata'].get('author', 'Unknown')
        era    = poem['metadata'].get('era', 'unknown')
        poet_era[author] = era

        # Collect high-S2 topology sequence for this poem
        events = []
        for tok in tokens:
            if is_artifact(tok) or tok.get('s2', 0) < S2_THRESHOLD:
                continue
            events.append(classify_topology(tok))

        if len(events) < 4:
            continue
        poems_used += 1

        for t in events:
            poet_topo_counts[author][t] += 1
            era_topo_counts[era][t] += 1

        for j in range(len(events) - 1):
            poet_trans_counts[author][events[j]][events[j+1]] += 1
            era_trans_counts[era][events[j]][events[j+1]] += 1

    # --- Per-poet entropy analysis ---
    poet_results = []
    for author, counts in poet_trans_counts.items():
        total_events = sum(poet_topo_counts[author].values())
        if total_events < MIN_EVENTS:
            continue

        total_transitions = sum(
            cnt for row in counts.values() for cnt in row.values()
        )
        if total_transitions < 10:
            continue

        matrix = build_trans_matrix(counts, topo_types)
        freq = {t: poet_topo_counts[author][t] / total_events for t in topo_types}

        # Conditional entropy (frequency-weighted)
        cond_h = conditional_entropy(matrix, topo_types, weight_by_frequency=freq)

        # Per-source entropies
        per_source_h = {}
        for from_t in topo_types:
            n_from = sum(counts.get(from_t, {}).values())
            if n_from >= 5:
                per_source_h[from_t] = row_entropy(matrix[from_t], topo_types)
            else:
                per_source_h[from_t] = None   # too few to estimate

        # Stationary distribution
        stationary = stationary_distribution(matrix, topo_types)

        # Dominant transition (most probable next topo unconditionally)
        all_transitions = {}
        for from_t, to_dict in counts.items():
            for to_t, cnt in to_dict.items():
                all_transitions[f"{from_t}->{to_t}"] = cnt
        dom_trans = max(all_transitions, key=all_transitions.get) if all_transitions else "—"

        ambush_pct = 100 * freq.get('ambush', 0)
        fog_pct    = 100 * freq.get('semantic_fog', 0)
        era        = poet_era.get(author, 'unknown')

        poet_results.append({
            'author':           author,
            'era':              era,
            'total_events':     total_events,
            'cond_entropy':     round(cond_h, 4),
            'ambush_pct':       round(ambush_pct, 2),
            'fog_pct':          round(fog_pct, 2),
            'per_source_h':     {k: round(v, 4) if v is not None else None
                                 for k, v in per_source_h.items()},
            'stationary':       {t: round(stationary[t], 4) for t in topo_types},
            'dominant_trans':   dom_trans,
        })

    poet_results.sort(key=lambda x: x['cond_entropy'])

    # --- Era-level entropy ---
    era_results = []
    for era, counts in era_trans_counts.items():
        total_events = sum(era_topo_counts[era].values())
        if total_events < 30:
            continue
        total_transitions = sum(c for row in counts.values() for c in row.values())
        if total_transitions < 15:
            continue
        matrix = build_trans_matrix(counts, topo_types)
        freq   = {t: era_topo_counts[era][t] / total_events for t in topo_types}
        cond_h = conditional_entropy(matrix, topo_types, weight_by_frequency=freq)
        era_results.append({
            'era':          era,
            'total_events': total_events,
            'cond_entropy': round(cond_h, 4),
            'ambush_pct':   round(100 * freq.get('ambush', 0), 2),
            'fog_pct':      round(100 * freq.get('semantic_fog', 0), 2),
        })
    era_results.sort(key=lambda x: x['cond_entropy'])

    # --- Global reference entropy (using overall transition matrix) ---
    # Load from previous result
    try:
        with open('results/topology_transitions.json') as f:
            prev = json.load(f)
        global_matrix = prev['transition_matrix']
        global_baseline = prev['baseline_frequencies']
        global_cond_h = conditional_entropy(
            global_matrix, topo_types,
            weight_by_frequency=global_baseline
        )
    except Exception:
        global_cond_h = None

    # --- Entropy vs ambush% correlation (Pearson r) ---
    pairs = [(r['ambush_pct'], r['cond_entropy']) for r in poet_results]
    if len(pairs) >= 5:
        xs = [p[0] for p in pairs]
        ys = [p[1] for p in pairs]
        n  = len(xs)
        mx = sum(xs) / n
        my = sum(ys) / n
        num   = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        denom = math.sqrt(sum((x - mx)**2 for x in xs) *
                          sum((y - my)**2 for y in ys))
        entropy_ambush_corr = round(num / denom, 4) if denom > 0 else 0.0
    else:
        entropy_ambush_corr = None

    # --- Summary stats ---
    entropies = [r['cond_entropy'] for r in poet_results]
    entropy_mean = round(sum(entropies) / len(entropies), 4) if entropies else 0
    entropy_std  = round(
        math.sqrt(sum((e - entropy_mean)**2 for e in entropies) / len(entropies)), 4
    ) if len(entropies) > 1 else 0

    results = {
        'poems_analyzed':        poems_used,
        'poets_with_data':       len(poet_results),
        'global_cond_entropy':   round(global_cond_h, 4) if global_cond_h else None,
        'entropy_mean':          entropy_mean,
        'entropy_std':           entropy_std,
        'entropy_ambush_corr':   entropy_ambush_corr,
        'max_possible_entropy':  round(math.log2(len(topo_types)), 4),
        'poet_results':          poet_results,
        'era_results':           era_results,
    }

    with open('results/topology_transition_entropy.json', 'w') as f:
        json.dump(results, f, indent=2)

    # --- Print report ---
    max_h = math.log2(len(topo_types))
    print(f"Poems analyzed: {poems_used}")
    print(f"Poets with ≥{MIN_EVENTS} events: {len(poet_results)}")
    print(f"Maximum possible entropy (uniform over 4 topologies): {max_h:.4f} bits")
    if global_cond_h is not None:
        print(f"Global conditional transition entropy (baseline): {global_cond_h:.4f} bits")
    print(f"Poet entropy mean ± std: {entropy_mean:.4f} ± {entropy_std:.4f} bits")
    if entropy_ambush_corr is not None:
        print(f"Pearson r (entropy vs ambush%): {entropy_ambush_corr:.4f}")

    print(f"\n{'='*72}")
    print("POETS RANKED BY CONDITIONAL TRANSITION ENTROPY (low = coherent)")
    print(f"{'='*72}")
    print(f"  {'Author':<35} {'Era':<20} {'H(trans)':>9}  {'Ambush%':>8}  {'Fog%':>6}  {'DomTrans'}")
    for r in poet_results:
        print(f"  {r['author'][:34]:<35} {r['era'][:19]:<20} "
              f"{r['cond_entropy']:>9.4f}  {r['ambush_pct']:>7.1f}%  "
              f"{r['fog_pct']:>5.1f}%  {r['dominant_trans']}")

    print(f"\n{'='*72}")
    print("ERA-LEVEL TOPOLOGY TRANSITION ENTROPY")
    print(f"{'='*72}")
    print(f"  {'Era':<30} {'Events':>7}  {'H(trans)':>9}  {'Ambush%':>8}  {'Fog%':>6}")
    for r in era_results:
        print(f"  {r['era'][:29]:<30} {r['total_events']:>7}  "
              f"{r['cond_entropy']:>9.4f}  {r['ambush_pct']:>7.1f}%  "
              f"{r['fog_pct']:>5.1f}%")

    print(f"\n{'='*72}")
    print("PER-SOURCE ENTROPY (how predictable is what follows EACH topology?)")
    print(f"{'='*72}")
    # Aggregate per-source entropies across poets
    source_h_vals = defaultdict(list)
    for r in poet_results:
        for t in topo_types:
            v = r['per_source_h'].get(t)
            if v is not None:
                source_h_vals[t].append(v)
    for t in topo_types:
        vals = source_h_vals[t]
        if vals:
            avg = sum(vals) / len(vals)
            print(f"  After {t:<15}: avg H = {avg:.4f} bits  (n poets = {len(vals)})")

    print(f"\n{'='*72}")
    print("STATIONARY DISTRIBUTION: WHERE DO POET MARKOV CHAINS CONVERGE?")
    print(f"{'='*72}")
    # Show stationary for top 10 most coherent and top 10 least coherent
    print("  Most coherent (low entropy) poets → stationary distribution:")
    for r in poet_results[:5]:
        s = r['stationary']
        print(f"    {r['author'][:30]:<30} H={r['cond_entropy']:.3f}  "
              f"Amb:{s['ambush']:.2f} Fork:{s['binary_fork']:.2f} "
              f"Fog:{s['semantic_fog']:.2f} Mix:{s['mixed']:.2f}")
    print("  Least coherent (high entropy) poets → stationary distribution:")
    for r in poet_results[-5:]:
        s = r['stationary']
        print(f"    {r['author'][:30]:<30} H={r['cond_entropy']:.3f}  "
              f"Amb:{s['ambush']:.2f} Fork:{s['binary_fork']:.2f} "
              f"Fog:{s['semantic_fog']:.2f} Mix:{s['mixed']:.2f}")

    print("\nDone. Results saved to results/topology_transition_entropy.json")
    return results


if __name__ == '__main__':
    main()
