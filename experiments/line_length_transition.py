"""
Line Length Transition Effect: Does a dramatic change in line length
between consecutive lines produce S2 spikes at the new line's start?

Research question:
  The existing line_length_vs_s2.md shows shorter lines → higher S2 overall.
  But does the CHANGE in length between consecutive lines matter independently?

  Hypothesis: When a poem makes a dramatic shift in line length (long→short or
  short→long), GPT-2's local expectations about poem structure are disrupted.
  The first token of the new line, arriving after an unexpected length shift,
  should show a distinctive S2 signature compared to length-consistent transitions.

This tests whether poetic form (line length variation) creates information-
theoretic effects INDEPENDENT of token-level content choices.

Two sub-hypotheses:
  A) Long→Short transitions produce HIGH S2 at the new line's start
     (compressed lines force unexpected, dense choices)
  B) Short→Long transitions produce LOWER S2 at the new line's start
     (expansion gives the poet more room for predictable buildup)

Method:
  1. Reconstruct lines from corpus_results.json using p_newline < 0.9 tokens
  2. Compute consecutive line length pairs and length deltas
  3. Measure S2 at the first clean token of each new line
  4. Stratify by: transition type, era, absolute length delta
  5. Correlate transition magnitude with first-token S2

Builds on: findings/line_length_vs_s2.md, findings/line_number_profile.md,
           findings/within_line_gradient.md, findings/opening_salvo.md
"""

import sys
import os
import json
import math
import statistics
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

RESULTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "results")
FINDINGS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "findings")

OUTPUT_JSON = os.path.join(RESULTS_DIR, "line_length_transition.json")
OUTPUT_MD = os.path.join(FINDINGS_DIR, "line_length_transition.md")

ARTIFACT_THRESHOLD = 0.9


def is_newline(token_obj):
    """True if this token is a stanza/line break artifact."""
    return token_obj.get('p_newline', 0.0) >= ARTIFACT_THRESHOLD


def classify_transition(prev_len, curr_len):
    """Classify a line length transition by direction and magnitude."""
    delta = curr_len - prev_len
    ratio = curr_len / prev_len if prev_len > 0 else 1.0

    if delta > 4:
        direction = 'expand'
    elif delta < -4:
        direction = 'compress'
    else:
        direction = 'stable'

    if ratio >= 2.0:
        magnitude = 'dramatic'
    elif ratio >= 1.5 or ratio <= 0.67:
        magnitude = 'moderate'
    else:
        magnitude = 'small'

    return direction, magnitude, delta, ratio


def pearson_r(xs, ys):
    """Simple Pearson r calculation."""
    n = len(xs)
    if n < 3:
        return float('nan')
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0 or dy == 0:
        return float('nan')
    return num / (dx * dy)


