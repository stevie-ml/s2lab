"""
Terminal Token Taxonomy: What Words Poets Choose at Their Most Surprising Close

Follows up on terminal_topology.md (Dec 13/15), which showed that ~9.6% of poems
close with an Ambush-topology high-S2 event (entropy ≤ 3.0 bits; model was
confident, poet reversed it). That work identified the TOPOLOGICAL type. This
experiment asks: what is the actual WORD chosen, and what did the model suppress?

Questions:
1. What lexical/semantic categories do terminal Ambush tokens belong to?
2. What was GPT-2's top prediction (the "unsaid" word) at that moment?
3. How does the terminal Ambush word compare to the terminal Fog word?
4. Are there recurring word patterns that poets use to "close with Ambush"?
5. Does the gap between model's top-1 and chosen word reveal a closure
   grammar — a systematic logic to how poets end on confidence reversals?
"""

import json
import re
from collections import defaultdict, Counter
import statistics
import math

# ── topology thresholds (match terminal_topology.py) ──────────────────────────
S2_THRESHOLD = 1.5
ENTROPY_THRESHOLD = 3.0
BINARY_THRESHOLD = 0.50
FOG_THRESHOLD = 0.35
MIN_EVENTS = 3
P_NEWLINE_ARTIFACT = 0.30

STANZA_BREAK_TOKENS = {'\n', '\n\n', '<newline>', 'Ċ', 'ĊĊ'}

# ── lexical category helpers ──────────────────────────────────────────────────
FUNCTION_WORDS = {
    'the', 'a', 'an', 'of', 'in', 'to', 'and', 'or', 'but', 'with', 'as',
    'at', 'by', 'for', 'from', 'on', 'that', 'this', 'it', 'is', 'was',
    'are', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did',
    'will', 'would', 'could', 'should', 'may', 'might', 'shall', 'must',
    'not', 'no', 'nor', 'so', 'yet', 'both', 'each', 'more', 'most',
    'their', 'my', 'your', 'his', 'her', 'our', 'its', 'they', 'we', 'he',
    'she', 'i', 'you', 'him', 'them', 'me', 'us', 'who', 'which', 'what',
    'when', 'where', 'how', 'if', 'then', 'than', 'up', 'out', 'off',
    'over', 'under', 'again', 'further', 'too', 'very',
}

BODY_WORDS = {
    'hand', 'hands', 'eye', 'eyes', 'face', 'heart', 'mouth', 'head',
    'blood', 'bone', 'bones', 'skin', 'body', 'breath', 'tongue', 'lips',
    'foot', 'feet', 'arm', 'arms', 'breast', 'chest', 'ear', 'ears',
    'hair', 'finger', 'fingers', 'throat', 'voice', 'soul',
}

NATURE_WORDS = {
    'sun', 'moon', 'star', 'stars', 'sky', 'earth', 'sea', 'water', 'fire',
    'light', 'dark', 'night', 'day', 'wind', 'rain', 'snow', 'ice', 'stone',
    'rock', 'tree', 'trees', 'grass', 'flower', 'flowers', 'bird', 'birds',
    'cloud', 'clouds', 'river', 'ocean', 'wave', 'waves', 'shadow', 'shore',
    'hill', 'mountain', 'valley', 'wood', 'woods', 'field', 'fields', 'land',
    'air', 'storm', 'spring', 'summer', 'autumn', 'winter',
}

ABSTRACT_WORDS = {
    'love', 'death', 'life', 'time', 'god', 'truth', 'beauty', 'joy',
    'sorrow', 'grief', 'hope', 'fear', 'dream', 'thought', 'mind', 'self',
    'world', 'man', 'men', 'woman', 'women', 'child', 'children', 'people',
    'thing', 'things', 'way', 'days', 'years', 'name', 'silence', 'loss',
    'pain', 'memory', 'morning', 'end', 'beginning', 'nothing', 'everything',
}

MOTION_VERBS = {
    'go', 'come', 'fall', 'rise', 'move', 'walk', 'run', 'stand', 'lie',
    'turn', 'pass', 'leave', 'return', 'look', 'see', 'know', 'think',
    'keep', 'hold', 'give', 'take', 'make', 'break', 'live', 'die', 'grow',
    'speak', 'say', 'tell', 'hear', 'feel', 'find', 'lose', 'touch', 'hold',
    'remain', 'wait', 'begin', 'end', 'cease', 'wake', 'sleep', 'dream',
    'breathe', 'burn', 'bleed', 'sing', 'cry', 'weep', 'laugh', 'shine',
}

