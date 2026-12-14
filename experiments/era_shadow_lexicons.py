"""
Era Shadow Lexicons: What Does GPT-2 Expect at the Moment of Surprise?

At each high-S2 token, GPT-2's top alternatives form a "shadow vocabulary" —
the words the poet suppressed. By aggregating these across eras, we map
the characteristic expectation each era violates.

Key questions:
1. What POS classes does each era suppress (function words vs content words)?
2. What is the semantic register of the shadow vocabulary by era?
3. Do eras cluster by what they reject, not just what they choose?
4. Is there an "expectation baseline" that all eras share, and what deviates?
"""

import json
import re
from collections import Counter, defaultdict

S2_THRESHOLD = 2.5   # "significant surprise"
RANK_THRESHOLD = 50  # poet chose something model ranked below 50th

def is_word_token(tok):
    """Filter to genuine word tokens (skip punctuation, newlines, digits-only)."""
    t = tok.strip()
    if not t:
        return False
    if re.fullmatch(r'[^\w]+', t):  # all non-word chars
        return False
    if re.fullmatch(r'[\d\W]+', t):  # digits and symbols only
        return False
    if t in {'\n', '\r', '\t', ' '}:
        return False
    if len(t) <= 1 and not t.isalpha():
        return False
    return True

def normalise(tok):
    """Lowercase, strip leading space GPT-2 adds."""
    return tok.lstrip(' ').lower().strip()

# Simple POS classifier using word-shape heuristics
# (Full spaCy not available, use frequency-list heuristic)
FUNCTION_WORDS = {
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'of', 'for',
    'with', 'by', 'from', 'up', 'about', 'as', 'into', 'through', 'during',
    'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
    'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might',
    'shall', 'can', 'must', 'this', 'that', 'these', 'those', 'it', 'its',
    'he', 'she', 'they', 'we', 'you', 'i', 'my', 'your', 'his', 'her', 'their',
    'our', 'me', 'him', 'us', 'them', 'who', 'which', 'what', 'when', 'where',
    'not', 'no', 'nor', 'so', 'yet', 'if', 'then', 'than', 'because', 'while',
    'although', 'however', 'also', 'just', 'only', 'even', 'still', 'now',
    'here', 'there', 'more', 'most', 'some', 'any', 'all', 'each', 'both',
    'very', 'too', 'such', 'like', 'well', 'much', 'many', 'how', 'after',
    'before', 'over', 'under', 'again', 'further', 'once', 'own', 'same',
    'other', 'another', 'between', 'without', 'within', 'against', 'since',
}

NATURE_WORDS = {
    'sun', 'moon', 'star', 'stars', 'sky', 'wind', 'water', 'sea', 'ocean',
    'river', 'rain', 'snow', 'cloud', 'earth', 'ground', 'tree', 'trees',
    'flower', 'flowers', 'grass', 'light', 'dark', 'darkness', 'night', 'day',
    'morning', 'evening', 'spring', 'summer', 'autumn', 'winter', 'bird', 'birds',
    'stone', 'stones', 'hill', 'mountain', 'forest', 'wood', 'leaf', 'leaves',
    'bloom', 'breeze', 'wave', 'shore', 'shadow', 'shadows', 'fire', 'flame',
    'air', 'land', 'field', 'fields', 'garden', 'garden', 'rose', 'roses',
}

BODY_WORDS = {
    'hand', 'hands', 'eye', 'eyes', 'face', 'head', 'heart', 'mouth', 'lips',
    'blood', 'bone', 'bones', 'flesh', 'skin', 'body', 'arm', 'arms', 'leg',
    'foot', 'feet', 'breast', 'shoulder', 'neck', 'hair', 'voice', 'breath',
    'ear', 'ears', 'tongue', 'finger', 'fingers', 'soul', 'mind', 'brain',
}

ABSTRACT_WORDS = {
    'love', 'death', 'life', 'time', 'god', 'world', 'man', 'men', 'woman',
    'women', 'people', 'thing', 'things', 'way', 'days', 'night', 'place',
    'nothing', 'something', 'everything', 'thought', 'thoughts', 'dream', 'dreams',
    'hope', 'fear', 'joy', 'grief', 'truth', 'beauty', 'power', 'self', 'name',
    'soul', 'spirit', 'god', 'heaven', 'hell', 'fate', 'chance', 'memory',
    'silence', 'voice', 'word', 'words', 'sound', 'silence', 'pain', 'pleasure',
}

def classify_word(w):
    if w in FUNCTION_WORDS:
        return 'function'
    if w in NATURE_WORDS:
        return 'nature'
    if w in BODY_WORDS:
        return 'body'
    if w in ABSTRACT_WORDS:
        return 'abstract'
    # Heuristics: -tion, -ness, -ment, -ity → abstract
    if re.search(r'(tion|ness|ment|ity|ism|ance|ence)$', w):
        return 'abstract_derived'
    # -er, -or → agent
    if re.search(r'(er|or)$', w) and len(w) > 4:
        return 'agent'
    # -ing → gerund/verb
    if w.endswith('ing') and len(w) > 5:
        return 'verbal'
    # -ed → past
    if w.endswith('ed') and len(w) > 4:
        return 'verbal'
    # -ly → adverb
    if w.endswith('ly') and len(w) > 4:
        return 'adverb'
    return 'other_content'


