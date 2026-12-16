"""
Rhetorical Question S2 Analysis
--------------------------------
Hypothesis: Interrogative sentences (questions) produce distinct S2 signatures
compared to declarative sentences. Specifically:
  1. Tokens immediately before '?' (the climax of the question) show elevated S2
  2. Question-opening words (What/Who/How/Why/Where/When/Which) show high S2
     because GPT-2 is trained on prose where questions are less common than poetry
  3. Rhetorical/apostrophic 'O' also creates a distinctive S2 signature
"""

import json
import re
from pathlib import Path
from collections import defaultdict
import statistics

RESULTS_PATH = Path("results/corpus_results.json")
OUT_PATH = Path("results/rhetorical_question_s2.json")

QUESTION_OPENERS = {
    'what', 'who', 'whom', 'whose', 'which', 'where', 'when', 'why', 'how',
    'is', 'are', 'was', 'were', 'do', 'does', 'did', 'have', 'has', 'had',
    'can', 'could', 'will', 'would', 'shall', 'should', 'may', 'might', 'must'
}

APOSTROPHIC = {'o', 'oh', 'ah', 'alas', 'hark', 'lo', 'behold'}

def is_artifact(tok):
    return tok.get('p_newline', 0) >= 0.9

def classify_sentence_type(tokens):
    """
    For each token, determine if it's in a question sentence or declarative sentence.
    Returns list of (token, sentence_type) where sentence_type is 'question', 'declarative', or 'other'
    """
    # Reconstruct text to find sentences
    text = "".join(t['token'] for t in tokens)

    # Split on sentence-ending punctuation
    # We'll do a simpler token-level approach: track whether the current
    # sentence ends with '?' or not

    results = []
    current_sentence_tokens = []

    for tok in tokens:
        current_sentence_tokens.append(tok)
        raw = tok['token']

        # Check if this token ends a sentence
        if any(c in raw for c in ['.', '!', '?', '\n\n']):
            # Determine type
            combined = "".join(t['token'] for t in current_sentence_tokens)
            if '?' in combined:
                stype = 'question'
            else:
                stype = 'declarative'

            for t in current_sentence_tokens:
                results.append((t, stype))
            current_sentence_tokens = []

    # Remaining tokens in last (unterminated) sentence
    for t in current_sentence_tokens:
        results.append((t, 'declarative'))

    return results

