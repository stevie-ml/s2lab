"""
Noun Taxonomy and S2: What Categories of Nouns Generate the Most Surprise?

Using the POS budget classifier (function word enumeration + suffix heuristics),
extract all noun-classified tokens from the corpus and categorize them by:
  1. Semantic domain (body, nature, abstract, time, place, artifact, person)
  2. Word length and frequency proxy (short vs long words)
  3. Capitalization type (lowercase common noun vs Dickinson-style capitalized abstract)

Compares top-S2 nouns vs bottom-S2 nouns to build a "noun surprise taxonomy".
Also runs the Dickinson PROPN deep-dive: are her high-S2 capitalized tokens
true proper nouns (names) or capitalized abstractions?
"""

import sys
import json
import re
from collections import defaultdict, Counter

sys.path.insert(0, '/home/user/s2lab')

RESULTS_PATH = "results/corpus_results.json"

# ── Closed-class function word lists ──────────────────────────────────────
DETERMINERS = {'the', 'a', 'an', 'this', 'that', 'these', 'those', 'my', 'your',
               'his', 'her', 'its', 'our', 'their', 'some', 'any', 'every', 'all',
               'both', 'each', 'few', 'more', 'most', 'other', 'such', 'what', 'which'}
PREPOSITIONS = {'of', 'in', 'to', 'for', 'on', 'with', 'at', 'by', 'from', 'up',
                'about', 'into', 'through', 'during', 'before', 'after', 'above',
                'below', 'between', 'under', 'over', 'out', 'off', 'against',
                'without', 'within', 'along', 'across', 'behind', 'beyond', 'near',
                'down', 'since', 'until', 'upon', 'around', 'among', 'throughout',
                'except', 'toward', 'towards', 'past', 'per', 'via', 'versus'}
CONJUNCTIONS = {'and', 'but', 'or', 'nor', 'for', 'yet', 'so', 'because', 'although',
                'though', 'while', 'if', 'unless', 'when', 'where', 'as', 'than',
                'that', 'since', 'until', 'whether', 'neither', 'either', 'both',
                'not', 'only', 'just'}
AUXILIARIES = {'is', 'are', 'was', 'were', 'be', 'been', 'being', 'has', 'have',
               'had', 'do', 'does', 'did', 'will', 'would', 'shall', 'should',
               'may', 'might', 'must', 'can', 'could', 'need', 'dare', 'ought'}
PRONOUNS = {'i', 'me', 'my', 'myself', 'we', 'us', 'our', 'ourselves', 'you',
            'your', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself',
            'she', 'her', 'hers', 'herself', 'it', 'its', 'itself', 'they',
            'them', 'their', 'theirs', 'themselves', 'who', 'whom', 'whose',
            'what', 'which', 'that', 'this', 'these', 'those', 'one', 'ones'}

FUNCTION_WORDS = DETERMINERS | PREPOSITIONS | CONJUNCTIONS | AUXILIARIES | PRONOUNS

# ── Semantic domain keyword lists (heuristic) ─────────────────────────────
BODY_WORDS = {'hand', 'hands', 'eye', 'eyes', 'face', 'head', 'heart', 'mouth',
              'arm', 'arms', 'foot', 'feet', 'body', 'skin', 'bone', 'blood',
              'breath', 'voice', 'hair', 'lip', 'lips', 'breast', 'shoulder',
              'neck', 'back', 'knee', 'finger', 'fingers', 'ear', 'ears', 'tongue',
              'throat', 'chest', 'soul', 'mind', 'brain', 'flesh', 'wing', 'wings'}

NATURE_WORDS = {'light', 'sun', 'moon', 'star', 'stars', 'sky', 'earth', 'sea',
                'water', 'wind', 'fire', 'rain', 'snow', 'cloud', 'clouds', 'storm',
                'tree', 'trees', 'flower', 'flowers', 'grass', 'leaf', 'leaves',
                'stone', 'rock', 'river', 'ocean', 'hill', 'mountain', 'shore',
                'field', 'wood', 'forest', 'bird', 'birds', 'night', 'day', 'dawn',
                'dark', 'darkness', 'shadow', 'shadows', 'wave', 'waves', 'rose',
                'garden', 'spring', 'summer', 'autumn', 'winter', 'air', 'ground'}

TIME_WORDS = {'time', 'day', 'night', 'year', 'years', 'moment', 'hour', 'hours',
              'morning', 'evening', 'noon', 'midnight', 'age', 'ages', 'past',
              'present', 'future', 'century', 'lifetime', 'eternity', 'forever',
              'dawn', 'dusk', 'season', 'seasons', 'today', 'yesterday', 'tomorrow',
              'now', 'then', 'always', 'never', 'once', 'still', 'long'}

