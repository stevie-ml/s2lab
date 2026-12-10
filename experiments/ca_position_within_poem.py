"""
CA/FL Position Within Poem Analysis

Where within a poem do Confidence Ambushes (CA) and Field Leaps (FL) cluster?
- CA: high-S2 token when model was CONFIDENT (entropy < 3.0, top1_prob > 0.75)
- FL: high-S2 token when model was UNCERTAIN (entropy > 6.0)
- MS: moderate surprise (entropy 3-6)

Hypothesis: CA events cluster at structurally significant positions (line starts
after enjambment, volta, closing). FL events are distributed early (poets use
uncertain vocabulary to set a field, then CA ambushes the reader once the field
is established).
"""

import json
import numpy as np
from pathlib import Path
from collections import defaultdict
from scipy import stats

RESULTS_DIR = Path("results")
FINDINGS_DIR = Path("findings")
CORPUS_FILE = RESULTS_DIR / "corpus_results.json"

# Classification thresholds
S2_THRESHOLD = 3.0
CA_ENTROPY_MAX = 3.0
CA_TOP1_MIN = 0.75
FL_ENTROPY_MIN = 6.0
ARTIFACT_NEWLINE_THRESHOLD = 0.9

# Position bands for structural analysis
N_BANDS = 5  # quintiles: opening, early, middle, late, closing

def classify_event(token):
    """Classify a high-S2 token as CA, FL, or MS."""
    entropy = token['entropy']
    # Get top1 probability from alternatives
    alts = token.get('alternatives', [])
    top1_prob = alts[0]['prob'] if alts else 0.0

    if entropy < CA_ENTROPY_MAX and top1_prob >= CA_TOP1_MIN:
        return 'CA'
    elif entropy > FL_ENTROPY_MIN:
        return 'FL'
    else:
        return 'MS'

def analyze_corpus():
    with open(CORPUS_FILE) as f:
        corpus = json.load(f)

    # Per-poem events: list of (normalized_pos, type, s2, era, author)
    all_events = []

    # For position band analysis
    band_counts = defaultdict(lambda: defaultdict(int))  # band -> type -> count

    # For detailed per-poem analysis (poems with enough events)
    poem_profiles = []

    # For era analysis
    era_ca_positions = defaultdict(list)
    era_fl_positions = defaultdict(list)

    for poem in corpus:
        meta = poem['metadata']

        # English only
        if meta.get('language', 'en') != 'en':
            continue

        tokens = poem['tokens']
        n_tokens = len(tokens)
        if n_tokens < 20:
            continue

        # Get all high-S2 non-artifact tokens
        poem_events = []
        for t in tokens:
            if t['p_newline'] >= ARTIFACT_NEWLINE_THRESHOLD:
                continue
            if t['s2'] < S2_THRESHOLD:
                continue

            etype = classify_event(t)
            norm_pos = t['position'] / n_tokens  # 0-1 normalized position
            band = min(int(norm_pos * N_BANDS), N_BANDS - 1)  # 0-4 band

            event = {
                'norm_pos': norm_pos,
                'band': band,
                'type': etype,
                's2': t['s2'],
                'entropy': t['entropy'],
                'era': meta.get('era', 'unknown'),
                'author': meta.get('author', 'unknown'),
                'poem': meta.get('title', 'unknown'),
                'token': t['token'],
            }
            poem_events.append(event)
            all_events.append(event)
            band_counts[band][etype] += 1

            if etype == 'CA':
                era_ca_positions[meta.get('era', 'unknown')].append(norm_pos)
            elif etype == 'FL':
                era_fl_positions[meta.get('era', 'unknown')].append(norm_pos)

        # Only save poems with enough events for trajectory analysis
        if len(poem_events) >= 5:
            ca_events = [e for e in poem_events if e['type'] == 'CA']
            fl_events = [e for e in poem_events if e['type'] == 'FL']
            ms_events = [e for e in poem_events if e['type'] == 'MS']

            poem_profiles.append({
                'title': meta.get('title'),
                'author': meta.get('author'),
                'era': meta.get('era'),
                'n_events': len(poem_events),
                'ca_pct': len(ca_events) / len(poem_events) if poem_events else 0,
                'fl_pct': len(fl_events) / len(poem_events) if poem_events else 0,
                'ca_mean_pos': np.mean([e['norm_pos'] for e in ca_events]) if ca_events else None,
                'fl_mean_pos': np.mean([e['norm_pos'] for e in fl_events]) if fl_events else None,
                'ca_positions': [e['norm_pos'] for e in ca_events],
                'fl_positions': [e['norm_pos'] for e in fl_events],
            })

    return all_events, band_counts, poem_profiles, era_ca_positions, era_fl_positions

