"""
Word Frequency vs S2: Are poetic surprises rare words or common words used unexpectedly?

Hypothesis: The Straussian gap can be achieved two ways:
1. RARE-WORD strategy: use unusual vocabulary in otherwise predictable positions
2. COMMON-WORD strategy: use common words where GPT-2 is confident something else comes

Separating these tells us whether poetry's information signature is primarily LEXICAL
(special vocabulary) or CONTEXTUAL (ordinary words in unusual positions).

Method:
- Collect all tokens across corpus with their S2 and conditional prob
- For each unique word, track its S2 distribution and its avg_prob (how often the model
  predicts it in those contexts = inverse of how contextually surprising it is)
- For each word, also track how often the model WASN'T expecting it at all (rank > 50)
- Cross-tabulate: high-S2 × rare-word vs high-S2 × common-word-in-unusual-position
"""

import json
import re
from collections import defaultdict
import statistics

RESULTS_FILE = "results/corpus_results.json"
FINDINGS_FILE = "findings/word_frequency_s2.md"
JSON_FILE = "findings/word_frequency_s2.json"

def load_data():
    with open(RESULTS_FILE) as f:
        return json.load(f)

def clean_token(tok):
    """Normalize token for comparison."""
    return tok.strip().lower()

def is_content_word(tok):
    """Rough filter: content words (not punctuation, not newlines)."""
    t = tok.strip()
    if not t or not any(c.isalpha() for c in t):
        return False
    # exclude very short function words
    if t.lower() in {'a', 'an', 'the', 'of', 'in', 'to', 'for', 'is', 'are',
                     'was', 'were', 'be', 'been', 'it', 'its', 'that', 'this',
                     'and', 'or', 'but', 'at', 'by', 'as', 'on', 'with',
                     'from', 'not', 'no', 'so', 'do', 'did', 'my', 'your',
                     'his', 'her', 'our', 'their', 'we', 'he', 'she', 'they',
                     'me', 'him', 'us', 'them', 'i', 'you', 'will', 'would',
                     'could', 'should', 'may', 'might', 'has', 'have', 'had'}:
        return False
    return True

def analyze(data):
    """
    For each unique token, compute:
    - appearances: count of times token appears in corpus
    - avg_s2: mean S2 across all appearances
    - median_s2: median S2
    - avg_prob: mean conditional probability (model's confidence it would appear)
    - pct_rank_gt50: fraction of times model ranked it >50 (truly unexpected)
    - pct_positive_s2: fraction of appearances with positive S2
    - poets_using: set of authors who use it in high-S2 contexts
    """
    # token_data[normalized_token] = list of dicts
    token_data = defaultdict(list)

    for poem in data:
        author = poem['metadata']['author']
        era = poem['metadata']['era']
        for tok in poem['tokens']:
            if tok.get('p_newline', 0) > 0.9:
                continue  # skip stanza-break artifacts
            t = tok['token']
            if not is_content_word(t):
                continue
            norm = clean_token(t)
            if not norm:
                continue
            token_data[norm].append({
                's2': tok['s2'],
                'prob': tok['prob'],
                'rank': tok['rank'],
                'author': author,
                'era': era,
            })

    results = []
    for word, appearances in token_data.items():
        if len(appearances) < 5:
            continue
        s2_vals = [a['s2'] for a in appearances]
        prob_vals = [a['prob'] for a in appearances]
        rank_vals = [a['rank'] for a in appearances]

        avg_s2 = statistics.mean(s2_vals)
        avg_prob = statistics.mean(prob_vals)
        avg_rank = statistics.mean(rank_vals)
        pct_rank_gt50 = sum(1 for r in rank_vals if r > 50) / len(rank_vals)
        pct_pos_s2 = sum(1 for s in s2_vals if s > 0) / len(s2_vals)
        high_s2_authors = set(a['author'] for a in appearances if a['s2'] > 2.0)

        results.append({
            'word': word,
            'count': len(appearances),
            'avg_s2': round(avg_s2, 3),
            'avg_prob': round(avg_prob, 4),
            'avg_rank': round(avg_rank, 1),
            'pct_rank_gt50': round(pct_rank_gt50, 3),
            'pct_pos_s2': round(pct_pos_s2, 3),
            'high_s2_authors': sorted(high_s2_authors),
        })

    return results

def classify_strategy(r):
    """
    Classify word into surprise strategy:
    - RARE_WORD: high avg_rank (model never predicts it) + high avg_s2
      → poet uses unusual vocabulary
    - CONTEXTUAL: low avg_rank (model sometimes predicts it) but still high avg_s2
      → poet uses it where model is confident of something else
    - PREDICTABLE: low avg_s2 (model usually right)
    - VOLATILE: mixed (high std, some contexts surprising some not)
    """
    if r['avg_s2'] > 1.0 and r['avg_rank'] > 100:
        return 'RARE_VOCAB'
    elif r['avg_s2'] > 1.0 and r['avg_rank'] <= 100:
        return 'CONTEXTUAL_REFRAME'
    elif r['avg_s2'] < -0.5:
        return 'PREDICTABLE'
    else:
        return 'MODERATE'