ABSTRACT_WORDS = {'love', 'death', 'life', 'hope', 'fear', 'joy', 'grief', 'pain',
                  'beauty', 'truth', 'god', 'soul', 'heaven', 'hell', 'fate', 'dream',
                  'dreams', 'memory', 'silence', 'peace', 'war', 'power', 'glory',
                  'freedom', 'justice', 'mercy', 'grace', 'faith', 'doubt', 'desire',
                  'thought', 'thoughts', 'word', 'words', 'name', 'names', 'self',
                  'spirit', 'nature', 'world', 'nothing', 'everything', 'something',
                  'anything', 'darkness', 'light', 'wonder', 'sorrow', 'despair',
                  'bliss', 'loss', 'longing', 'loneliness', 'solitude', 'eternity'}


def classify_pos(token_str):
    """Rule-based POS classifier matching the existing s2_pos_budget.py approach."""
    s = token_str.strip()
    if not s or not s[0].isalpha() and not (len(s) > 1 and s[0] == "'"):
        return "PUNCT"
    lower = s.lower()
    if lower in FUNCTION_WORDS:
        return "FUNC"
    if lower in PRONOUNS:
        return "PRON"
    if lower in AUXILIARIES:
        return "AUX"
    # Suffix heuristics
    if s.endswith("'s") or s.endswith("s'"):
        return "NOUN"
    if lower.endswith(('tion', 'sion', 'ment', 'ness', 'ity', 'ance', 'ence',
                       'ship', 'hood', 'dom', 'ism', 'ist', 'age', 'ure', 'ry',
                       'ery', 'ary', 'ory')):
        return "NOUN"
    if lower.endswith(('ful', 'less', 'ous', 'ious', 'ive', 'able', 'ible',
                       'al', 'ical', 'ish', 'esque', 'ward', 'wards')):
        return "ADJ"
    if lower.endswith(('ly',)):
        return "ADV"
    if lower.endswith(('ing', 'ed', 'en')):
        return "VERB"
    if lower.endswith(('ize', 'ise', 'ify', 'ate', 'en')):
        return "VERB"
    # Capitalization heuristic: mid-sentence caps = PROPN or Dickinson abstraction
    if s[0].isupper() and len(s) > 1:
        return "PROPN"
    return "NOUN"  # default open-class


def classify_noun_domain(word):
    """Classify a noun into semantic domain."""
    lower = word.lower().strip("'s").strip()
    if lower in BODY_WORDS:
        return "body"
    if lower in NATURE_WORDS:
        return "nature"
    if lower in TIME_WORDS:
        return "time"
    if lower in ABSTRACT_WORDS:
        return "abstract"
    # Length heuristic: short words tend to be more common/expected
    if len(lower) <= 4:
        return "short_common"
    if len(lower) >= 10:
        return "long_rare"
    return "other"


def is_capitalized_abstraction(word, is_sentence_start):
    """
    Detect Dickinson-style capitalized abstractions.
    A word is a capitalized abstraction if:
    - It starts with a capital letter
    - It is NOT at the start of a line/sentence
    - It is NOT a typical proper name (first/last name pattern)
    """
    if not word or not word[0].isupper():
        return False
    if is_sentence_start:
        return False
    lower = word.lower()
    # Check if it's a known abstract/concrete noun capitalized as abstraction
    all_known = BODY_WORDS | NATURE_WORDS | TIME_WORDS | ABSTRACT_WORDS
    if lower in all_known:
        return True
    # Short common words capitalized mid-sentence are likely abstractions
    if len(word) >= 4 and word.isalpha():
        return True
    return False


def load_results():
    with open(RESULTS_PATH) as f:
        return json.load(f)


