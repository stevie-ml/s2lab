"""
Topology Transitions: The Markov Chain of Poetic Surprise Types

Builds on bifurcation_topology.md (Dec 12) and topology_recovery_curves.md (Dec 13).

Each high-S2 token in a poem is classified as one of:
  - Ambush     (entropy <= 3.0 bits: confident prediction reversed)
  - Binary Fork (top-2 prob >= 0.50: poet stepped between two clear alternatives)
  - Semantic Fog (top-2 prob < 0.35: genuinely open territory)
  - Mixed       (between Fork and Fog thresholds)

New question: Within a poem's sequence of high-S2 events, do certain topologies
tend to FOLLOW others? Is there a Markov structure to the surprise type sequence?

Hypotheses:
  H1 (Contrast): Ambush follows Fog — a focused expectation emerges after open territory,
     then is reversed. The poem uses fog to build confidence, then attacks.
  H2 (Momentum): Fog follows Fog — once a poem is in open semantic territory, it tends to stay.
  H3 (Reset): Any type follows Ambush equally — an ambush dissolves context and
     "resets" the prediction space to randomness.
  H4 (Gradient): The mix of types changes across a poem's arc — more Fog early,
     more Ambush late (as context accumulates).

Additional question: Do poets have characteristic topology transition SIGNATURES?
"""

import json
from collections import defaultdict
import statistics
import math

STANZA_BREAK_TOKENS = {'\n', '\n\n', '<newline>', 'Ċ', 'ĊĊ'}

S2_THRESHOLD = 1.5
ENTROPY_THRESHOLD = 3.0
BINARY_THRESHOLD = 0.50
FOG_THRESHOLD = 0.35

MIN_HIGH_S2_IN_POEM = 4  # minimum high-S2 events to include a poem


def is_artifact(tok):
    if tok.get('p_newline', 0) > 0.30:
        return True
    t = tok.get('token', '').strip()
    if not t or t in STANZA_BREAK_TOKENS:
        return True
    return False


def classify_topology(tok_data: dict) -> str:
    entropy = tok_data.get('entropy', 0)
    alternatives = tok_data.get('alternatives', [])
    top2_prob = sum(a['prob'] for a in alternatives[:2]) if len(alternatives) >= 2 else 0

    if entropy <= ENTROPY_THRESHOLD:
        return 'ambush'
    elif top2_prob >= BINARY_THRESHOLD:
        return 'binary_fork'
    elif top2_prob < FOG_THRESHOLD:
        return 'semantic_fog'
    else:
        return 'mixed'


