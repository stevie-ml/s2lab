"""
Terminal Topology: The Information-Theoretic Signature of Poetic Closure

Builds on topology_transitions.md (Dec 13) which showed Ambush events DOUBLE
in frequency from the first third to the last third of poems globally.

New question: What topological type does the FINAL high-S2 event take?
Is "closing on Ambush" a signature of poetic closure? Does it differ by era,
form, or the poem's overall S2 profile?

Hypothesis: Poems preferentially close with Ambush (entropy-low reversal) rather
than Semantic Fog (open indeterminacy). The final S2 spike is a "confident reversal"
— the poet asserts a surprising specific choice precisely at the point of closure.
"""

import json
from collections import defaultdict, Counter
import statistics
import math

S2_THRESHOLD = 1.5
ENTROPY_THRESHOLD = 3.0
BINARY_THRESHOLD = 0.50
FOG_THRESHOLD = 0.35
MIN_EVENTS = 3  # minimum qualifying events to include a poem

STANZA_BREAK_TOKENS = {'\n', '\n\n', '<newline>', 'Ċ', 'ĊĊ'}

ERA_LABEL = {
    'romantic': 'Romantic',
    'modernist': 'Modernist',
    'victorian': 'Victorian',
    '19th_century': '19th-century',
    'new_york_school': 'New York School',
    'contemporary': 'Contemporary',
    'confessional': 'Confessional',
    'beat': 'Beat',
    'imagist': 'Imagist',
    'harlem_renaissance': 'Harlem Renaissance',
    'language': 'Language',
    'mid_century': 'Mid-century',
    'haiku': 'Haiku',
    'oulipo': 'Oulipo',
    'early_modern': 'Early Modern',
    'prose_poetry': 'Prose Poetry',
    'ghazal': 'Ghazal',
    'dramatic_monologue': 'Dramatic Monologue',
    'war_poetry': 'War Poetry',
    'surrealist': 'Surrealist',
    'metaphysical': 'Metaphysical',
    '18th_century': '18th-century',
    'biblical': 'Biblical',
    'fixed_form': 'Fixed Form',
    'ekphrastic': 'Ekphrastic',
    'found_poetry': 'Found Poetry',
}

# Forms we consider "closed" (have a formal ending-point built-in)
CLOSED_FORMS = {
    'haiku', 'ghazal', 'villanelle', 'fixed_form', 'limerick',
    'clerihew', 'sonnet', 'triolet', 'rondeau', 'pantoum', 'double_dactyl'
}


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


def get_top_alternative(tok_data: dict) -> str:
    alts = tok_data.get('alternatives', [])
    return alts[0]['token'].strip() if alts else ''