def bucket_by_s2(results):
    """Group words into S2 quartiles and examine frequency (avg_rank) pattern."""
    sorted_by_s2 = sorted(results, key=lambda r: r['avg_s2'])
    n = len(sorted_by_s2)
    q = n // 4
    buckets = {
        'Q1 (most predictable)': sorted_by_s2[:q],
        'Q2': sorted_by_s2[q:2*q],
        'Q3': sorted_by_s2[2*q:3*q],
        'Q4 (most surprising)': sorted_by_s2[3*q:],
    }

    bucket_stats = {}
    for label, group in buckets.items():
        if not group:
            continue
        avg_s2 = statistics.mean(r['avg_s2'] for r in group)
        avg_rank = statistics.mean(r['avg_rank'] for r in group)
        avg_prob = statistics.mean(r['avg_prob'] for r in group)
        pct_rare = sum(1 for r in group if r['avg_rank'] > 100) / len(group)
        bucket_stats[label] = {
            'n_words': len(group),
            'avg_s2': round(avg_s2, 3),
            'avg_rank': round(avg_rank, 1),
            'avg_prob': round(avg_prob, 4),
            'pct_rare_vocab': round(pct_rare, 3),
        }
    return bucket_stats

def top_words_by_category(results, n=15):
    """Top words in each strategy category."""
    for r in results:
        r['strategy'] = classify_strategy(r)

    rare_vocab = sorted([r for r in results if r['strategy'] == 'RARE_VOCAB'],
                        key=lambda r: -r['avg_s2'])
    contextual = sorted([r for r in results if r['strategy'] == 'CONTEXTUAL_REFRAME'],
                        key=lambda r: -r['avg_s2'])

    return rare_vocab[:n], contextual[:n]