def main():
    with open('results/corpus_results.json') as f:
        corpus = json.load(f)

    # Transition counts: from_type -> to_type -> count
    transitions = defaultdict(lambda: defaultdict(int))
    # Also track: transitions by relative_poem_position (normalized 0–1)
    # for the "gradient" hypothesis
    topo_by_position = defaultdict(list)  # 'early'/'mid'/'late' -> [topology]

    # Per-poet transition matrices
    poet_transitions = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    poet_topo_counts = defaultdict(lambda: defaultdict(int))

    poems_analyzed = 0
    total_sequences = 0
    all_poem_sequences = []  # for overall stats

    for poem in corpus:
        lang = poem['metadata'].get('language', 'en')
        if lang not in ('en', 'english', ''):
            continue

        tokens = poem['tokens']
        n_tokens = len(tokens)
        if n_tokens < 20:
            continue

        # Collect high-S2 events in this poem (position + topology)
        high_s2_events = []
        for i, tok in enumerate(tokens):
            if is_artifact(tok):
                continue
            if tok.get('s2', 0) >= S2_THRESHOLD:
                topo = classify_topology(tok)
                rel_pos = i / max(1, n_tokens - 1)
                high_s2_events.append({
                    'position': i,
                    'rel_pos': rel_pos,
                    'topology': topo,
                    's2': tok.get('s2', 0),
                    'entropy': tok.get('entropy', 0),
                })

        if len(high_s2_events) < MIN_HIGH_S2_IN_POEM:
            continue

        poems_analyzed += 1
        all_poem_sequences.append([e['topology'] for e in high_s2_events])
        author = poem['metadata'].get('author', 'Unknown')

        # Build transitions
        for j in range(len(high_s2_events) - 1):
            from_t = high_s2_events[j]['topology']
            to_t = high_s2_events[j + 1]['topology']
            transitions[from_t][to_t] += 1
            poet_transitions[author][from_t][to_t] += 1
            total_sequences += 1

        # Track position gradient
        for event in high_s2_events:
            rp = event['rel_pos']
            poet_topo_counts[author][event['topology']] += 1
            if rp < 0.33:
                topo_by_position['early'].append(event['topology'])
            elif rp < 0.67:
                topo_by_position['mid'].append(event['topology'])
            else:
                topo_by_position['late'].append(event['topology'])

    # --- Compute transition matrix ---
    topo_types = ['ambush', 'binary_fork', 'semantic_fog', 'mixed']

    # Row-normalize (what follows X?)
    trans_matrix = {}
    for from_t in topo_types:
        total_from = sum(transitions[from_t].values())
        if total_from == 0:
            trans_matrix[from_t] = {t: 0.0 for t in topo_types}
            continue
        trans_matrix[from_t] = {
            to_t: transitions[from_t][to_t] / total_from
            for to_t in topo_types
        }

    # --- Overall topology frequency (baseline) ---
    all_topos = []
    for seqs in all_poem_sequences:
        all_topos.extend(seqs)
    baseline = {t: all_topos.count(t) / len(all_topos) if all_topos else 0 for t in topo_types}

    # --- Transition deviation from baseline ---
    # For each (from, to), compute observed% - baseline%
    # Positive = more likely to follow than chance; negative = less likely
    trans_deviation = {}
    for from_t in topo_types:
        trans_deviation[from_t] = {}
        for to_t in topo_types:
            observed = trans_matrix[from_t].get(to_t, 0)
            expected = baseline.get(to_t, 0)
            trans_deviation[from_t][to_t] = observed - expected

    # --- Position gradient ---
    def pos_pct(position_key, topo):
        lst = topo_by_position[position_key]
        if not lst:
            return 0
        return 100 * lst.count(topo) / len(lst)

    # --- Self-transition rate (momentum) ---
    self_trans = {}
    for from_t in topo_types:
        total = sum(transitions[from_t].values())
        self_trans[from_t] = transitions[from_t][from_t] / total if total > 0 else 0

    # --- Per-poet dominant transition signature ---
    poet_sigs = []
    for author, ptrans in poet_transitions.items():
        total_events = sum(poet_topo_counts[author].values())
        if total_events < 20:
            continue
        # Find the most common transition for this poet
        all_pt = {}
        for from_t, to_dict in ptrans.items():
            for to_t, cnt in to_dict.items():
                all_pt[f"{from_t}->{to_t}"] = cnt
        total_pt = sum(all_pt.values())
        if total_pt < 10:
            continue
        top_trans = max(all_pt.items(), key=lambda x: x[1])
        ambush_pct = 100 * poet_topo_counts[author].get('ambush', 0) / total_events
        fog_pct = 100 * poet_topo_counts[author].get('semantic_fog', 0) / total_events
        # Characteristic: ambush->fog or fog->ambush transition rate
        ambush_to_fog = 100 * ptrans.get('ambush', {}).get('semantic_fog', 0) / max(1, sum(ptrans.get('ambush', {}).values()))
        fog_to_ambush = 100 * ptrans.get('semantic_fog', {}).get('ambush', 0) / max(1, sum(ptrans.get('semantic_fog', {}).values()))
        poet_sigs.append({
            'author': author,
            'total_events': total_events,
            'ambush_pct': ambush_pct,
            'fog_pct': fog_pct,
            'ambush_to_fog': ambush_to_fog,
            'fog_to_ambush': fog_to_ambush,
            'top_transition': top_trans[0],
        })
    poet_sigs.sort(key=lambda x: -x['total_events'])

    # --- First-to-last topology profile (poem arc) ---
    # For poems with >=6 events, compare topology of first vs last 3 events
    first_last_counts = {
        'first': defaultdict(int),
        'last': defaultdict(int),
    }
    for seq in all_poem_sequences:
        if len(seq) >= 6:
            for t in seq[:3]:
                first_last_counts['first'][t] += 1
            for t in seq[-3:]:
                first_last_counts['last'][t] += 1

    def normalize(d):
        total = sum(d.values())
        return {k: v / total for k, v in d.items()} if total else {}

    first_norm = normalize(first_last_counts['first'])
    last_norm = normalize(first_last_counts['last'])

    # --- Output ---
    results = {
        'poems_analyzed': poems_analyzed,
        'total_transitions': total_sequences,
        'baseline_frequencies': baseline,
        'transition_matrix': trans_matrix,
        'transition_deviation': trans_deviation,
        'self_transition_rates': self_trans,
        'position_gradient': {
            pos: {t: pos_pct(pos, t) for t in topo_types}
            for pos in ['early', 'mid', 'late']
        },
        'position_counts': {
            pos: len(topo_by_position[pos])
            for pos in ['early', 'mid', 'late']
        },
        'first_vs_last_arc': {
            'first_3_events': first_norm,
            'last_3_events': last_norm,
        },
        'poet_signatures': poet_sigs[:25],
    }

    with open('results/topology_transitions.json', 'w') as f:
        json.dump(results, f, indent=2)

    # --- Print report ---
    print(f"Poems analyzed: {poems_analyzed}")
    print(f"Total topology transitions tracked: {total_sequences}")
    print(f"\nBaseline topology frequencies (independent events):")
    for t in topo_types:
        print(f"  {t:<15} {100*baseline[t]:>6.1f}%")

    print(f"\n=== TRANSITION MATRIX (row=from, col=to) ===")
    print(f"{'From \\ To':<18}", end='')
    for t in topo_types:
        print(f"  {t[:7]:>8}", end='')
    print()
    for from_t in topo_types:
        print(f"  {from_t:<16}", end='')
        for to_t in topo_types:
            pct = 100 * trans_matrix[from_t].get(to_t, 0)
            print(f"  {pct:>8.1f}%", end='')
        print()

    print(f"\n=== DEVIATION FROM BASELINE (observed - expected) ===")
    print(f"{'From \\ To':<18}", end='')
    for t in topo_types:
        print(f"  {t[:7]:>8}", end='')
    print()
    for from_t in topo_types:
        print(f"  {from_t:<16}", end='')
        for to_t in topo_types:
            dev = trans_deviation[from_t].get(to_t, 0)
            sign = '+' if dev >= 0 else ''
            print(f"  {sign}{100*dev:>7.1f}%", end='')
        print()

    print(f"\n=== SELF-TRANSITION RATES (topology persistence) ===")
    for t in topo_types:
        pct = 100 * self_trans.get(t, 0)
        base_pct = 100 * baseline.get(t, 0)
        excess = pct - base_pct
        sign = '+' if excess >= 0 else ''
        print(f"  {t:<15} self: {pct:>5.1f}%  (baseline: {base_pct:.1f}%, excess: {sign}{excess:.1f}%)")

    print(f"\n=== POSITION GRADIENT ===")
    print(f"  {'Topology':<15} {'Early (0-33%)':>14} {'Mid (33-67%)':>13} {'Late (67-100%)':>15}")
    for t in topo_types:
        early = results['position_gradient']['early'][t]
        mid = results['position_gradient']['mid'][t]
        late = results['position_gradient']['late'][t]
        print(f"  {t:<15} {early:>13.1f}%  {mid:>12.1f}%  {late:>14.1f}%")
    print(f"  (N events: early={results['position_counts']['early']}, mid={results['position_counts']['mid']}, late={results['position_counts']['late']})")

    print(f"\n=== POEM ARC: FIRST 3 vs LAST 3 HIGH-S2 EVENTS ===")
    print(f"  {'Topology':<15} {'First 3':>9} {'Last 3':>8} {'Δ':>8}")
    for t in topo_types:
        f_pct = 100 * first_norm.get(t, 0)
        l_pct = 100 * last_norm.get(t, 0)
        delta = l_pct - f_pct
        sign = '+' if delta >= 0 else ''
        print(f"  {t:<15} {f_pct:>8.1f}%  {l_pct:>7.1f}%  {sign}{delta:>6.1f}%")

    print(f"\n=== TOP POET TOPOLOGY SIGNATURES (ranked by total events) ===")
    print(f"  {'Author':<35} {'Events':>7}  {'Ambush%':>8}  {'Fog%':>6}  {'A→F%':>7}  {'F→A%':>7}  {'Top Transition'}")
    for sig in poet_sigs[:20]:
        print(f"  {sig['author'][:34]:<35} {sig['total_events']:>7}  "
              f"{sig['ambush_pct']:>7.1f}%  {sig['fog_pct']:>5.1f}%  "
              f"{sig['ambush_to_fog']:>6.1f}%  {sig['fog_to_ambush']:>6.1f}%  "
              f"{sig['top_transition']}")

    print("\nDone.")
    return results


if __name__ == '__main__':
    main()