def main():
    with open('results/corpus_results.json') as f:
        corpus = json.load(f)

    # For each poem: classify all high-S2 tokens by topology, then
    # record first, last, and "terminal surprise" characteristics.
    poems_analyzed = 0

    terminal_topology_counts = Counter()
    opening_topology_counts = Counter()

    # For transition: opening -> terminal
    arc_transitions = Counter()  # (opening_topo, terminal_topo)

    # By era
    era_terminal = defaultdict(Counter)
    era_opening = defaultdict(Counter)

    # By is_closed_form
    form_terminal = {'closed': Counter(), 'open': Counter()}

    # Terminal event data: token, suppressed, s2, era, author, title
    terminal_events = []
    opening_events = []

    # Per-poem arc: list of topology labels (first→last)
    arc_data = []

    for poem in corpus:
        meta = poem['metadata']
        if meta.get('language', 'en') != 'en':
            continue

        tokens = poem.get('tokens', [])
        # Filter to qualifying high-S2, non-artifact tokens
        high_s2_tokens = [
            t for t in tokens
            if t.get('s2', 0) >= S2_THRESHOLD and not is_artifact(t)
        ]

        if len(high_s2_tokens) < MIN_EVENTS:
            continue

        era = meta.get('era', 'unknown')
        author = meta.get('author', 'Unknown')
        title = meta.get('title', 'Untitled')
        is_closed = era in CLOSED_FORMS

        # Classify each qualifying token's topology
        topo_sequence = [(t, classify_topology(t)) for t in high_s2_tokens]

        opening_tok, opening_topo = topo_sequence[0]
        terminal_tok, terminal_topo = topo_sequence[-1]

        # Positional gradient: tercile breakdown
        n = len(topo_sequence)
        early = [tp for _, tp in topo_sequence[:max(1, n // 3)]]
        late = [tp for _, tp in topo_sequence[max(1, 2 * n // 3):]]

        arc_data.append({
            'title': title,
            'author': author,
            'era': era,
            'n_events': n,
            'opening_topo': opening_topo,
            'terminal_topo': terminal_topo,
            'early_ambush_pct': 100 * early.count('ambush') / len(early) if early else 0,
            'late_ambush_pct': 100 * late.count('ambush') / len(late) if late else 0,
            'ambush_escalation': (100 * late.count('ambush') / len(late) if late else 0)
                                 - (100 * early.count('ambush') / len(early) if early else 0),
            'terminal_s2': terminal_tok.get('s2', 0),
            'terminal_token': terminal_tok.get('token', '').strip(),
            'terminal_suppressed': get_top_alternative(terminal_tok),
            'terminal_entropy': terminal_tok.get('entropy', 0),
            'opening_s2': opening_tok.get('s2', 0),
            'avg_s2': sum(t.get('s2', 0) for t in high_s2_tokens) / n,
        })

        terminal_topology_counts[terminal_topo] += 1
        opening_topology_counts[opening_topo] += 1
        arc_transitions[(opening_topo, terminal_topo)] += 1
        era_terminal[era][terminal_topo] += 1
        era_opening[era][opening_topo] += 1

        form_key = 'closed' if is_closed else 'open'
        form_terminal[form_key][terminal_topo] += 1

        terminal_events.append({
            'author': author,
            'title': title,
            'era': era,
            'topo': terminal_topo,
            'token': terminal_tok.get('token', '').strip(),
            'suppressed': get_top_alternative(terminal_tok),
            's2': terminal_tok.get('s2', 0),
            'entropy': terminal_tok.get('entropy', 0),
            'position': terminal_tok.get('position', 0),
            'n_tokens': len(tokens),
        })

        poems_analyzed += 1

    total = poems_analyzed
    print(f"Poems analyzed: {total}")

    # --- Global terminal vs opening ---
    topo_order = ['ambush', 'binary_fork', 'semantic_fog', 'mixed']
    print("\n=== GLOBAL TOPOLOGY: TERMINAL vs OPENING ===")
    print(f"{'':20s} {'Terminal':>12s} {'Opening':>12s} {'Δ':>8s}")
    for tp in topo_order:
        t_pct = 100 * terminal_topology_counts[tp] / total
        o_pct = 100 * opening_topology_counts[tp] / total
        print(f"  {tp:18s} {t_pct:>11.1f}% {o_pct:>11.1f}% {t_pct - o_pct:>+7.1f}%")

    # --- Ambush at terminal vs expected ---
    expected_ambush = sum(
        1 for p in arc_data for tp in [p['opening_topo']] if tp == 'ambush'
    ) / total  # use opening as null
    terminal_ambush_pct = 100 * terminal_topology_counts['ambush'] / total
    print(f"\n  Terminal ambush rate: {terminal_ambush_pct:.1f}%")
    print(f"  Opening ambush rate:  {100 * opening_topology_counts['ambush'] / total:.1f}%")
    print(f"  Overall ambush rate (baseline from topology_transitions): ~6.7%")

    # --- Opening → Terminal arc transitions ---
    print("\n=== OPENING → TERMINAL ARC TRANSITION MATRIX ===")
    print(f"  (What topology does a poem END with, given how it OPENS?)")
    print(f"\n  {'From\\To':18s}", end='')
    for tp in topo_order:
        print(f"  {tp[:10]:>10s}", end='')
    print()
    for from_tp in topo_order:
        row_total = sum(arc_transitions[(from_tp, to_tp)] for to_tp in topo_order)
        if row_total == 0:
            continue
        print(f"  {from_tp:18s}", end='')
        for to_tp in topo_order:
            pct = 100 * arc_transitions[(from_tp, to_tp)] / row_total
            print(f"  {pct:>9.1f}%", end='')
        print(f"  (n={row_total})")

    # --- Era-level terminal ambush rate ---
    print("\n=== TERMINAL AMBUSH RATE BY ERA ===")
    era_rows = []
    for era, counter in era_terminal.items():
        n_era = sum(counter.values())
        if n_era < 3:
            continue
        ambush_pct = 100 * counter.get('ambush', 0) / n_era
        fog_pct = 100 * counter.get('semantic_fog', 0) / n_era
        avg_esc = statistics.mean(
            p['ambush_escalation'] for p in arc_data if p['era'] == era
        ) if any(p['era'] == era for p in arc_data) else 0
        era_rows.append((ambush_pct, era, n_era, fog_pct, avg_esc))

    era_rows.sort(reverse=True)
    print(f"  {'Era':28s} {'n':>4s} {'Term Ambush%':>14s} {'Term Fog%':>10s} {'ΔAmbush arc':>12s}")
    for ambush_pct, era, n, fog_pct, avg_esc in era_rows:
        label = ERA_LABEL.get(era, era)
        print(f"  {label:28s} {n:>4d}  {ambush_pct:>12.1f}%  {fog_pct:>8.1f}%  {avg_esc:>+10.1f}%")

    # --- Closed vs open forms ---
    print("\n=== CLOSED FORMS vs OPEN FORMS: TERMINAL TOPOLOGY ===")
    for form_key in ['closed', 'open']:
        counter = form_terminal[form_key]
        n_form = sum(counter.values())
        if n_form == 0:
            continue
        a_pct = 100 * counter.get('ambush', 0) / n_form
        f_pct = 100 * counter.get('semantic_fog', 0) / n_form
        print(f"  {form_key.upper():8s} (n={n_form:3d}): Ambush={a_pct:.1f}%  Fog={f_pct:.1f}%")

    # --- Escalation leaders: poems where Ambush rate rises most from early→late ---
    escalators = sorted(arc_data, key=lambda x: -x['ambush_escalation'])
    print("\n=== TOP ESCALATORS: Poems with greatest Ambush rise (early→late) ===")
    for p in escalators[:10]:
        print(f"  {p['author']:25s} {p['title'][:35]:35s} "
              f"early={p['early_ambush_pct']:4.1f}% → late={p['late_ambush_pct']:4.1f}%  "
              f"Δ={p['ambush_escalation']:+.1f}%")

    # --- Terminal ambush events: what token was chosen vs suppressed ---
    terminal_ambush_events = [e for e in terminal_events if e['topo'] == 'ambush']
    terminal_ambush_events.sort(key=lambda x: -x['s2'])
    print(f"\n=== TOP TERMINAL AMBUSH EVENTS (n={len(terminal_ambush_events)}) ===")
    print(f"  {'Author':22s} {'Title':30s} {'Token':12s} {'Suppressed':12s} {'S2':>7s}")
    for e in terminal_ambush_events[:20]:
        print(f"  {e['author']:22s} {e['title'][:28]:30s} "
              f"'{e['token']:10s}' (vs '{e['suppressed']:10s}') {e['s2']:>7.2f}")

    # --- Fog-terminal events (open ending): what token? ---
    terminal_fog_events = [e for e in terminal_events if e['topo'] == 'semantic_fog']
    terminal_fog_events.sort(key=lambda x: -x['s2'])
    print(f"\n=== TOP TERMINAL FOG EVENTS (n={len(terminal_fog_events)}) ===")
    print(f"  {'Author':22s} {'Title':30s} {'Token':12s} {'S2':>7s}")
    for e in terminal_fog_events[:15]:
        print(f"  {e['author']:22s} {e['title'][:28]:30s} "
              f"'{e['token']:10s}'  {e['s2']:>7.2f}")

    # --- Terminal s2 vs poem avg s2 ---
    terminal_s2_values = [p['terminal_s2'] for p in arc_data]
    avg_s2_values = [p['avg_s2'] for p in arc_data]
    # Correlation
    n = len(terminal_s2_values)
    mean_t = statistics.mean(terminal_s2_values)
    mean_a = statistics.mean(avg_s2_values)
    cov = sum((terminal_s2_values[i] - mean_t) * (avg_s2_values[i] - mean_a)
              for i in range(n)) / n
    std_t = statistics.stdev(terminal_s2_values)
    std_a = statistics.stdev(avg_s2_values)
    r = cov / (std_t * std_a) if std_t > 0 and std_a > 0 else 0

    print(f"\n=== TERMINAL S2 vs POEM AVERAGE S2 ===")
    print(f"  Mean terminal S2:   {mean_t:.3f}")
    print(f"  Mean poem avg S2:   {mean_a:.3f}")
    print(f"  Correlation r:      {r:.3f}")
    print(f"  Poems where terminal S2 > avg S2: "
          f"{sum(1 for p in arc_data if p['terminal_s2'] > p['avg_s2'])} / {n} "
          f"({100 * sum(1 for p in arc_data if p['terminal_s2'] > p['avg_s2']) / n:.0f}%)")

    # Save results
    result = {
        'poems_analyzed': poems_analyzed,
        'terminal_topology_counts': dict(terminal_topology_counts),
        'opening_topology_counts': dict(opening_topology_counts),
        'arc_transitions': {f"{k[0]}->{k[1]}": v for k, v in arc_transitions.items()},
        'era_terminal_ambush': {
            era: {
                'n': sum(c.values()),
                'ambush_pct': 100 * c.get('ambush', 0) / sum(c.values()),
                'fog_pct': 100 * c.get('semantic_fog', 0) / sum(c.values()),
            }
            for era, c in era_terminal.items() if sum(c.values()) >= 3
        },
        'form_terminal': {k: dict(v) for k, v in form_terminal.items()},
        'global_ambush_terminal_pct': 100 * terminal_topology_counts['ambush'] / total,
        'global_ambush_opening_pct': 100 * opening_topology_counts['ambush'] / total,
        'terminal_s2_mean': mean_t,
        'avg_s2_mean': mean_a,
        'terminal_vs_avg_correlation': r,
        'pct_terminal_exceeds_avg': 100 * sum(
            1 for p in arc_data if p['terminal_s2'] > p['avg_s2']
        ) / n,
        'top_escalators': [
            {'author': p['author'], 'title': p['title'], 'era': p['era'],
             'ambush_escalation': p['ambush_escalation'],
             'early_ambush': p['early_ambush_pct'], 'late_ambush': p['late_ambush_pct']}
            for p in escalators[:20]
        ],
        'top_terminal_ambush_events': terminal_ambush_events[:25],
        'top_terminal_fog_events': terminal_fog_events[:15],
        'arc_data_sample': sorted(arc_data, key=lambda x: -abs(x['ambush_escalation']))[:30],
    }

    with open('results/terminal_topology.json', 'w') as f:
        json.dump(result, f, indent=2)
    print("\nSaved: results/terminal_topology.json")


if __name__ == '__main__':
    main()