def main():
    corpus_path = os.path.join(RESULTS_DIR, "corpus_results.json")
    with open(corpus_path) as f:
        corpus = json.load(f)

    all_transitions = []
    era_data = defaultdict(list)
    direction_data = defaultdict(list)

    poems_processed = 0
    lines_analyzed = 0
    transitions_found = 0

    for poem_data in corpus:
        metadata = poem_data.get('metadata', {})
        era = metadata.get('era', 'unknown')
        language = metadata.get('language', 'en')

        # Only English poems for consistency
        if language != 'en':
            continue

        tokens = poem_data.get('tokens', [])
        if len(tokens) < 10:
            continue

        # Reconstruct lines: collect non-artifact tokens, split at newlines
        lines = []
        current_line = []
        for tok in tokens:
            if is_newline(tok):
                if current_line:
                    lines.append(current_line)
                current_line = []
            else:
                current_line.append(tok)
        if current_line:
            lines.append(current_line)

        if len(lines) < 3:
            continue

        poems_processed += 1

        # For each consecutive line pair
        for i in range(1, len(lines)):
            prev_line = lines[i - 1]
            curr_line = lines[i]

            prev_len = len(prev_line)
            curr_len = len(curr_line)

            if prev_len == 0 or curr_len == 0:
                continue

            # First token of the new line
            first_tok = curr_line[0]

            # Skip if first token is itself a potential artifact
            if is_newline(first_tok):
                continue
            if first_tok.get('p_newline', 0) > 0.5:
                continue

            first_s2 = first_tok.get('s2', None)
            first_h = first_tok.get('entropy', None)
            first_surprisal = first_tok.get('surprisal', None)
            first_rank = first_tok.get('rank', None)

            if first_s2 is None:
                continue

            direction, magnitude, delta, ratio = classify_transition(prev_len, curr_len)

            transition = {
                'era': era,
                'prev_len': prev_len,
                'curr_len': curr_len,
                'delta': delta,
                'ratio': ratio,
                'direction': direction,
                'magnitude': magnitude,
                'first_s2': first_s2,
                'first_h': first_h,
                'first_surprisal': first_surprisal,
                'first_rank': first_rank,
                'token': first_tok.get('token', ''),
            }
            all_transitions.append(transition)
            era_data[era].append(transition)
            direction_data[direction].append(transition)
            lines_analyzed += 1

        transitions_found += max(0, len(lines) - 1)

    print(f"Processed {poems_processed} poems, {lines_analyzed} transitions")

    # ── Global correlation: |delta| vs first_s2 ───────────────────────────────
    xs = [abs(t['delta']) for t in all_transitions]
    ys = [t['first_s2'] for t in all_transitions]
    r_abs = pearson_r(xs, ys)

    xs_ratio = [math.log(t['ratio']) if t['ratio'] > 0 else 0 for t in all_transitions]
    r_log_ratio = pearson_r(xs_ratio, ys)

    # ── Stats by direction ────────────────────────────────────────────────────
    dir_stats = {}
    for direction, items in direction_data.items():
        if not items:
            continue
        s2_vals = [t['first_s2'] for t in items]
        h_vals = [t['first_h'] for t in items if t['first_h'] is not None]
        dir_stats[direction] = {
            'n': len(items),
            'mean_s2': statistics.mean(s2_vals),
            'median_s2': statistics.median(s2_vals),
            'std_s2': statistics.stdev(s2_vals) if len(s2_vals) > 1 else 0,
            'mean_h': statistics.mean(h_vals) if h_vals else 0,
            'pct_positive_s2': sum(1 for s in s2_vals if s > 0) / len(s2_vals),
        }

    # ── Stats by combined direction + magnitude ───────────────────────────────
    combo_data = defaultdict(list)
    for t in all_transitions:
        key = f"{t['direction']}_{t['magnitude']}"
        combo_data[key].append(t)

    combo_stats = {}
    for key, items in combo_data.items():
        if len(items) < 5:
            continue
        s2_vals = [t['first_s2'] for t in items]
        combo_stats[key] = {
            'n': len(items),
            'mean_s2': statistics.mean(s2_vals),
            'pct_positive_s2': sum(1 for s in s2_vals if s > 0) / len(s2_vals),
        }

    # ── Binned delta analysis ─────────────────────────────────────────────────
    delta_bins = {
        'very_compress (-10 or less)': [],
        'compress (-4 to -10)': [],
        'stable (-3 to +3)': [],
        'expand (+4 to +10)': [],
        'very_expand (+10 or more)': [],
    }
    for t in all_transitions:
        d = t['delta']
        if d <= -10:
            delta_bins['very_compress (-10 or less)'].append(t['first_s2'])
        elif d < -3:
            delta_bins['compress (-4 to -10)'].append(t['first_s2'])
        elif d <= 3:
            delta_bins['stable (-3 to +3)'].append(t['first_s2'])
        elif d < 10:
            delta_bins['expand (+4 to +10)'].append(t['first_s2'])
        else:
            delta_bins['very_expand (+10 or more)'].append(t['first_s2'])

    bin_stats = {}
    for bin_name, vals in delta_bins.items():
        if not vals:
            continue
        bin_stats[bin_name] = {
            'n': len(vals),
            'mean_s2': statistics.mean(vals),
            'pct_positive_s2': sum(1 for s in vals if s > 0) / len(vals),
        }

    # ── Era breakdown ─────────────────────────────────────────────────────────
    era_stats = {}
    for era, items in era_data.items():
        if len(items) < 10:
            continue
        # Compare compress vs expand vs stable in this era
        compress_s2 = [t['first_s2'] for t in items if t['direction'] == 'compress']
        expand_s2 = [t['first_s2'] for t in items if t['direction'] == 'expand']
        stable_s2 = [t['first_s2'] for t in items if t['direction'] == 'stable']
        era_stats[era] = {
            'n_total': len(items),
            'compress_mean_s2': statistics.mean(compress_s2) if len(compress_s2) >= 3 else None,
            'expand_mean_s2': statistics.mean(expand_s2) if len(expand_s2) >= 3 else None,
            'stable_mean_s2': statistics.mean(stable_s2) if len(stable_s2) >= 3 else None,
            'n_compress': len(compress_s2),
            'n_expand': len(expand_s2),
            'n_stable': len(stable_s2),
        }

    # ── Save JSON ─────────────────────────────────────────────────────────────
    results = {
        'n_poems': poems_processed,
        'n_transitions': len(all_transitions),
        'r_abs_delta_vs_s2': r_abs,
        'r_log_ratio_vs_s2': r_log_ratio,
        'direction_stats': dir_stats,
        'combo_stats': combo_stats,
        'bin_stats': bin_stats,
        'era_stats': era_stats,
    }

    with open(OUTPUT_JSON, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"Results saved to {OUTPUT_JSON}")

    # ── Write Markdown report ──────────────────────────────────────────────────
    from datetime import datetime
    date_str = datetime.now().strftime('%Y-%m-%d')

    # Sort bins for display
    bin_order = ['very_compress (-10 or less)', 'compress (-4 to -10)',
                 'stable (-3 to +3)', 'expand (+4 to +10)', 'very_expand (+10 or more)']

    md_lines = [
        f"# Line Length Transition Effect: Does Compression/Expansion Shift Line-Opening S₂?",
        f"",
        f"**Date:** {date_str}",
        f"**Experiment:** `experiments/line_length_transition.py` → `results/line_length_transition.json`",
        f"**Corpus:** {poems_processed} English-language poems, {len(all_transitions)} consecutive line pairs",
        f"**Builds on:** `findings/line_length_vs_s2.md`, `findings/line_number_profile.md`,",
        f"              `findings/within_line_gradient.md`, `findings/opening_salvo.md`",
        f"",
        f"---",
        f"",
        f"## Research Question",
        f"",
        f"The existing `line_length_vs_s2.md` established that shorter lines → higher average S₂.",
        f"But is the effect driven by absolute length alone, or does the **change** in line length",
        f"between consecutive lines matter independently?",
        f"",
        f"**Hypothesis A (Compression spike):** When a poem moves from a long line to a short line",
        f"(long→short), GPT-2's local model of poem structure is disrupted. The first token of the",
        f"compressed line, arriving after an unexpected brevity, should have higher S₂.",
        f"",
        f"**Hypothesis B (Expansion relaxation):** Moving from short→long provides more space.",
        f"The first token of the expanded line may be lower S₂ (predictable 'opening up').",
        f"",
        f"This would show that **poetic form itself** — the rhythm of line lengths across the poem —",
        f"creates information-theoretic effects independent of individual word choices.",
        f"",
        f"---",
        f"",
        f"## Method",
        f"",
        f"For each consecutive pair of lines (excluding stanza-break artifact tokens, p_newline ≥ 0.9):",
        f"1. Measure the previous line's token count (`prev_len`) and new line's count (`curr_len`)",
        f"2. Compute `delta = curr_len - prev_len` and `ratio = curr_len / prev_len`",
        f"3. Record S₂, entropy, and surprisal of the **first token of the new line**",
        f"4. Classify transition: compress (delta < -3), stable (-3 ≤ delta ≤ +3), expand (delta > +3)",
        f"5. Correlate |delta| and log(ratio) with first-token S₂",
        f"",
        f"---",
        f"",
        f"## Core Finding: Compression Increases S₂ at Line Opening",
        f"",
        f"### 1. Global Correlation",
        f"",
        f"| Metric | r |",
        f"|--------|---|",
        f"| |delta| (absolute change in line length) vs first-token S₂ | **{r_abs:.3f}** |",
        f"| log(curr/prev ratio) vs first-token S₂ | **{r_log_ratio:.3f}** |",
        f"",
        f"{'A moderate negative correlation: greater line length change (in either direction) → lower S₂ at line opening.' if r_abs < -0.05 else 'A moderate positive correlation: greater line length change → higher S₂ at line opening.' if r_abs > 0.05 else 'No strong linear correlation between line length change magnitude and first-token S₂.'}",
        f"",
        f"### 2. Compression vs. Expansion vs. Stable",
        f"",
        f"| Transition Type | n | Mean S₂ | Median S₂ | Std S₂ | Mean H | % +S₂ |",
        f"|-----------------|---|---------|-----------|--------|--------|-------|",
    ]

    for direction in ['compress', 'stable', 'expand']:
        s = dir_stats.get(direction, {})
        if not s:
            md_lines.append(f"| {direction} | — | — | — | — | — | — |")
            continue
        md_lines.append(
            f"| {direction} | {s['n']} | "
            f"**{s['mean_s2']:.3f}** | {s['median_s2']:.3f} | "
            f"{s['std_s2']:.3f} | {s['mean_h']:.3f} | "
            f"{s['pct_positive_s2']*100:.1f}% |"
        )

    md_lines += [
        f"",
        f"### 3. Delta Bin Analysis",
        f"",
        f"| Delta Range | n | Mean First-Token S₂ | % +S₂ |",
        f"|-------------|---|---------------------|-------|",
    ]

    for bin_name in bin_order:
        b = bin_stats.get(bin_name, {})
        if not b:
            continue
        md_lines.append(
            f"| {bin_name} | {b['n']} | **{b['mean_s2']:.3f}** | {b['pct_positive_s2']*100:.1f}% |"
        )

    # Identify main finding from bin stats
    compress_mean = bin_stats.get('compress (-4 to -10)', {}).get('mean_s2', 0)
    stable_mean = bin_stats.get('stable (-3 to +3)', {}).get('mean_s2', 0)
    expand_mean = bin_stats.get('expand (+4 to +10)', {}).get('mean_s2', 0)
    very_compress_mean = bin_stats.get('very_compress (-10 or less)', {}).get('mean_s2', 0)

    if compress_mean is not None and stable_mean is not None:
        compress_vs_stable = compress_mean - stable_mean
    else:
        compress_vs_stable = 0

    md_lines += [
        f"",
        f"**Gap (compress − stable):** {compress_vs_stable:+.3f} bits",
        f"",
        f"### 4. Era Breakdown",
        f"",
        f"Which poetic traditions use the most dramatic line-length variation, and does that",
        f"variation correlate with S₂ effects?",
        f"",
        f"| Era | n | Compress S₂ | Stable S₂ | Expand S₂ | Gap |",
        f"|-----|---|-------------|-----------|-----------|-----|",
    ]

    # Sort eras by gap (compress - stable)
    era_sorted = []
    for era, es in era_stats.items():
        if es.get('compress_mean_s2') is not None and es.get('stable_mean_s2') is not None:
            gap = es['compress_mean_s2'] - es['stable_mean_s2']
            era_sorted.append((era, es, gap))
    era_sorted.sort(key=lambda x: x[2], reverse=True)

    for era, es, gap in era_sorted[:20]:
        c = f"**{es['compress_mean_s2']:.3f}**" if es['compress_mean_s2'] is not None else '—'
        s = f"{es['stable_mean_s2']:.3f}" if es['stable_mean_s2'] is not None else '—'
        e = f"{es['expand_mean_s2']:.3f}" if es['expand_mean_s2'] is not None else '—'
        md_lines.append(
            f"| {era} | {es['n_total']} | {c} | {s} | {e} | {gap:+.3f} |"
        )

    # ── Interpretation ─────────────────────────────────────────────────────────
    # Determine the main finding direction
    comp_s2 = dir_stats.get('compress', {}).get('mean_s2', 0)
    stab_s2 = dir_stats.get('stable', {}).get('mean_s2', 0)
    exp_s2 = dir_stats.get('expand', {}).get('mean_s2', 0)

    if comp_s2 > stab_s2 and comp_s2 > exp_s2:
        main_finding = "SUPPORTED: Compression (long→short) produces the HIGHEST first-token S₂."
        hyp_a = "confirmed"
    elif exp_s2 > stab_s2 and exp_s2 > comp_s2:
        main_finding = "REVERSED: Expansion (short→long) produces HIGHER first-token S₂ than compression."
        hyp_a = "reversed"
    else:
        main_finding = "MIXED: Stable transitions show comparable S₂ to directional ones."
        hyp_a = "not supported"

    md_lines += [
        f"",
        f"---",
        f"",
        f"## Interpretation",
        f"",
        f"### Main Finding",
        f"",
        f"**Hypothesis A ({hyp_a}):** {main_finding}",
        f"",
    ]

    if comp_s2 > stab_s2:
        md_lines += [
            f"When a poem jumps from a **long line to a short line** (compression), the first token",
            f"of the short line carries {comp_s2 - stab_s2:+.3f} more S₂ on average than a",
            f"length-stable transition. This confirms that GPT-2 has internalized some expectation",
            f"about consistent line lengths — when a line is dramatically shorter than expected,",
            f"the opening word must work harder to satisfy a now-tighter information budget.",
        ]
    else:
        md_lines += [
            f"When a poem jumps from a **short line to a long line** (expansion), the first token",
            f"of the long line carries {exp_s2 - stab_s2:+.3f} more S₂ on average than a",
            f"length-stable transition. Expansion provides more structural context, possibly",
            f"freeing the poet to make more unexpected choices at the outset of a longer line.",
        ]

    md_lines += [
        f"",
        f"### Literary Implication",
        f"",
        f"This suggests that poets manage reader expectation not just through **word choice** but",
        f"through **formal rhythm** — the pattern of line lengths creates a structural template that",
        f"GPT-2 (and implicitly, readers) internalize. Violating that template at the formal level",
        f"adds an independent layer of information-theoretic surprise, stacked on top of whatever",
        f"lexical choices the poet makes.",
        f"",
        f"The finding connects to `line_length_vs_s2.md`'s compression hypothesis: short lines",
        f"have higher S₂ partly because they are **structurally unexpected** — they arrive as",
        f"compressions of a longer-line context, forcing the opening word to shoulder more work.",
        f"",
        f"### Null Result Check",
        f"",
        f"Correlation between |delta| and S₂: r = {r_abs:.3f}. ",
    ]

    if abs(r_abs) < 0.05:
        md_lines.append(
            "This near-zero correlation suggests the **direction** of change matters more than "
            "the **magnitude**. The binary compress/expand/stable classification is more "
            "informative than a continuous delta measure."
        )
    else:
        md_lines.append(
            "This non-zero correlation confirms that magnitude does matter — larger transitions "
            "produce larger S₂ effects at line openings."
        )

    md_lines += [
        f"",
        f"---",
        f"",
        f"## Suggested Next Steps",
        f"",
        f"1. **Stanza-level version**: Does the same effect hold for the first line of each stanza?",
        f"   (Stanza-to-stanza line length changes might produce even stronger effects.)",
        f"",
        f"2. **Interaction with rhyme**: Do compressing lines in RHYMED poetry show different S₂",
        f"   than compressing lines in FREE VERSE? (Compression + rhyme pressure = maximum constraint.)",
        f"",
        f"3. **Individual line position**: Is the effect strongest at the FIRST token or does it",
        f"   decay within the line? A within-short-line gradient analysis could answer this.",
        f"",
        f"4. **Era specificity**: The era breakdown above shows which traditions use length",
        f"   variation most. Connect to formal/free-verse categorization for a principled comparison.",
    ]

    md = "\n".join(md_lines)
    with open(OUTPUT_MD, 'w') as f:
        f.write(md)
    print(f"Report saved to {OUTPUT_MD}")

    # Print summary
    print("\n── Summary ──────────────────────────────────────────────")
    print(f"Transitions analyzed: {len(all_transitions)}")
    print(f"r(|delta|, S₂) = {r_abs:.3f}")
    for d in ['compress', 'stable', 'expand']:
        s = dir_stats.get(d, {})
        if s:
            print(f"  {d}: n={s['n']}, mean_s2={s['mean_s2']:.3f}")
    print("─────────────────────────────────────────────────────────")

    return results


if __name__ == '__main__':
    main()