def analyze():
    data = json.loads(RESULTS_PATH.read_text())

    # Filter English only, skip artifacts
    poems_en = [p for p in data if p['metadata'].get('language', 'en') == 'en']

    # Aggregate stats
    # 1. By sentence type (question vs declarative)
    q_s2 = []
    d_s2 = []

    # 2. Pre-question-mark tokens (1–5 tokens before '?')
    pre_q_s2 = defaultdict(list)  # offset -> [s2_values]

    # 3. Post-question-mark tokens
    post_q_s2 = defaultdict(list)

    # 4. Question opener words
    q_opener_s2 = []
    non_opener_start_s2 = []

    # 5. Apostrophic 'O!'
    apostrophic_s2 = []

    # 6. By poet: question frequency and avg S2 in questions
    poet_question_stats = defaultdict(lambda: {'q_tokens': [], 'd_tokens': [], 'poems': 0})

    # 7. Era stats
    era_question_stats = defaultdict(lambda: {'q_tokens': [], 'd_tokens': []})

    # 8. Examples catalog
    question_examples = []

    for poem in poems_en:
        tokens = [t for t in poem['tokens'] if not is_artifact(t)]
        if not tokens:
            continue

        author = poem['metadata'].get('author', 'Unknown')
        era = poem['metadata'].get('era', 'unknown')
        title = poem['metadata'].get('title', 'Untitled')

        classified = classify_sentence_type(tokens)

        for i, (tok, stype) in enumerate(classified):
            s2 = tok['s2']
            token_text = tok['token'].strip().lower()

            if stype == 'question':
                q_s2.append(s2)
                poet_question_stats[author]['q_tokens'].append(s2)
                era_question_stats[era]['q_tokens'].append(s2)
            else:
                d_s2.append(s2)
                poet_question_stats[author]['d_tokens'].append(s2)
                era_question_stats[era]['d_tokens'].append(s2)

            # Question opener detection (at sentence start positions)
            if i == 0 or '?' in classified[i-1][0]['token'] or '.' in classified[i-1][0]['token']:
                if token_text in QUESTION_OPENERS:
                    q_opener_s2.append(s2)
                else:
                    non_opener_start_s2.append(s2)

            # Apostrophic O detection
            if token_text in APOSTROPHIC:
                apostrophic_s2.append(s2)

        # Pre/post question-mark analysis
        all_tokens = poem['tokens']  # use all tokens for position finding
        for j, tok in enumerate(all_tokens):
            if '?' in tok['token']:
                # Tokens leading up to this '?'
                for offset in range(1, 6):
                    idx = j - offset
                    if idx >= 0 and not is_artifact(all_tokens[idx]):
                        pre_q_s2[offset].append(all_tokens[idx]['s2'])

                # Tokens following this '?'
                for offset in range(1, 6):
                    idx = j + offset
                    if idx < len(all_tokens) and not is_artifact(all_tokens[idx]):
                        post_q_s2[offset].append(all_tokens[idx]['s2'])

                # Collect example if striking
                if j >= 3:
                    context_start = max(0, j-5)
                    context_tokens = [t['token'] for t in all_tokens[context_start:j+1]]
                    context = "".join(context_tokens)
                    if j > 0 and not is_artifact(all_tokens[j-1]):
                        pre_s2 = all_tokens[j-1]['s2']
                        if pre_s2 > 5.0:
                            question_examples.append({
                                'poem': title,
                                'author': author,
                                'context': context.strip(),
                                'pre_s2': round(pre_s2, 2),
                                'token': all_tokens[j-1]['token'].strip()
                            })

        poet_question_stats[author]['poems'] += 1

    # Compute summaries
    def safe_mean(lst):
        return round(statistics.mean(lst), 4) if lst else None

    def safe_std(lst):
        return round(statistics.stdev(lst), 4) if len(lst) > 1 else None

    # Pre-Q-mark gradient
    pre_qmark_gradient = {}
    for offset, vals in sorted(pre_q_s2.items()):
        pre_qmark_gradient[f"offset_minus_{offset}"] = {
            'mean_s2': safe_mean(vals),
            'n': len(vals)
        }

    post_qmark_gradient = {}
    for offset, vals in sorted(post_q_s2.items()):
        post_qmark_gradient[f"offset_plus_{offset}"] = {
            'mean_s2': safe_mean(vals),
            'n': len(vals)
        }

    # Poet stats: question ratio and S2 lift
    poet_rows = []
    for author, stats in poet_question_stats.items():
        q = stats['q_tokens']
        d = stats['d_tokens']
        total = len(q) + len(d)
        if total < 20:
            continue
        q_ratio = len(q) / total if total > 0 else 0
        q_lift = (safe_mean(q) or 0) - (safe_mean(d) or 0)
        poet_rows.append({
            'author': author,
            'q_tokens': len(q),
            'd_tokens': len(d),
            'q_ratio': round(q_ratio, 3),
            'mean_s2_q': safe_mean(q),
            'mean_s2_d': safe_mean(d),
            's2_lift_in_questions': round(q_lift, 4) if q and d else None
        })
    poet_rows.sort(key=lambda x: (x['s2_lift_in_questions'] or -99), reverse=True)

    # Era stats
    era_rows = []
    for era, stats in era_question_stats.items():
        q = stats['q_tokens']
        d = stats['d_tokens']
        total = len(q) + len(d)
        if total < 50:
            continue
        q_ratio = len(q) / total if total > 0 else 0
        q_lift = (safe_mean(q) or 0) - (safe_mean(d) or 0)
        era_rows.append({
            'era': era,
            'q_ratio': round(q_ratio, 3),
            'mean_s2_q': safe_mean(q),
            'mean_s2_d': safe_mean(d),
            's2_lift_in_questions': round(q_lift, 4) if q and d else None
        })
    era_rows.sort(key=lambda x: (x['s2_lift_in_questions'] or -99), reverse=True)

    # Sort and trim examples
    question_examples.sort(key=lambda x: x['pre_s2'], reverse=True)
    question_examples = question_examples[:30]

    result = {
        'global_stats': {
            'n_question_tokens': len(q_s2),
            'n_declarative_tokens': len(d_s2),
            'mean_s2_questions': safe_mean(q_s2),
            'mean_s2_declarative': safe_mean(d_s2),
            'std_s2_questions': safe_std(q_s2),
            'std_s2_declarative': safe_std(d_s2),
            's2_lift_questions': round(safe_mean(q_s2) - safe_mean(d_s2), 4),
            'q_opener_mean_s2': safe_mean(q_opener_s2),
            'non_opener_start_mean_s2': safe_mean(non_opener_start_s2),
            'apostrophic_mean_s2': safe_mean(apostrophic_s2),
            'n_q_openers': len(q_opener_s2),
            'n_apostrophic': len(apostrophic_s2),
        },
        'pre_qmark_gradient': pre_qmark_gradient,
        'post_qmark_gradient': post_qmark_gradient,
        'poet_question_stats': poet_rows[:20],
        'era_question_stats': era_rows,
        'high_s2_question_examples': question_examples,
    }

    OUT_PATH.write_text(json.dumps(result, indent=2))
    print(f"Results written to {OUT_PATH}")

    # Print summary
    g = result['global_stats']
    print(f"\nGlobal S2 comparison:")
    print(f"  Questions:    mean S2 = {g['mean_s2_questions']:.4f} (n={g['n_question_tokens']:,})")
    print(f"  Declarative:  mean S2 = {g['mean_s2_declarative']:.4f} (n={g['n_declarative_tokens']:,})")
    print(f"  S2 lift in questions: {g['s2_lift_questions']:+.4f}")
    print(f"\nPre-?-mark gradient (tokens leading into '?'):")
    for k, v in sorted(result['pre_qmark_gradient'].items()):
        print(f"  {k}: mean S2 = {v['mean_s2']:.4f} (n={v['n']})")
    print(f"\nPost-?-mark gradient (tokens after '?'):")
    for k, v in sorted(result['post_qmark_gradient'].items()):
        print(f"  {k}: mean S2 = {v['mean_s2']:.4f} (n={v['n']})")

    return result

if __name__ == '__main__':
    analyze()