def write_findings(results, bucket_stats, rare_vocab, contextual, data):
    """Write markdown findings file."""
    # Strategy counts
    for r in results:
        r['strategy'] = classify_strategy(r)
    strategy_counts = defaultdict(int)
    for r in results:
        strategy_counts[r['strategy']] += 1

    # Era breakdown: for high-S2 tokens, what fraction are rare vs contextual?
    era_tokens = defaultdict(lambda: {'rare': 0, 'contextual': 0, 'total': 0})
    for poem in data:
        era = poem['metadata']['era']
        for tok in poem['tokens']:
            if tok.get('p_newline', 0) > 0.9:
                continue
            if not is_content_word(tok['token']):
                continue
            if tok['s2'] > 1.0:
                era_tokens[era]['total'] += 1
                if tok['rank'] > 100:
                    era_tokens[era]['rare'] += 1
                else:
                    era_tokens[era]['contextual'] += 1

    # Only show eras with enough data
    era_rows = []
    for era, counts in era_tokens.items():
        if counts['total'] < 20:
            continue
        pct_rare = counts['rare'] / counts['total']
        era_rows.append((era, counts['total'], pct_rare, counts['rare'], counts['contextual']))
    era_rows.sort(key=lambda x: -x[2])

    # Find poet fingerprints: which poets use more rare-vocab vs contextual strategy?
    poet_tokens = defaultdict(lambda: {'rare': 0, 'contextual': 0, 'total': 0})
    for poem in data:
        author = poem['metadata']['author']
        for tok in poem['tokens']:
            if tok.get('p_newline', 0) > 0.9:
                continue
            if not is_content_word(tok['token']):
                continue
            if tok['s2'] > 1.0:
                poet_tokens[author]['total'] += 1
                if tok['rank'] > 100:
                    poet_tokens[author]['rare'] += 1
                else:
                    poet_tokens[author]['contextual'] += 1

    poet_rows = []
    for author, counts in poet_tokens.items():
        if counts['total'] < 15:
            continue
        pct_rare = counts['rare'] / counts['total']
        poet_rows.append((author, counts['total'], pct_rare, counts['rare'], counts['contextual']))

    # Top rare-vocab poets and contextual poets
    top_rare_poets = sorted(poet_rows, key=lambda x: -x[2])[:8]
    top_contextual_poets = sorted(poet_rows, key=lambda x: x[2])[:8]

    md = f"""# Rare Vocabulary vs. Contextual Reframing: Two Paths to Poetic Surprise

**Date:** 2026-11-29
**Research question:** When a poem achieves high S₂, is it because the poet chose a rare, unusual word (lexical rarity strategy) or because they used a common word in a position where GPT-2 was confident something else would appear (contextual reframing strategy)?

---

## Why This Matters

The Straussian gap (S₂ = surprisal − entropy) captures how much the poet's choice exceeds what the model's context-conditioned distribution predicted. But this gap can open in two structurally different ways:

1. **Rare vocabulary strategy**: The poet writes `phosphorescent` where GPT-2 almost never predicts it regardless of context. The word's low marginal frequency drives the surprise.
2. **Contextual reframing strategy**: The poet writes `nothing` where GPT-2 was 80% confident a noun phrase would continue. It's a common word in an unexpected slot.

These are distinct poetic operations. The rare-word strategy is about *lexical selection* — the poet reaching into an unusual register. The contextual strategy is about *syntactic/semantic placement* — the poet violating the grammar of expectation with everyday material.

---

## Method

- Corpus: 457 texts, all tokens with p(newline) < 0.9 and content-word filter
- For each unique word (≥ 5 appearances): compute avg_s2, avg_rank (rank in GPT-2's output distribution)
- **avg_rank > 100**: model rarely predicts this word at all → RARE VOCABULARY
- **avg_rank ≤ 100 but avg_s2 > 1.0**: model sometimes predicts it, but poet uses it in high-confidence slots → CONTEXTUAL REFRAME
- Analyze which strategy dominates by era and poet

---

## Results

### Strategy Classification

| Strategy | Words | Description |
|---|---|---|
| RARE_VOCAB | {strategy_counts['RARE_VOCAB']} | High avg_s2 AND high avg_rank (model rarely expects it) |
| CONTEXTUAL_REFRAME | {strategy_counts['CONTEXTUAL_REFRAME']} | High avg_s2 BUT low avg_rank (common word, surprising position) |
| MODERATE | {strategy_counts['MODERATE']} | Mixed S₂ profile |
| PREDICTABLE | {strategy_counts['PREDICTABLE']} | Consistently low S₂ |

### S₂ Quartile × Token Frequency

As tokens become more surprising (higher S₂ quartile), does avg_rank increase?

| Quartile | Words | Avg S₂ | Avg Rank | Avg Prob | % Rare Vocab (rank > 100) |
|---|---|---|---|---|---|
"""
    for label, stats in bucket_stats.items():
        md += f"| {label} | {stats['n_words']} | {stats['avg_s2']:.3f} | {stats['avg_rank']:.1f} | {stats['avg_prob']:.4f} | {stats['pct_rare_vocab']*100:.1f}% |\n"

    md += f"""
### Finding 1: Rare and Common Words Both Contribute to Surprise

{bucket_stats.get('Q4 (most surprising)', {}).get('pct_rare_vocab', 0)*100:.0f}% of Q4 (most surprising) words have avg_rank > 100 (true lexical rarities). The remaining {100 - bucket_stats.get('Q4 (most surprising)', {}).get('pct_rare_vocab', 0)*100:.0f}% are contextual reframings.

---

### Top RARE-VOCABULARY Surprises

Words that are intrinsically unusual — GPT-2 almost never predicts them regardless of context.

| Word | Count | Avg S₂ | Avg Rank | % Time +S₂ | High-S₂ Poets |
|---|---|---|---|---|---|
"""
    for r in rare_vocab:
        authors = ', '.join(r['high_s2_authors'][:3])
        md += f"| {r['word']} | {r['count']} | {r['avg_s2']:.3f} | {r['avg_rank']:.0f} | {r['pct_pos_s2']*100:.0f}% | {authors} |\n"

    md += f"""
### Top CONTEXTUAL-REFRAME Surprises

Common words placed in slots where GPT-2 was confident something else was coming.

| Word | Count | Avg S₂ | Avg Rank | % Time +S₂ | High-S₂ Poets |
|---|---|---|---|---|---|
"""
    for r in contextual:
        authors = ', '.join(r['high_s2_authors'][:3])
        md += f"| {r['word']} | {r['count']} | {r['avg_s2']:.3f} | {r['avg_rank']:.0f} | {r['pct_pos_s2']*100:.0f}% | {authors} |\n"

    md += f"""
---

### By Era: Which Eras Favor Each Strategy?

Percentage of high-S₂ content tokens (S₂ > 1.0) that are RARE VOCABULARY (rank > 100):

| Era | High-S₂ Tokens | % Rare Vocab | % Contextual | Dominant Strategy |
|---|---|---|---|---|
"""
    for era, total, pct_rare, rare, ctx in era_rows[:20]:
        strategy = 'Rare vocab' if pct_rare > 0.55 else ('Contextual' if pct_rare < 0.45 else 'Mixed')
        md += f"| {era} | {total} | {pct_rare*100:.0f}% | {(1-pct_rare)*100:.0f}% | {strategy} |\n"

    md += f"""
---

### By Poet: Who Uses Which Strategy?

**Most rare-vocabulary poets** (surprise through unusual words):

| Poet | High-S₂ Tokens | % Rare Vocab |
|---|---|---|
"""
    for author, total, pct_rare, rare, ctx in top_rare_poets:
        md += f"| {author} | {total} | {pct_rare*100:.0f}% |\n"

    md += f"""
**Most contextual-reframing poets** (surprise through common words in unexpected slots):

| Poet | High-S₂ Tokens | % Contextual |
|---|---|---|
"""
    for author, total, pct_rare, rare, ctx in top_contextual_poets:
        md += f"| {author} | {total} | {(1-pct_rare)*100:.0f}% |\n"

    md += """
---

## Interpretation

### The Two Economies of Poetic Surprise

**Rare-vocabulary surprise** (lexical path) is the strategy of poets who reach into Latin, Greek, archaism, technical registers, or invented forms. The surprise is "vertical" — moving up or down in the register hierarchy. The model's uncertainty is high because the word itself is infrequent in its training distribution.

**Contextual-reframe surprise** (syntactic path) is the strategy of poets who use the same words as prose but redistribute them. The surprise is "horizontal" — moving across the expectation space without leaving the common lexicon. The model is *confident* about what should come next and is then wrong despite — or because of — the word's ordinariness.

### Why This Distinction Matters

- Rare-vocab surprises tend to be *portable* across time — the word "phosphorescent" is rare regardless of era or reader
- Contextual surprises may be *culturally contingent* — what GPT-2 finds surprising in context reflects the statistical regularities of its training corpus (mostly contemporary English)
- A poet who achieves high S₂ through contextual reframing is specifically exploiting the gap between language's learned expectations and what the poem does with ordinary material

### Suggested Next Steps

1. Test whether rare-vocab S₂ is stable across model sizes (GPT-2 small vs medium) while contextual S₂ varies
2. Build a "contextual reframe lexicon" for each major poet — the words they systematically deploy against expectation
3. Check whether formal poetry (sonnets, villanelles) must use the contextual path (can't freely import rare vocabulary without violating meter)
"""

    with open(FINDINGS_FILE, 'w') as f:
        f.write(md)

    # Save JSON
    json_out = {
        'bucket_stats': bucket_stats,
        'strategy_counts': dict(strategy_counts),
        'top_rare_vocab': rare_vocab[:20],
        'top_contextual': contextual[:20],
        'era_breakdown': [
            {'era': e, 'total': t, 'pct_rare': r, 'rare': ra, 'contextual': c}
            for e, t, r, ra, c in era_rows
        ],
        'top_rare_poets': [
            {'author': a, 'total': t, 'pct_rare': r}
            for a, t, r, _, __ in top_rare_poets
        ],
        'top_contextual_poets': [
            {'author': a, 'total': t, 'pct_contextual': 1-r}
            for a, t, r, _, __ in top_contextual_poets
        ],
    }
    with open(JSON_FILE, 'w') as f:
        json.dump(json_out, f, indent=2)

    print(f"Findings written to {FINDINGS_FILE}")
    print(f"JSON written to {JSON_FILE}")