def compute_position_stats(all_events):
    """Compute basic position statistics for each type."""
    type_positions = defaultdict(list)
    for e in all_events:
        type_positions[e['type']].append(e['norm_pos'])

    stats_by_type = {}
    for etype, positions in type_positions.items():
        positions = np.array(positions)
        # Test if distribution deviates from uniform using KS test
        ks_stat, ks_p = stats.kstest(positions, 'uniform')
        stats_by_type[etype] = {
            'n': len(positions),
            'mean': float(np.mean(positions)),
            'median': float(np.median(positions)),
            'std': float(np.std(positions)),
            'frac_first_third': float(np.mean(positions < 0.333)),
            'frac_last_third': float(np.mean(positions > 0.667)),
            'ks_stat': float(ks_stat),
            'ks_p': float(ks_p),
        }
    return stats_by_type, type_positions

def compute_band_ratios(band_counts):
    """For each band, compute the CA/(CA+FL) ratio."""
    band_data = []
    band_names = ['Opening\n(0-20%)', 'Early\n(20-40%)', 'Middle\n(40-60%)',
                  'Late\n(60-80%)', 'Closing\n(80-100%)']
    for band in range(N_BANDS):
        counts = band_counts[band]
        total = sum(counts.values())
        ca = counts.get('CA', 0)
        fl = counts.get('FL', 0)
        ms = counts.get('MS', 0)
        band_data.append({
            'band': band,
            'name': band_names[band],
            'ca': ca,
            'fl': fl,
            'ms': ms,
            'total': total,
            'ca_pct': ca / total if total else 0,
            'fl_pct': fl / total if total else 0,
            'ca_to_fl_ratio': ca / fl if fl else float('inf'),
        })
    return band_data

def find_extreme_poems(poem_profiles):
    """Find poems with most extreme CA/FL position patterns."""
    # Poems where CA events cluster late (closing ambush strategy)
    late_ca = sorted(
        [p for p in poem_profiles if p['ca_mean_pos'] is not None and len(p['ca_positions']) >= 3],
        key=lambda p: p['ca_mean_pos'], reverse=True
    )[:8]

    # Poems where CA events cluster early (front-loaded ambush)
    early_ca = sorted(
        [p for p in poem_profiles if p['ca_mean_pos'] is not None and len(p['ca_positions']) >= 3],
        key=lambda p: p['ca_mean_pos']
    )[:8]

    # Poems with classic FL-first → CA-later progression
    fl_first_ca_later = []
    for p in poem_profiles:
        if (p['ca_mean_pos'] is not None and p['fl_mean_pos'] is not None and
                len(p['ca_positions']) >= 2 and len(p['fl_positions']) >= 2):
            gap = p['ca_mean_pos'] - p['fl_mean_pos']
            fl_first_ca_later.append({**p, 'ca_fl_gap': gap})
    fl_first_ca_later.sort(key=lambda p: p['ca_fl_gap'], reverse=True)

    return late_ca, early_ca, fl_first_ca_later[:8]