def run_noun_taxonomy(results):
    """Main analysis: noun taxonomy by S2 quintile."""

    # Collect all noun tokens (non-stanza-break artifact)
    noun_tokens = []

    for poem in results:
        meta = poem.get('metadata', {})
        era = meta.get('era', '')
        author = meta.get('author', '')
        tokens = poem.get('tokens', [])

        for i, tok in enumerate(tokens):
            # Skip stanza-break artifact positions
            if tok.get('p_newline', 0) >= 0.9:
                continue

            token_str = tok.get('token', '')
            s2 = tok.get('s2', 0)

            # Determine position context (sentence-start heuristic)
            prev_tok = tokens[i-1].get('token', '') if i > 0 else ''
            is_sentence_start = (prev_tok.strip() in ('', '\n') or
                                 prev_tok.strip().endswith(('.', '!', '?', '—')))

            pos = classify_pos(token_str)

            if pos == "NOUN":
                domain = classify_noun_domain(token_str)
                noun_tokens.append({
                    'word': token_str.strip(),
                    'lower': token_str.strip().lower(),
                    's2': s2,
                    'domain': domain,
                    'era': era,
                    'author': author,
                    'capitalized': token_str.strip()[0].isupper() if token_str.strip() else False,
                    'is_sentence_start': is_sentence_start,
                })
            elif pos == "PROPN":
                is_cap_abs = is_capitalized_abstraction(token_str.strip(), is_sentence_start)
                noun_tokens.append({
                    'word': token_str.strip(),
                    'lower': token_str.strip().lower(),
                    's2': s2,
                    'domain': 'capitalized_abstract' if is_cap_abs else 'proper_name',
                    'era': era,
                    'author': author,
                    'capitalized': True,
                    'is_sentence_start': is_sentence_start,
                    'is_propn': True,
                })

    return noun_tokens


def analyze_quintiles(noun_tokens):
    """Analyze top vs bottom quintile nouns."""
    # Sort by S2
    sorted_nouns = sorted(noun_tokens, key=lambda x: x['s2'])
    n = len(sorted_nouns)
    q = n // 5

    bottom_quintile = sorted_nouns[:q]
    top_quintile = sorted_nouns[-q:]

    # Domain distributions
    def domain_dist(tokens):
        counts = Counter(t['domain'] for t in tokens)
        total = len(tokens)
        return {k: v/total for k, v in counts.most_common()}

    # Most common words
    def top_words(tokens, n=20):
        counts = Counter(t['lower'] for t in tokens)
        return counts.most_common(n)

    return {
        'n_total': n,
        'n_per_quintile': q,
        'bottom_quintile': {
            'avg_s2': sum(t['s2'] for t in bottom_quintile) / len(bottom_quintile),
            'domains': domain_dist(bottom_quintile),
            'top_words': top_words(bottom_quintile),
        },
        'top_quintile': {
            'avg_s2': sum(t['s2'] for t in top_quintile) / len(top_quintile),
            'domains': domain_dist(top_quintile),
            'top_words': top_words(top_quintile),
        },
    }


