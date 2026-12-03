"""
Cosmic Zoom and S2: Does scale-shift vocabulary generate reader surprise?

Hypothesis: Poets use macro→micro or micro→macro scale transitions as a
compression/surprise device. The model, trained on discursive prose, should
find sudden scale shifts more surprising (higher S2) than within-scale words.
"""

import json
import re
from collections import defaultdict

# --- Scale vocabulary ---
MACRO_WORDS = {
    # cosmic
    "universe", "cosmos", "galaxy", "galaxies", "nebula", "nebulae", "solar",
    "constellation", "constellations", "milky", "orbit", "orbits",
    # temporal-vast
    "centuries", "century", "millennium", "millennia", "eternity", "eternal",
    "infinity", "infinite", "aeon", "aeons", "eon", "eons", "age", "ages",
    "epoch", "epochs",
    # geographical-vast
    "ocean", "oceans", "sea", "seas", "mountain", "mountains", "continent",
    "continents", "earth", "world", "globe", "sky", "heaven", "heavens",
    "horizon", "horizons", "abyss", "vastness", "expanse",
    # abstract-vast
    "civilisation", "civilization", "humanity", "mankind", "history",
    "god", "gods", "deity", "divine", "eternal", "creation", "oblivion",
    "darkness", "void", "emptiness", "silence",
    # size-vast
    "immense", "immensity", "vast", "enormous", "gigantic", "colossal",
    "infinite", "boundless", "limitless",
}

MICRO_WORDS = {
    # body-intimate
    "breath", "breathing", "breathe", "heartbeat", "pulse", "pulsing",
    "finger", "fingers", "fingertip", "fingertips", "thumb", "thumbs",
    "wrist", "wrists", "lip", "lips", "eyelid", "eyelids", "eyelash",
    "eyelashes", "nostril", "nostrils", "pore", "pores", "vein", "veins",
    "cell", "cells", "nerve", "nerves",
    # natural-tiny
    "grain", "grains", "petal", "petals", "seed", "seeds", "drop", "drops",
    "droplet", "droplets", "dust", "particle", "particles", "atom", "atoms",
    "molecule", "molecules", "thread", "threads", "filament", "filaments",
    "dewdrop", "mote", "crumb", "crumbs", "fleck", "flecks", "speck",
    "specks",
    # time-tiny
    "moment", "moments", "instant", "instants", "second", "seconds",
    "heartbeat", "blink", "flash", "glint",
    # size-tiny
    "tiny", "minuscule", "microscopic", "small", "little", "slight",
    "delicate", "fragile", "frail", "tender",
    # natural objects-tiny
    "pebble", "pebbles", "stone", "stones", "twig", "twigs", "leaf",
    "leaves", "needle", "needles", "feather", "feathers",
}

def clean_token(tok):
    return re.sub(r'[^a-z]', '', tok.lower().strip())

def load_corpus():
    with open('results/corpus_results.json') as f:
        return json.load(f)

def classify_scale(token_str):
    word = clean_token(token_str)
    if word in MACRO_WORDS:
        return 'macro'
    if word in MICRO_WORDS:
        return 'micro'
    return None

def find_zoom_transitions(tokens, window=15):
    """Find macro→micro or micro→macro transitions within window tokens."""
    # Build list of (position, scale, s2) for scale words
    scale_positions = []
    for i, tok in enumerate(tokens):
        s = classify_scale(tok['token'])
        if s:
            scale_positions.append((i, s, tok['s2'], tok['token'], tok.get('surprisal', 0), tok.get('entropy', 0)))

    transitions = []
    for j in range(len(scale_positions)):
        for k in range(j+1, len(scale_positions)):
            pos_j, scale_j, s2_j, tok_j, surp_j, ent_j = scale_positions[j]
            pos_k, scale_k, s2_k, tok_k, surp_k, ent_k = scale_positions[k]
            if pos_k - pos_j > window:
                break
            if scale_j != scale_k:
                transitions.append({
                    'from_pos': pos_j,
                    'to_pos': pos_k,
                    'distance': pos_k - pos_j,
                    'from_scale': scale_j,
                    'to_scale': scale_k,
                    'from_token': tok_j,
                    'to_token': tok_k,
                    'from_s2': s2_j,
                    'to_s2': s2_k,
                    'from_surp': surp_j,
                    'to_surp': surp_k,
                })
    return transitions, scale_positions