def compute_era_position_patterns(era_ca_positions, era_fl_positions):
    """For each era with enough data, compute CA/FL mean positions."""
    era_stats = []
    all_eras = set(era_ca_positions.keys()) | set(era_fl_positions.keys())
    for era in all_eras:
        ca_pos = era_ca_positions.get(era, [])
        fl_pos = era_fl_positions.get(era, [])
        if len(ca_pos) < 10 or len(fl_pos) < 10:
            continue
        era_stats.append({
            'era': era,
            'ca_n': len(ca_pos),
            'fl_n': len(fl_pos),
            'ca_mean': float(np.mean(ca_pos)),
            'fl_mean': float(np.mean(fl_pos)),
            'ca_fl_gap': float(np.mean(ca_pos)) - float(np.mean(fl_pos)),
            'ca_last_third': float(np.mean(np.array(ca_pos) > 0.667)),
            'fl_first_third': float(np.mean(np.array(fl_pos) < 0.333)),
        })
    era_stats.sort(key=lambda x: x['ca_fl_gap'], reverse=True)
    return era_stats

def main():
    print("Loading corpus...")
    all_events, band_counts, poem_profiles, era_ca_positions, era_fl_positions = analyze_corpus()
    print(f"Total high-S2 events: {len(all_events)}")

    # Basic stats
    type_counts = defaultdict(int)
    for e in all_events:
        type_counts[e['type']] += 1
    print("Event breakdown:", dict(type_counts))

    print("\nComputing position statistics...")
    pos_stats, type_positions = compute_position_stats(all_events)

    print("\nPosition statistics by type:")
    for etype in ['CA', 'MS', 'FL']:
        s = pos_stats[etype]
        print(f"  {etype}: n={s['n']}, mean={s['mean']:.3f}, "
              f"first_third={s['frac_first_third']:.3f}, "
              f"last_third={s['frac_last_third']:.3f}, "
              f"KS_p={s['ks_p']:.4f}")

    print("\nComputing band ratios...")
    band_data = compute_band_ratios(band_counts)
    for b in band_data:
        print(f"  {b['name'].replace(chr(10),' ')}: CA={b['ca_pct']:.3f} FL={b['fl_pct']:.3f} CA/FL={b['ca_to_fl_ratio']:.2f}")

    print("\nFinding extreme poems...")
    late_ca, early_ca, fl_first_ca_later = find_extreme_poems(poem_profiles)

    print("\nComputing era patterns...")
    era_stats = compute_era_position_patterns(era_ca_positions, era_fl_positions)

    # Build CA vs FL position comparison (for KS test between types)
    ca_pos = np.array(type_positions['CA'])
    fl_pos = np.array(type_positions['FL'])
    ms_pos = np.array(type_positions['MS'])

    ca_fl_ks = stats.ks_2samp(ca_pos, fl_pos)
    ca_ms_ks = stats.ks_2samp(ca_pos, ms_pos)
    fl_ms_ks = stats.ks_2samp(fl_pos, ms_pos)

    # Save results
    results = {
        'metadata': {
            'n_events': len(all_events),
            'type_counts': dict(type_counts),
            's2_threshold': S2_THRESHOLD,
            'ca_entropy_max': CA_ENTROPY_MAX,
            'fl_entropy_min': FL_ENTROPY_MIN,
        },
        'position_stats': pos_stats,
        'band_analysis': band_data,
        'ks_tests': {
            'CA_vs_FL': {'statistic': float(ca_fl_ks.statistic), 'p': float(ca_fl_ks.pvalue)},
            'CA_vs_MS': {'statistic': float(ca_ms_ks.statistic), 'p': float(ca_ms_ks.pvalue)},
            'FL_vs_MS': {'statistic': float(fl_ms_ks.statistic), 'p': float(fl_ms_ks.pvalue)},
        },
        'era_patterns': era_stats,
        'poems_late_ca': [
            {k: v for k, v in p.items() if k not in ['ca_positions', 'fl_positions']}
            for p in late_ca
        ],
        'poems_early_ca': [
            {k: v for k, v in p.items() if k not in ['ca_positions', 'fl_positions']}
            for p in early_ca
        ],
        'poems_fl_first_ca_later': [
            {k: v for k, v in p.items() if k not in ['ca_positions', 'fl_positions']}
            for p in fl_first_ca_later
        ],
    }

    out_path = RESULTS_DIR / "ca_position_within_poem.json"
    with open(out_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved to {out_path}")
    return results

if __name__ == '__main__':
    main()