def analyze_domains(noun_tokens):
    """Average S2 by semantic domain."""
    domain_data = defaultdict(list)
    for t in noun_tokens:
        domain_data[t['domain']].append(t['s2'])

    results = {}
    for domain, s2_list in domain_data.items():
        results[domain] = {
            'n': len(s2_list),
            'avg_s2': sum(s2_list) / len(s2_list),
            'median_s2': sorted(s2_list)[len(s2_list)//2],
            'pct_positive': sum(1 for s in s2_list if s > 0) / len(s2_list),
        }
    return results


def analyze_dickinson_propn(results):
    """Deep-dive: Dickinson's PROPN strategy."""
    dickinson_tokens = []
    other_tokens = []

    for poem in results:
        meta = poem.get('metadata', {})
        author = meta.get('author', '')
        tokens = poem.get('tokens', [])

        for i, tok in enumerate(tokens):
            if tok.get('p_newline', 0) >= 0.9:
                continue
            token_str = tok.get('token', '')
            s2 = tok.get('s2', 0)

            prev_tok = tokens[i-1].get('token', '') if i > 0 else ''
            is_sentence_start = (prev_tok.strip() in ('', '\n') or
                                 prev_tok.strip().endswith(('.', '!', '?', '—')))

            pos = classify_pos(token_str)
            if pos in ('NOUN', 'PROPN'):
                is_cap = token_str.strip()[0].isupper() if token_str.strip() else False
                is_mid_cap = is_cap and not is_sentence_start

                token_data = {
                    'word': token_str.strip(),
                    'lower': token_str.strip().lower(),
                    's2': s2,
                    'pos': pos,
                    'is_mid_cap': is_mid_cap,
                    'is_sentence_start': is_sentence_start,
                }

                if 'Dickinson' in author:
                    dickinson_tokens.append(token_data)
                else:
                    other_tokens.append(token_data)

    # Analyze Dickinson mid-sentence caps
    dick_mid_caps = [t for t in dickinson_tokens if t['is_mid_cap']]
    dick_normal = [t for t in dickinson_tokens if not t['is_mid_cap']]

    other_mid_caps = [t for t in other_tokens if t['is_mid_cap']]
    other_normal = [t for t in other_tokens if not t['is_mid_cap']]

    def stats(lst):
        if not lst:
            return {'n': 0, 'avg_s2': 0, 'pct_positive': 0}
        return {
            'n': len(lst),
            'avg_s2': sum(t['s2'] for t in lst) / len(lst),
            'pct_positive': sum(1 for t in lst if t['s2'] > 0) / len(lst),
            'top_words': Counter(t['lower'] for t in lst).most_common(15),
        }

    return {
        'dickinson': {
            'mid_sentence_caps': stats(dick_mid_caps),
            'normal_tokens': stats(dick_normal),
            'total_noun_tokens': len(dickinson_tokens),
            'pct_mid_cap': len(dick_mid_caps) / len(dickinson_tokens) if dickinson_tokens else 0,
        },
        'other_poets': {
            'mid_sentence_caps': stats(other_mid_caps),
            'normal_tokens': stats(other_normal),
            'total_noun_tokens': len(other_tokens),
            'pct_mid_cap': len(other_mid_caps) / len(other_tokens) if other_tokens else 0,
        },
    }


def main():
    print("Loading corpus results...")
    results = load_results()
    print(f"  {len(results)} poems loaded")

    print("\nClassifying noun tokens...")
    noun_tokens = run_noun_taxonomy(results)
    print(f"  {len(noun_tokens)} noun/PROPN tokens found")

    print("\nAnalyzing by S2 quintile...")
    quintile_analysis = analyze_quintiles(noun_tokens)

    print("\nAnalyzing by semantic domain...")
    domain_analysis = analyze_domains(noun_tokens)

    print("\nRunning Dickinson PROPN deep-dive...")
    dickinson_analysis = analyze_dickinson_propn(results)

    # Save results
    output = {
        'noun_tokens_count': len(noun_tokens),
        'quintile_analysis': quintile_analysis,
        'domain_analysis': domain_analysis,
        'dickinson_analysis': dickinson_analysis,
    }

    with open('results/noun_taxonomy_s2.json', 'w') as f:
        json.dump(output, f, indent=2)

    print("\n=== NOUN TAXONOMY RESULTS ===\n")

    print(f"Total noun/PROPN tokens analyzed: {len(noun_tokens)}")

    print("\n── Domain Analysis (avg S2 by semantic domain) ──")
    for domain, stats in sorted(domain_analysis.items(), key=lambda x: -x[1]['avg_s2']):
        print(f"  {domain:25s}  n={stats['n']:6d}  avg_S2={stats['avg_s2']:+.3f}  "
              f"+S2%={stats['pct_positive']:.0%}")

    print("\n── Bottom Quintile (most expected nouns) ──")
    q = quintile_analysis
    print(f"  avg S2: {q['bottom_quintile']['avg_s2']:.3f}")
    print(f"  domains: {q['bottom_quintile']['domains']}")
    print(f"  top words: {[w for w, _ in q['bottom_quintile']['top_words'][:15]]}")

    print("\n── Top Quintile (most surprising nouns) ──")
    print(f"  avg S2: {q['top_quintile']['avg_s2']:.3f}")
    print(f"  domains: {q['top_quintile']['domains']}")
    print(f"  top words: {[w for w, _ in q['top_quintile']['top_words'][:15]]}")

    print("\n── Dickinson PROPN Deep-Dive ──")
    d = dickinson_analysis
    print(f"  Dickinson mid-sentence capitalized nouns:")
    print(f"    n = {d['dickinson']['mid_sentence_caps']['n']}")
    print(f"    avg S2 = {d['dickinson']['mid_sentence_caps']['avg_s2']:+.3f}")
    print(f"    % positive S2 = {d['dickinson']['mid_sentence_caps']['pct_positive']:.0%}")
    print(f"    top words: {[w for w, _ in d['dickinson']['mid_sentence_caps'].get('top_words', [])[:12]]}")
    print(f"  Other poets mid-sentence capitalized nouns:")
    print(f"    n = {d['other_poets']['mid_sentence_caps']['n']}")
    print(f"    avg S2 = {d['other_poets']['mid_sentence_caps']['avg_s2']:+.3f}")
    print(f"    top words: {[w for w, _ in d['other_poets']['mid_sentence_caps'].get('top_words', [])[:12]]}")
    print(f"  Dickinson mid-cap rate: {d['dickinson']['pct_mid_cap']:.1%}")
    print(f"  Other poets mid-cap rate: {d['other_poets']['pct_mid_cap']:.1%}")

    print("\nSaved to results/noun_taxonomy_s2.json")
    return output


if __name__ == "__main__":
    main()
