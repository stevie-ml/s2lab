"""
Topology Recovery Curves: How long does each type of surprise's effect persist?

After a high-S2 event classified by bifurcation topology
(Ambush / Binary Fork / Semantic Fog), how does entropy evolve
over the next 10 tokens? Does each topology leave a distinctive
"wake" in the model's uncertainty?

Builds on:
- bifurcation_topology.md (classification of surprise types)
- entropy_after_surprise_liberation_vs_anchoring.md (t+1 only)

New question: full temporal recovery curves t+1 through t+10,
stratified by topology type AND by the magnitude of S2.
"""

import json
from collections import defaultdict
import statistics

S2_THRESHOLD = 1.5
ENTROPY_THRESHOLD = 3.0
BINARY_THRESHOLD = 0.50
FOG_THRESHOLD = 0.35
WINDOW = 10  # tokens to look ahead


def is_stanza_artifact(tok: dict) -> bool:
    p_nl = tok.get('p_newline', 0)
    if p_nl > 0.30:
        return True
    t = tok.get('token', '')
    return t.strip() == '' or t in {'\n', '\n\n', '<newline>', 'Ċ', 'ĊĊ'}


def classify_topology(tok: dict) -> str:
    entropy = tok.get('entropy', 0)
    s2 = tok.get('s2', 0)
    if s2 <= S2_THRESHOLD:
        return 'low_s2'
    if is_stanza_artifact(tok):
        return 'artifact'
    alternatives = tok.get('alternatives', [])
    top2_prob = sum(a['prob'] for a in alternatives[:2]) if len(alternatives) >= 2 else 0
    if entropy < ENTROPY_THRESHOLD:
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

    # recovery_data[topology][lag] = list of entropies
    recovery = defaultdict(lambda: defaultdict(list))
    # Also track by S2 magnitude bucket: moderate (1.5-4), high (4-8), extreme (>8)
    recovery_by_magnitude = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))

    # Baseline entropy across all tokens
    all_entropies = []

    # Entropy at the event itself (t=0) by topology
    event_entropy = defaultdict(list)
    event_s2 = defaultdict(list)

    for poem in corpus:
        tokens = poem.get('tokens', [])
        if len(tokens) < WINDOW + 1:
            continue

        for i, tok in enumerate(tokens):
            entropy = tok.get('entropy', 0)
            all_entropies.append(entropy)

            s2 = tok.get('s2', 0)
            topo = classify_topology(tok)

            if topo in ('ambush', 'binary_fork', 'semantic_fog', 'mixed'):
                event_entropy[topo].append(entropy)
                event_s2[topo].append(s2)

                # Determine magnitude bucket
                if s2 < 4:
                    mag = 'moderate'
                elif s2 < 8:
                    mag = 'high'
                else:
                    mag = 'extreme'

                # Collect entropy for the next WINDOW tokens (skip artifacts)
                lag = 0
                j = i + 1
                while lag < WINDOW and j < len(tokens):
                    next_tok = tokens[j]
                    if not is_stanza_artifact(next_tok):
                        next_entropy = next_tok.get('entropy', 0)
                        recovery[topo][lag].append(next_entropy)
                        recovery_by_magnitude[topo][mag][lag].append(next_entropy)
                        lag += 1
                    j += 1

    baseline = statistics.mean(all_entropies) if all_entropies else 0
    baseline_std = statistics.stdev(all_entropies) if len(all_entropies) > 1 else 0

    # Build output
    results = {
        'baseline_entropy_mean': round(baseline, 4),
        'baseline_entropy_std': round(baseline_std, 4),
        'n_tokens_total': len(all_entropies),
    }

    topos = ['ambush', 'binary_fork', 'semantic_fog', 'mixed']
    topo_labels = {
        'ambush': 'Ambush',
        'binary_fork': 'Binary Fork',
        'semantic_fog': 'Semantic Fog',
        'mixed': 'Mixed',
    }

    curves = {}
    for topo in topos:
        n_events = len(event_entropy[topo])
        mean_event_entropy = statistics.mean(event_entropy[topo]) if event_entropy[topo] else 0
        mean_event_s2 = statistics.mean(event_s2[topo]) if event_s2[topo] else 0

        lags = []
        for lag in range(WINDOW):
            vals = recovery[topo][lag]
            if vals:
                lags.append({
                    'lag': lag + 1,
                    'mean_entropy': round(statistics.mean(vals), 4),
                    'n': len(vals),
                    'delta_from_baseline': round(statistics.mean(vals) - baseline, 4),
                })

        # Compute "half-life": lag at which delta_from_baseline crosses 50% of initial delta
        initial_delta = (lags[0]['delta_from_baseline'] if lags else 0)
        half_life = None
        if initial_delta != 0:
            for lag_data in lags[1:]:
                if abs(lag_data['delta_from_baseline']) <= abs(initial_delta) * 0.5:
                    half_life = lag_data['lag']
                    break

        curves[topo] = {
            'label': topo_labels[topo],
            'n_events': n_events,
            'mean_event_entropy_bits': round(mean_event_entropy, 4),
            'mean_event_s2_bits': round(mean_event_s2, 4),
            'initial_delta_bits': round(initial_delta, 4),
            'half_life_lags': half_life,
            'recovery_lags': lags,
        }

    results['curves'] = curves

    # Magnitude breakdown for Ambush only (most interesting)
    ambush_mag_curves = {}
    for mag in ('moderate', 'high', 'extreme'):
        lags = []
        for lag in range(WINDOW):
            vals = recovery_by_magnitude['ambush'][mag][lag]
            if vals:
                lags.append({
                    'lag': lag + 1,
                    'mean_entropy': round(statistics.mean(vals), 4),
                    'n': len(vals),
                    'delta_from_baseline': round(statistics.mean(vals) - baseline, 4),
                })
        ambush_mag_curves[mag] = lags
    results['ambush_by_magnitude'] = ambush_mag_curves

    # Fog magnitude curves too
    fog_mag_curves = {}
    for mag in ('moderate', 'high', 'extreme'):
        lags = []
        for lag in range(WINDOW):
            vals = recovery_by_magnitude['semantic_fog'][mag][lag]
            if vals:
                lags.append({
                    'lag': lag + 1,
                    'mean_entropy': round(statistics.mean(vals), 4),
                    'n': len(vals),
                    'delta_from_baseline': round(statistics.mean(vals) - baseline, 4),
                })
        fog_mag_curves[mag] = lags
    results['fog_by_magnitude'] = fog_mag_curves

    with open('results/topology_recovery_curves.json', 'w') as f:
        json.dump(results, f, indent=2)

    # Print key numbers
    print(f"Baseline entropy: {baseline:.4f} bits (±{baseline_std:.4f})")
    print(f"Total tokens: {len(all_entropies):,}")
    print()

    for topo in topos:
        c = curves[topo]
        print(f"=== {c['label']} (n={c['n_events']:,}) ===")
        print(f"  At event: entropy={c['mean_event_entropy_bits']:.2f} bits, mean S2={c['mean_event_s2_bits']:.2f}")
        print(f"  t+1 delta from baseline: {c['initial_delta_bits']:+.4f} bits")
        print(f"  Half-life: {c['half_life_lags']} lags")
        for ld in c['recovery_lags'][:6]:
            print(f"    t+{ld['lag']}: {ld['mean_entropy']:.4f} bits (Δ{ld['delta_from_baseline']:+.4f})")
        print()

    print("=== Ambush by Magnitude ===")
    for mag in ('moderate', 'high', 'extreme'):
        lags = ambush_mag_curves[mag]
        if lags:
            d0 = lags[0]['delta_from_baseline']
            d5 = lags[4]['delta_from_baseline'] if len(lags) > 4 else '?'
            print(f"  {mag}: t+1 delta={d0:+.4f}, t+5 delta={d5 if isinstance(d5, str) else f'{d5:+.4f}'}")

    print("\nSaved to results/topology_recovery_curves.json")


if __name__ == '__main__':
    main()