def main():
    print("Loading corpus data...")
    data = load_data()
    print(f"Loaded {len(data)} poems")

    print("Analyzing token frequency vs S2...")
    results = analyze(data)
    print(f"Found {len(results)} unique content words (≥5 appearances)")

    print("Bucketing by S2 quartile...")
    bucket_stats = bucket_by_s2(results)

    print("Finding top words by strategy...")
    rare_vocab, contextual = top_words_by_category(results)

    print(f"\nStrategy counts:")
    from collections import defaultdict
    sc = defaultdict(int)
    for r in results:
        sc[r['strategy']] += 1
    for k, v in sorted(sc.items()):
        print(f"  {k}: {v}")

    print("\nBucket stats:")
    for label, stats in bucket_stats.items():
        print(f"  {label}: avg_s2={stats['avg_s2']}, avg_rank={stats['avg_rank']}, pct_rare={stats['pct_rare_vocab']*100:.0f}%")

    print("\nTop rare-vocab surprises:")
    for r in rare_vocab[:5]:
        print(f"  '{r['word']}': avg_s2={r['avg_s2']}, avg_rank={r['avg_rank']:.0f}")

    print("\nTop contextual-reframe surprises:")
    for r in contextual[:5]:
        print(f"  '{r['word']}': avg_s2={r['avg_s2']}, avg_rank={r['avg_rank']:.0f}")

    write_findings(results, bucket_stats, rare_vocab, contextual, data)

if __name__ == '__main__':
    main()