def main():
    with open('results/corpus_results.json') as f:
        data = json.load(f)

    # Focus on main literary eras (enough poems for statistics)
    TARGET_ERAS = {
        'romantic': 'Romantic',
        'victorian': 'Victorian',
        '19th_century': '19th Century',
        'modernist': 'Modernist',
        'imagist': 'Imagist',
        'confessional': 'Confessional',
        'beat': 'Beat',
        'contemporary': 'Contemporary',
        'harlem_renaissance': 'Harlem Renaissance',
        'new_york_school': 'New York School',
        'language': 'Language Poetry',
    }

    # Aggregate shadow tokens by era
    # shadow = GPT-2's top alternative at high-S2 moments
    era_shadows = defaultdict(list)       # list of (token, prob) tuples
    era_actual  = defaultdict(list)       # actual chosen tokens at high-S2
    era_moments = defaultdict(int)        # count of high-S2 moments
    era_total   = defaultdict(int)        # count of all tokens

    for poem in data:
        era = poem['metadata']['era']
        if era not in TARGET_ERAS:
            continue
        for tok in poem['tokens']:
            if tok.get('token', '').strip() in {'\n', ''}:
                continue
            era_total[era] += 1
            s2 = tok.get('s2', 0)
            rank = tok.get('rank', 0)
            if s2 >= S2_THRESHOLD and rank >= RANK_THRESHOLD:
                era_moments[era] += 1
                actual_word = normalise(tok['token'])
                era_actual[era].append(actual_word)
                # Collect shadow alternatives
                for alt in tok.get('alternatives', [])[:5]:
                    alt_tok = normalise(alt['token'])
                    if is_word_token(alt_tok):
                        era_shadows[era].append((alt_tok, alt['prob']))

    # Build per-era statistics
    results = {}
    for era, label in TARGET_ERAS.items():
        if era not in era_shadows:
            continue
        # Top shadow words
        shadow_counts = Counter(t for t, _ in era_shadows[era])
        top_shadow = shadow_counts.most_common(30)

        # Category breakdown of shadow words
        cat_counts = Counter(classify_word(w) for w, _ in era_shadows[era])
        total_shadow = sum(cat_counts.values())
        cat_pct = {k: round(100*v/total_shadow, 1) for k, v in cat_counts.most_common()}

        # Function word rate in shadow
        function_shadow_rate = round(100 * cat_counts.get('function', 0) / max(1, total_shadow), 1)

        # Top actual chosen words at high-S2
        actual_counts = Counter(era_actual[era])
        top_actual = actual_counts.most_common(20)

        # Overlap: how many top-10 shadow words appear in top-10 actual?
        shadow_top10 = {w for w, _ in top_shadow[:10]}
        actual_top10 = {w for w, _ in top_actual[:10]}
        overlap = len(shadow_top10 & actual_top10)

        # S2 rate = high-S2 moments per token
        s2_rate = round(100 * era_moments[era] / max(1, era_total[era]), 2)

        results[era] = {
            'label': label,
            'n_poems': sum(1 for p in data if p['metadata']['era'] == era),
            'n_tokens': era_total[era],
            'n_high_s2': era_moments[era],
            's2_rate_pct': s2_rate,
            'top_shadow_words': top_shadow[:20],
            'top_actual_words': top_actual[:15],
            'shadow_category_pct': cat_pct,
            'function_shadow_rate': function_shadow_rate,
            'shadow_actual_overlap': overlap,
        }

    # Compute "universal shadow baseline": top suppressed words across ALL eras
    all_shadows = []
    for era in TARGET_ERAS:
        all_shadows.extend(era_shadows.get(era, []))
    universal = Counter(t for t, _ in all_shadows).most_common(30)
    all_actual = []
    for era in TARGET_ERAS:
        all_actual.extend(era_actual.get(era, []))
    universal_actual = Counter(all_actual).most_common(20)

    # Era divergence: for each era, compute which shadow words are OVER- or UNDER-represented
    # vs. the universal baseline
    baseline_freq = Counter(t for t, _ in all_shadows)
    baseline_total = sum(baseline_freq.values())

    era_divergence = {}
    for era in TARGET_ERAS:
        if era not in era_shadows:
            continue
        era_freq = Counter(t for t, _ in era_shadows[era])
        era_total_shadow = sum(era_freq.values())
        over = []
        under = []
        for word, era_cnt in era_freq.most_common(50):
            era_rate = era_cnt / max(1, era_total_shadow)
            base_rate = baseline_freq[word] / baseline_total
            if base_rate > 0.001:  # only common-enough baseline words
                ratio = era_rate / base_rate
                if ratio > 1.5:
                    over.append((word, round(ratio, 2)))
                elif ratio < 0.5:
                    under.append((word, round(ratio, 2)))
        era_divergence[era] = {
            'over_represented': sorted(over, key=lambda x: -x[1])[:10],
            'under_represented': sorted(under, key=lambda x: x[1])[:10],
        }

    output = {
        'metadata': {
            's2_threshold': S2_THRESHOLD,
            'rank_threshold': RANK_THRESHOLD,
            'description': 'Shadow lexicon = GPT-2 top alternatives at high-S2 moments, by era',
        },
        'universal_shadow_top30': universal,
        'universal_actual_top20': universal_actual,
        'era_results': results,
        'era_divergence': era_divergence,
    }

    with open('results/era_shadow_lexicons.json', 'w') as f:
        json.dump(output, f, indent=2)

    print("Done. Results written to results/era_shadow_lexicons.json")

    # Quick summary to stdout
    print(f"\nUniversal shadow top-10: {[w for w, _ in universal[:10]]}")
    print(f"\nS2 rate by era:")
    for era, label in TARGET_ERAS.items():
        if era in results:
            r = results[era]
            print(f"  {label:25s}: {r['s2_rate_pct']:5.2f}%  "
                  f"function shadow {r['function_shadow_rate']:5.1f}%  "
                  f"n_high_s2={r['n_high_s2']}")

    return output


if __name__ == '__main__':
    main()