CLOSURE_SIGNALS = {
    'gone', 'away', 'still', 'alone', 'lost', 'free', 'bare', 'cold',
    'white', 'black', 'dark', 'silent', 'quiet', 'dead', 'alive', 'new',
    'old', 'long', 'last', 'first', 'final', 'forever', 'never', 'always',
    'again', 'now', 'here', 'there', 'today', 'once', 'yet', 'more',
    'only', 'even', 'just', 'too', 'away', 'past', 'down', 'nothing',
}


def is_artifact(tok):
    if tok.get('p_newline', 0) > P_NEWLINE_ARTIFACT:
        return True
    t = tok.get('token', '').strip()
    if not t or t in STANZA_BREAK_TOKENS:
        return True
    return False


def classify_topology(tok_data):
    entropy = tok_data.get('entropy', 0)
    alts = tok_data.get('alternatives', [])
    top2_prob = sum(a['prob'] for a in alts[:2]) if len(alts) >= 2 else 0

    if entropy <= ENTROPY_THRESHOLD:
        return 'ambush'
    elif top2_prob >= BINARY_THRESHOLD:
        return 'fork'
    elif top2_prob < FOG_THRESHOLD:
        return 'fog'
    else:
        return 'mixed'


def categorize_token(word):
    """Assign a semantic category to a word (lowercase, stripped)."""
    w = word.lower().strip().lstrip("'- ").rstrip("'- .,;:!?")
    if not w:
        return 'punctuation'
    if re.match(r'^[^a-zA-Z]+$', w):
        return 'punctuation'
    if w[0].isupper() and w != word.strip():
        return 'proper_noun'
    wl = w.lower()
    if wl in BODY_WORDS:
        return 'body'
    if wl in NATURE_WORDS:
        return 'nature'
    if wl in ABSTRACT_WORDS:
        return 'abstract'
    if wl in MOTION_VERBS:
        return 'verb'
    if wl in CLOSURE_SIGNALS:
        return 'closure_adjective'
    if wl in FUNCTION_WORDS:
        return 'function'
    # heuristic: ends in -ing, -ed, -tion → verb or derived noun
    if wl.endswith('ing') and len(wl) > 4:
        return 'verb_gerund'
    if wl.endswith('tion') or wl.endswith('ness') or wl.endswith('ment'):
        return 'abstract_derived'
    if wl.endswith('ly') and len(wl) > 4:
        return 'adverb'
    # Fallback: guess noun vs verb by length
    return 'content_noun_or_verb'


def build_token_record(poem, tok):
    """Build a compact record for a terminal high-S2 token."""
    word = tok.get('token', '').strip()
    entropy = tok.get('entropy', 0)
    s2 = tok.get('s2', 0)
    surprisal = tok.get('surprisal', 0)
    alts = tok.get('alternatives', [])
    top1 = alts[0]['token'].strip() if alts else ''
    top1_prob = alts[0]['prob'] if alts else 0

    return {
        'title': poem['metadata'].get('title', ''),
        'author': poem['metadata'].get('author', ''),
        'era': poem['metadata'].get('era', ''),
        'word': word,
        'word_lower': word.lower().strip(),
        'category': categorize_token(word),
        's2': round(s2, 2),
        'entropy': round(entropy, 2),
        'surprisal': round(surprisal, 2),
        'top1_suppressed': top1,
        'top1_prob': round(top1_prob, 3),
        'top1_category': categorize_token(top1),
        'straussian_gap': round(s2, 2),
        'topology': classify_topology(tok),
    }