def run():
    data = load_corpus()

    # Collect stats
    macro_s2_all = []       # S2 of macro words NOT near a micro word
    micro_s2_all = []       # S2 of micro words NOT near a macro word
    macro_to_micro_s2 = []  # S2 of micro word after macro
    micro_to_macro_s2 = []  # S2 of macro word after micro

    # Transition examples
    best_macro_to_micro = []
    best_micro_to_macro = []

    # Per-era stats
    era_zoom_counts = defaultdict(int)
    era_poem_counts = defaultdict(int)
    era_zoom_s2 = defaultdict(list)

    # Per-poet stats
    poet_zoom_counts = defaultdict(int)
    poet_poem_counts = defaultdict(int)
    poet_zoom_s2 = defaultdict(list)

    for poem in data:
        meta = poem.get('metadata', {})
        era = meta.get('era', 'unknown')
        author = meta.get('author', 'unknown')
        title = meta.get('title', 'untitled')

        tokens = poem.get('tokens', [])
        if not tokens:
            continue

        era_poem_counts[era] += 1
        poet_poem_counts[author] += 1

        transitions, scale_positions = find_zoom_transitions(tokens, window=20)

        # Gather transition-involved positions
        transition_to_positions = set(t['to_pos'] for t in transitions)
        transition_from_positions = set(t['from_pos'] for t in transitions)

        # Classify each scale word as "in transition" or not
        for pos, scale, s2, tok, surp, ent in scale_positions:
            in_transition = (pos in transition_to_positions)
            if scale == 'macro' and not in_transition:
                macro_s2_all.append(s2)
            elif scale == 'micro' and not in_transition:
                micro_s2_all.append(s2)

        for t in transitions:
            if t['from_scale'] == 'macro' and t['to_scale'] == 'micro':
                macro_to_micro_s2.append(t['to_s2'])
                era_zoom_s2[era].append(t['to_s2'])
                poet_zoom_s2[author].append(t['to_s2'])
                best_macro_to_micro.append({
                    'title': title, 'author': author, 'era': era,
                    'from_token': t['from_token'], 'to_token': t['to_token'],
                    'distance': t['distance'], 'to_s2': t['to_s2']
                })
            elif t['from_scale'] == 'micro' and t['to_scale'] == 'macro':
                micro_to_macro_s2.append(t['to_s2'])
                era_zoom_s2[era].append(t['to_s2'])
                poet_zoom_s2[author].append(t['to_s2'])
                best_micro_to_macro.append({
                    'title': title, 'author': author, 'era': era,
                    'from_token': t['from_token'], 'to_token': t['to_token'],
                    'distance': t['distance'], 'to_s2': t['to_s2']
                })

        if transitions:
            era_zoom_counts[era] += 1
            poet_zoom_counts[author] += 1

    def avg(lst):
        return sum(lst) / len(lst) if lst else 0.0

    print("=" * 60)
    print("COSMIC ZOOM ANALYSIS")
    print("=" * 60)

    print(f"\nMacro scale words (not near transition): n={len(macro_s2_all)}, avg S2={avg(macro_s2_all):.3f}")
    print(f"Micro scale words (not near transition): n={len(micro_s2_all)}, avg S2={avg(micro_s2_all):.3f}")
    print(f"\nMicro words AFTER macro (macro→micro zoom): n={len(macro_to_micro_s2)}, avg S2={avg(macro_to_micro_s2):.3f}")
    print(f"Macro words AFTER micro (micro→macro zoom): n={len(micro_to_macro_s2)}, avg S2={avg(micro_to_macro_s2):.3f}")

    # Sort best examples by to_s2
    best_macro_to_micro.sort(key=lambda x: x['to_s2'], reverse=True)
    best_micro_to_macro.sort(key=lambda x: x['to_s2'], reverse=True)

    print("\n--- Top macro→micro zoom moments (highest S2 on micro word) ---")
    for ex in best_macro_to_micro[:10]:
        print(f"  [{ex['era']}] {ex['author']}: '{ex['from_token']}' → '{ex['to_token']}' (dist={ex['distance']}, S2={ex['to_s2']:.2f})")

    print("\n--- Top micro→macro zoom moments (highest S2 on macro word) ---")
    for ex in best_micro_to_macro[:10]:
        print(f"  [{ex['era']}] {ex['author']}: '{ex['from_token']}' → '{ex['to_token']}' (dist={ex['distance']}, S2={ex['to_s2']:.2f})")

    # Era frequency of zooms
    print("\n--- Era zoom frequency (poems with zoom / total poems) ---")
    era_rows = []
    for era in sorted(era_poem_counts, key=lambda e: era_zoom_counts[e]/era_poem_counts[e] if era_poem_counts[e] else 0, reverse=True):
        total = era_poem_counts[era]
        with_zoom = era_zoom_counts[era]
        z_s2 = era_zoom_s2[era]
        if total >= 2:
            era_rows.append((era, total, with_zoom, with_zoom/total, avg(z_s2), len(z_s2)))

    for era, total, with_zoom, freq, z_avg_s2, nz in era_rows[:20]:
        print(f"  {era:<30} {with_zoom}/{total} = {freq:.0%}  zoom_avg_S2={z_avg_s2:.2f}  n_zooms={nz}")

    # Save results
    result = {
        'macro_s2_baseline': {'n': len(macro_s2_all), 'avg': avg(macro_s2_all)},
        'micro_s2_baseline': {'n': len(micro_s2_all), 'avg': avg(micro_s2_all)},
        'macro_to_micro_zoom': {'n': len(macro_to_micro_s2), 'avg': avg(macro_to_micro_s2)},
        'micro_to_macro_zoom': {'n': len(micro_to_macro_s2), 'avg': avg(micro_to_macro_s2)},
        'best_macro_to_micro': best_macro_to_micro[:20],
        'best_micro_to_macro': best_micro_to_macro[:20],
        'era_zoom_stats': {
            era: {
                'poems': era_poem_counts[era],
                'poems_with_zoom': era_zoom_counts[era],
                'zoom_freq': era_zoom_counts[era]/era_poem_counts[era] if era_poem_counts[era] else 0,
                'zoom_avg_s2': avg(era_zoom_s2[era]),
                'n_zooms': len(era_zoom_s2[era])
            }
            for era in era_poem_counts if era_poem_counts[era] >= 2
        },
        'poet_zoom_stats': {
            poet: {
                'poems': poet_poem_counts[poet],
                'poems_with_zoom': poet_zoom_counts[poet],
                'zoom_freq': poet_zoom_counts[poet]/poet_poem_counts[poet] if poet_poem_counts[poet] else 0,
                'zoom_avg_s2': avg(poet_zoom_s2[poet]),
                'n_zooms': len(poet_zoom_s2[poet])
            }
            for poet in poet_poem_counts if poet_poem_counts[poet] >= 2
        }
    }

    with open('results/cosmic_zoom_s2.json', 'w') as f:
        json.dump(result, f, indent=2)

    print("\nResults saved to results/cosmic_zoom_s2.json")
    return result

if __name__ == '__main__':
    run()
