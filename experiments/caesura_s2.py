"""
Caesura and Information-Theoretic Bisection

Research question: Does mid-line punctuation (a proxy for caesura) function as
an information-theoretic reset, causing elevated S2 in tokens that immediately
follow it?

In classical prosody, the caesura is a midline pause that divides each line into
two hemistichs. Information-theoretically, we hypothesize it functions as a
partial context reset: the second hemistich begins with slightly higher entropy
(less constrained prediction) and thus allows greater poet deviation (higher S2).

We also compare: line-initial tokens, post-caesura tokens, and all other tokens.
"""

import json
import re
from collections import defaultdict
import statistics

PUNCT_CAESURA = {',', ';', ':', '—', '--', '–'}
NEWLINE_TOKENS = {'\n', '\r\n', '\r'}
STANZA_BREAK_THRESHOLD = 0.9  # filter: p_newline >= 0.9


def load_corpus(path='results/corpus_results.json'):
    with open(path) as f:
        return json.load(f)


def get_line_groups(tokens):
    """Group tokens into lines by splitting on newline tokens."""
    lines = []
    current_line = []
    for tok in tokens:
        if tok['token'].strip() in ('', ) and '\n' in tok['token']:
            if current_line:
                lines.append(current_line)
            current_line = []
        elif tok['token'] == '\n':
            if current_line:
                lines.append(current_line)
            current_line = []
        else:
            current_line.append(tok)
    if current_line:
        lines.append(current_line)
    return lines


def classify_tokens_in_poem(tokens):
    """
    Classify each token as:
      - 'line_initial'    : first content token of a line (excluding newline artifacts)
      - 'post_caesura'    : immediately follows mid-line punctuation
      - 'caesura_punct'   : the mid-line punctuation itself
      - 'other'           : all other tokens
      - 'skip'            : stanza-break artifacts (p_newline >= 0.9) or pure punctuation

    Returns list of (token_dict, category) pairs.
    """
    lines = get_line_groups(tokens)
    classified = []

    for line in lines:
        n = len(line)
        if n == 0:
            continue

        # Identify mid-line punctuation positions (not first or last token)
        # "mid-line" = positions 1 through n-2 (0-indexed), i.e., not the very first or last token
        # We also require the line to have at least 4 tokens to have a true "interior"
        caesura_positions = set()
        if n >= 4:
            for i, tok in enumerate(line):
                if i == 0 or i == n - 1:
                    continue
                stripped = tok['token'].strip()
                if stripped in PUNCT_CAESURA or tok['token'] in PUNCT_CAESURA:
                    # Must be in the interior 25-75% of the line by token count
                    # (avoid line-ending commas miscounted as mid-line)
                    if 0.2 <= i / n <= 0.85:
                        caesura_positions.add(i)

        for i, tok in enumerate(line):
            if tok['p_newline'] >= STANZA_BREAK_THRESHOLD:
                classified.append((tok, 'skip'))
                continue

            if i == 0:
                classified.append((tok, 'line_initial'))
            elif i in caesura_positions:
                classified.append((tok, 'caesura_punct'))
            elif (i - 1) in caesura_positions:
                classified.append((tok, 'post_caesura'))
            else:
                classified.append((tok, 'other'))

    return classified


def analyze_caesura(data):
    categories = defaultdict(list)
    poet_data = defaultdict(lambda: defaultdict(list))
    era_data = defaultdict(lambda: defaultdict(list))
    caesura_line_examples = []

    for item in data:
        meta = item['metadata']
        tokens = item['tokens']
        classified = classify_tokens_in_poem(tokens)

        for tok, cat in classified:
            if cat == 'skip':
                continue
            # Skip pure punctuation / structural tokens for s2 analysis
            stripped = tok['token'].strip()
            if stripped in PUNCT_CAESURA or stripped in ('', "'", '"', '(', ')', '[', ']'):
                continue
            categories[cat].append(tok['s2'])
            poet_data[meta['author']][cat].append(tok['s2'])
            era_data[meta['era']][cat].append(tok['s2'])

        # Collect some line-level examples: lines with caesura
        lines = get_line_groups(tokens)
        for line in lines:
            n = len(line)
            if n < 4:
                continue
            # find caesura positions
            for i, tok in enumerate(line):
                if i == 0 or i == n - 1:
                    continue
                stripped = tok['token'].strip()
                if stripped in PUNCT_CAESURA and 0.2 <= i / n <= 0.85:
                    # get post-caesura token
                    if i + 1 < n:
                        post = line[i + 1]
                        pre_tokens = line[max(0, i-3):i]
                        pre_text = ''.join(t['token'] for t in pre_tokens)
                        post_text = post['token']
                        if post['p_newline'] < STANZA_BREAK_THRESHOLD:
                            caesura_line_examples.append({
                                'title': meta['title'],
                                'author': meta['author'],
                                'line': ''.join(t['token'] for t in line),
                                'caesura_char': tok['token'],
                                'post_caesura_token': post['token'],
                                'post_caesura_s2': round(post['s2'], 3),
                                'pre_context': pre_text,
                            })

    # Sort examples by post-caesura S2 (highest first)
    caesura_line_examples.sort(key=lambda x: x['post_caesura_s2'], reverse=True)

    return categories, poet_data, era_data, caesura_line_examples


def stats_summary(values):
    if not values:
        return {'n': 0, 'mean': None, 'median': None, 'pos_pct': None, 'std': None}
    pos = sum(1 for v in values if v > 0)
    return {
        'n': len(values),
        'mean': round(statistics.mean(values), 4),
        'median': round(statistics.median(values), 4),
        'pos_pct': round(100 * pos / len(values), 1),
        'std': round(statistics.stdev(values) if len(values) > 1 else 0, 4),
    }


def run():
    data = load_corpus()
    categories, poet_data, era_data, examples = analyze_caesura(data)

    results = {
        'global_stats': {cat: stats_summary(vals) for cat, vals in categories.items()},
        'poet_stats': {
            poet: {cat: stats_summary(vals) for cat, vals in cats.items()}
            for poet, cats in poet_data.items()
            if any(len(v) >= 10 for v in cats.values())
        },
        'era_stats': {
            era: {cat: stats_summary(vals) for cat, vals in cats.items()}
            for era, cats in era_data.items()
        },
        'top_post_caesura_examples': examples[:30],
        'low_post_caesura_examples': examples[-20:],
    }

    with open('results/caesura_s2.json', 'w') as f:
        json.dump(results, f, indent=2)

    print("=== CAESURA AND S2: GLOBAL RESULTS ===\n")
    print(f"{'Category':<20} {'N':>7} {'Mean S2':>9} {'Median S2':>10} {'+S2 %':>7} {'StdDev':>8}")
    print("-" * 65)
    for cat in ['line_initial', 'post_caesura', 'other']:
        s = results['global_stats'].get(cat, {})
        if s.get('n', 0) > 0:
            print(f"{cat:<20} {s['n']:>7} {s['mean']:>9.4f} {s['median']:>10.4f} {s['pos_pct']:>6.1f}% {s['std']:>8.4f}")

    print("\n=== TOP 10 POST-CAESURA HIGH-S2 EXAMPLES ===\n")
    for ex in examples[:10]:
        print(f"  [{ex['author']}] Line: ...{ex['pre_context']}{ex['caesura_char']}{ex['post_caesura_token']}...")
        print(f"    Post-caesura token: {repr(ex['post_caesura_token'])} | S2 = {ex['post_caesura_s2']}")
        print()

    return results


if __name__ == '__main__':
    run()