def main():
    with open('results/corpus_results.json') as f:
        corpus = json.load(f)

    # Only English poems
    corpus = [p for p in corpus if p['metadata'].get('language', 'en') == 'en']

    terminal_ambush = []
    terminal_fog = []
    terminal_other = []

    all_poems_topology = []

    for poem in corpus:
        tokens = poem.get('tokens', [])
        clean_tokens = [t for t in tokens if not is_artifact(t)]
        high_s2_events = [t for t in clean_tokens if t.get('s2', 0) >= S2_THRESHOLD]

        if len(high_s2_events) < MIN_EVENTS:
            continue

        last_event = high_s2_events[-1]
        topo = classify_topology(last_event)
        record = build_token_record(poem, last_event)

        all_poems_topology.append(topo)

        if topo == 'ambush':
            terminal_ambush.append(record)
        elif topo == 'fog':
            terminal_fog.append(record)
        else:
            terminal_other.append(record)

    n_total = len(all_poems_topology)
    topo_counts = Counter(all_poems_topology)

    print(f"\nTotal qualifying poems: {n_total}")
    print(f"Terminal topology distribution:")
    for topo, cnt in sorted(topo_counts.items(), key=lambda x: -x[1]):
        print(f"  {topo:12s}: {cnt:4d} ({100*cnt/n_total:.1f}%)")

    # ── Ambush taxonomy ───────────────────────────────────────────────────────
    print(f"\n{'='*60}")
    print(f"TERMINAL AMBUSH TOKENS (n={len(terminal_ambush)})")
    print(f"{'='*60}")

    ambush_cats = Counter(r['category'] for r in terminal_ambush)
    print("\n1. Semantic category distribution:")
    for cat, cnt in ambush_cats.most_common():
        pct = 100 * cnt / len(terminal_ambush)
        print(f"  {cat:25s}: {cnt:3d} ({pct:.1f}%)")

    # Actual words used
    ambush_words = Counter(r['word_lower'] for r in terminal_ambush)
    print(f"\n2. Most frequent terminal Ambush words (top 20):")
    for w, cnt in ambush_words.most_common(20):
        print(f"  '{w}' ({cnt}×)")

    # Suppressed alternatives (what GPT-2 expected)
    suppressed = Counter(r['top1_suppressed'] for r in terminal_ambush)
    print(f"\n3. Most frequently SUPPRESSED alternatives at terminal Ambush (top 15):")
    for w, cnt in suppressed.most_common(15):
        print(f"  '{w}' ({cnt}×)")

    # Suppressed category distribution
    suppressed_cats = Counter(r['top1_category'] for r in terminal_ambush)
    print(f"\n4. Category of suppressed (expected) alternatives:")
    for cat, cnt in suppressed_cats.most_common():
        pct = 100 * cnt / len(terminal_ambush)
        print(f"  {cat:25s}: {cnt:3d} ({pct:.1f}%)")

    # Deviation type (expected → chosen)
    transitions = Counter((r['top1_category'], r['category']) for r in terminal_ambush)
    print(f"\n5. Deviation transitions (suppressed_cat → chosen_cat), top 10:")
    for (src, tgt), cnt in transitions.most_common(10):
        pct = 100 * cnt / len(terminal_ambush)
        print(f"  {src:25s} → {tgt:25s}: {cnt:3d} ({pct:.1f}%)")

    # S2 stats
    ambush_s2 = [r['s2'] for r in terminal_ambush]
    print(f"\n6. Terminal Ambush S₂ stats:")
    print(f"  mean: {statistics.mean(ambush_s2):.2f}")
    print(f"  median: {statistics.median(ambush_s2):.2f}")
    print(f"  max: {max(ambush_s2):.2f}")

    # Top examples (highest S2)
    top_examples = sorted(terminal_ambush, key=lambda r: -r['s2'])[:10]
    print(f"\n7. Top 10 terminal Ambush events by S₂:")
    for r in top_examples:
        gap_desc = f"expected '{r['top1_suppressed']}' (p={r['top1_prob']:.2f})"
        print(f"  S₂={r['s2']:5.1f} H={r['entropy']:.1f}  '{r['word']}' ← {gap_desc}")
        print(f"           {r['author']}: \"{r['title']}\"")

    # ── Fog taxonomy for contrast ─────────────────────────────────────────────
    print(f"\n{'='*60}")
    print(f"TERMINAL FOG TOKENS for contrast (n={len(terminal_fog)})")
    print(f"{'='*60}")

    fog_cats = Counter(r['category'] for r in terminal_fog)
    print("\n1. Semantic category distribution (Fog):")
    for cat, cnt in fog_cats.most_common():
        pct = 100 * cnt / len(terminal_fog)
        print(f"  {cat:25s}: {cnt:3d} ({pct:.1f}%)")

    fog_words = Counter(r['word_lower'] for r in terminal_fog)
    print(f"\n2. Most frequent terminal Fog words (top 20):")
    for w, cnt in fog_words.most_common(20):
        print(f"  '{w}' ({cnt}×)")

    fog_s2 = [r['s2'] for r in terminal_fog]
    print(f"\n3. Terminal Fog S₂ stats:")
    print(f"  mean: {statistics.mean(fog_s2):.2f}")
    print(f"  median: {statistics.median(fog_s2):.2f}")

    # ── Comparative analysis ──────────────────────────────────────────────────
    print(f"\n{'='*60}")
    print(f"COMPARATIVE: Ambush vs Fog terminal lexicon")
    print(f"{'='*60}")

    # Relative frequency comparison
    all_ambush_w = Counter(r['word_lower'] for r in terminal_ambush)
    all_fog_w = Counter(r['word_lower'] for r in terminal_fog)

    # Find words disproportionately used as terminal Ambush vs Fog
    all_words = set(all_ambush_w) | set(all_fog_w)
    ratios = []
    for w in all_words:
        na = all_ambush_w.get(w, 0)
        nf = all_fog_w.get(w, 0)
        if na >= 2:
            ratio = (na / len(terminal_ambush)) / max(nf / max(len(terminal_fog), 1), 0.001)
            ratios.append((w, na, nf, ratio))
    ratios.sort(key=lambda x: -x[3])
    print("\nWords disproportionately terminal Ambush (vs Fog):")
    for w, na, nf, ratio in ratios[:20]:
        print(f"  '{w}': Ambush×{na} Fog×{nf} ratio={ratio:.1f}×")

    # ── Era breakdown ─────────────────────────────────────────────────────────
    era_ambush = defaultdict(list)
    for r in terminal_ambush:
        era_ambush[r['era']].append(r)

    print(f"\n{'='*60}")
    print("ERA BREAKDOWN of terminal Ambush:")
    era_counts = {era: len(recs) for era, recs in era_ambush.items()}
    for era, cnt in sorted(era_counts.items(), key=lambda x: -x[1]):
        recs = era_ambush[era]
        avg_s2 = statistics.mean(r['s2'] for r in recs)
        top_cats = Counter(r['category'] for r in recs).most_common(2)
        cat_str = ', '.join(f"{c[0]}({c[1]})" for c in top_cats)
        print(f"  {era:25s}: n={cnt:3d}  avg_S₂={avg_s2:.1f}  {cat_str}")

    # ── Save results ──────────────────────────────────────────────────────────
    results = {
        'n_qualifying_poems': n_total,
        'terminal_topology_counts': dict(topo_counts),
        'terminal_ambush': terminal_ambush,
        'terminal_fog': [build_token_record(poem, t)
                          for poem in corpus
                          for t in [corpus[0]['tokens'][0]]
                          if False],   # rebuilt below
        'terminal_fog_records': terminal_fog[:50],  # sample
        'ambush_category_distribution': dict(ambush_cats),
        'ambush_top_words': dict(ambush_words.most_common(30)),
        'suppressed_top_words': dict(suppressed.most_common(20)),
        'suppressed_category_distribution': dict(suppressed_cats),
        'transition_counts': {f"{src}→{tgt}": cnt for (src, tgt), cnt in transitions.most_common(15)},
        'ambush_s2_stats': {
            'mean': statistics.mean(ambush_s2),
            'median': statistics.median(ambush_s2),
            'max': max(ambush_s2),
        },
        'fog_s2_stats': {
            'mean': statistics.mean(fog_s2),
            'median': statistics.median(fog_s2),
            'max': max(fog_s2),
        },
        'top10_ambush_examples': top_examples,
        'era_ambush_breakdown': {
            era: {
                'n': len(recs),
                'avg_s2': statistics.mean(r['s2'] for r in recs),
                'top_category': Counter(r['category'] for r in recs).most_common(1)[0][0],
                'examples': [r['word'] for r in sorted(recs, key=lambda x: -x['s2'])[:3]],
            }
            for era, recs in era_ambush.items()
        },
    }

    with open('results/terminal_token_taxonomy.json', 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to results/terminal_token_taxonomy.json")


if __name__ == '__main__':
    main()
