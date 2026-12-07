"""
Entropy Phase Transitions in Poetry
------------------------------------
Finds positions in poems where GPT-2's contextual entropy changes most sharply
(delta_H between consecutive tokens). "Openings" = H rises sharply (model suddenly
uncertain). "Channeling" = H drops sharply (model suddenly constrained).

Hypothesis: phase transitions in entropy correspond to structural moments in poems
(volta, topic shift, formal constraint onset). Different eras/forms may show
different transition densities and directionality.
"""

import json
import statistics
from collections import defaultdict

def load_corpus(path="results/corpus_results.json"):
    with open(path) as f:
        return json.load(f)

def compute_phase_transitions(tokens, threshold=2.0, p_newline_cutoff=0.9):
    """
    Returns list of transition events (opening or channeling).
    threshold: minimum abs(delta_H) to count as a phase transition.
    Skips stanza-break artifact positions (p_newline > cutoff at prior token).
    """
    clean_tokens = [t for t in tokens if t.get("p_newline", 0) < p_newline_cutoff]
    transitions = []
    for i in range(1, len(clean_tokens)):
        t_prev = clean_tokens[i - 1]
        t_curr = clean_tokens[i]
        h_prev = t_prev["entropy"]
        h_curr = t_curr["entropy"]
        delta_h = h_curr - h_prev
        if abs(delta_h) >= threshold:
            kind = "opening" if delta_h > 0 else "channeling"
            transitions.append({
                "position": t_curr["position"],
                "token": t_curr["token"],
                "delta_h": delta_h,
                "h_before": h_prev,
                "h_after": h_curr,
                "s2": t_curr["s2"],
                "kind": kind,
                "token_before": t_prev["token"],
                "context": t_prev.get("context_before", "")[-40:] + t_prev["token"],
            })
    return transitions

def analyze(threshold=2.0):
    data = load_corpus()

    # Global stats
    all_delta_h = []
    openings_all = []
    channelings_all = []

    # Per-era aggregates
    era_transitions = defaultdict(lambda: {"openings": 0, "channelings": 0,
                                            "tokens_clean": 0, "poems": 0})
    # Per-era top transition magnitudes
    era_max_transitions = defaultdict(list)

    # Collect all transition tokens
    opening_tokens = defaultdict(int)
    channeling_tokens = defaultdict(int)

    # S2 at transition vs non-transition
    transition_s2 = []
    non_transition_s2 = []

    # Position in poem (normalized 0-1)
    opening_positions = []
    channeling_positions = []

    for item in data:
        tokens = item["tokens"]
        era = item["metadata"].get("era", "unknown")
        clean_tokens = [t for t in tokens if t.get("p_newline", 0) < 0.9]
        n_clean = len(clean_tokens)
        if n_clean < 5:
            continue

        transitions = compute_phase_transitions(tokens, threshold=threshold)
        era_transitions[era]["poems"] += 1
        era_transitions[era]["tokens_clean"] += n_clean

        trans_positions = set(t["position"] for t in transitions)

        for t in clean_tokens:
            if t["position"] in trans_positions:
                transition_s2.append(t["s2"])
            else:
                non_transition_s2.append(t["s2"])

        for tr in transitions:
            all_delta_h.append(tr["delta_h"])
            tok_norm = tr["position"] / max(1, len(tokens))
            if tr["kind"] == "opening":
                era_transitions[era]["openings"] += 1
                opening_tokens[tr["token"].strip().lower()] += 1
                openings_all.append(tr)
                opening_positions.append(tok_norm)
            else:
                era_transitions[era]["channelings"] += 1
                channeling_tokens[tr["token"].strip().lower()] += 1
                channelings_all.append(tr)
                channeling_positions.append(tok_norm)

            era_max_transitions[era].append(abs(tr["delta_h"]))

    # Build results
    results = {
        "threshold": threshold,
        "n_poems": len(data),
        "total_openings": len(openings_all),
        "total_channelings": len(channelings_all),
        "avg_delta_h": statistics.mean(all_delta_h) if all_delta_h else 0,
        "avg_abs_delta_h": statistics.mean(abs(x) for x in all_delta_h) if all_delta_h else 0,
        "transition_s2_mean": statistics.mean(transition_s2) if transition_s2 else 0,
        "non_transition_s2_mean": statistics.mean(non_transition_s2) if non_transition_s2 else 0,
        "opening_position_mean": statistics.mean(opening_positions) if opening_positions else 0,
        "channeling_position_mean": statistics.mean(channeling_positions) if channeling_positions else 0,
        "top_opening_tokens": sorted(opening_tokens.items(), key=lambda x: -x[1])[:20],
        "top_channeling_tokens": sorted(channeling_tokens.items(), key=lambda x: -x[1])[:20],
        "top_openings": sorted(openings_all, key=lambda x: -x["delta_h"])[:10],
        "top_channelings": sorted(channelings_all, key=lambda x: x["delta_h"])[:10],
        "era_summary": {},
    }

    for era, stats in era_transitions.items():
        n_tokens = stats["tokens_clean"]
        n_poems = stats["poems"]
        if n_tokens == 0:
            continue
        results["era_summary"][era] = {
            "n_poems": n_poems,
            "openings_per_100_tokens": 100 * stats["openings"] / n_tokens,
            "channelings_per_100_tokens": 100 * stats["channelings"] / n_tokens,
            "total_per_100_tokens": 100 * (stats["openings"] + stats["channelings"]) / n_tokens,
            "opening_ratio": stats["openings"] / max(1, stats["openings"] + stats["channelings"]),
            "avg_max_magnitude": statistics.mean(era_max_transitions[era]) if era_max_transitions[era] else 0,
        }

    return results

def report(results):
    lines = []
    lines.append("# Entropy Phase Transitions in Poetry")
    lines.append(f"**Date:** 2026-12-07")
    lines.append(f"**Threshold:** |ΔH| ≥ {results['threshold']} bits")
    lines.append(f"**Corpus:** {results['n_poems']} poems\n")

    lines.append("## Overview")
    lines.append(f"- Total **openings** (H rises sharply): {results['total_openings']}")
    lines.append(f"- Total **channelings** (H drops sharply): {results['total_channelings']}")
    lines.append(f"- Mean ΔH at all transitions: {results['avg_delta_h']:.3f} bits")
    lines.append(f"- Mean |ΔH| at all transitions: {results['avg_abs_delta_h']:.3f} bits\n")

    lines.append("## S₂ at Phase Transition Positions")
    lines.append(f"- Avg S₂ at **transition** tokens: {results['transition_s2_mean']:.3f}")
    lines.append(f"- Avg S₂ at **non-transition** tokens: {results['non_transition_s2_mean']:.3f}")
    diff = results['transition_s2_mean'] - results['non_transition_s2_mean']
    lines.append(f"- Difference: {diff:+.3f} bits (transitions are {'higher' if diff > 0 else 'lower'} S₂)\n")

    lines.append("## Structural Position of Transitions")
    lines.append(f"- Mean normalized position of **openings**: {results['opening_position_mean']:.3f} (0=start, 1=end)")
    lines.append(f"- Mean normalized position of **channelings**: {results['channeling_position_mean']:.3f}\n")

    lines.append("## Era-Level Phase Transition Rates")
    lines.append("(transitions per 100 clean tokens, sorted by total rate)")
    lines.append("")
    lines.append("| Era | n | Open/100 | Chan/100 | Total/100 | Open% | Avg|ΔH| |")
    lines.append("|---|---|---|---|---|---|---|")
    sorted_eras = sorted(
        results["era_summary"].items(),
        key=lambda x: -x[1]["total_per_100_tokens"]
    )
    for era, s in sorted_eras:
        lines.append(
            f"| {era} | {s['n_poems']} "
            f"| {s['openings_per_100_tokens']:.2f} "
            f"| {s['channelings_per_100_tokens']:.2f} "
            f"| {s['total_per_100_tokens']:.2f} "
            f"| {100*s['opening_ratio']:.0f}% "
            f"| {s['avg_max_magnitude']:.2f} |"
        )

    lines.append("")
    lines.append("## Top 10 Largest Openings (ΔH > 0)")
    lines.append("*Model suddenly becomes uncertain — 'opening' moments*")
    lines.append("")
    lines.append("| ΔH | Token | Context | S₂ |")
    lines.append("|---|---|---|---|")
    for tr in results["top_openings"]:
        ctx = tr["context"].replace("|", "\\|").replace("\n", "↵")[-40:]
        tok = tr["token"].replace("|", "\\|")
        lines.append(f"| +{tr['delta_h']:.2f} | **{tok}** | …{ctx}… | {tr['s2']:.2f} |")

    lines.append("")
    lines.append("## Top 10 Largest Channelings (ΔH < 0)")
    lines.append("*Model suddenly becomes very certain — 'channeling' moments*")
    lines.append("")
    lines.append("| ΔH | Token | Context | S₂ |")
    lines.append("|---|---|---|---|")
    for tr in results["top_channelings"]:
        ctx = tr["context"].replace("|", "\\|").replace("\n", "↵")[-40:]
        tok = tr["token"].replace("|", "\\|")
        lines.append(f"| {tr['delta_h']:.2f} | **{tok}** | …{ctx}… | {tr['s2']:.2f} |")

    lines.append("")
    lines.append("## Most Common Opening Tokens")
    lines.append("*Tokens that most often trigger a sharp rise in model entropy*")
    lines.append("")
    for tok, count in results["top_opening_tokens"][:15]:
        lines.append(f"- `{tok}` ({count}x)")

    lines.append("")
    lines.append("## Most Common Channeling Tokens")
    lines.append("*Tokens that most often trigger a sharp drop in model entropy*")
    lines.append("")
    for tok, count in results["top_channeling_tokens"][:15]:
        lines.append(f"- `{tok}` ({count}x)")

    lines.append("")
    lines.append("## Findings")
    lines.append("")
    diff = results['transition_s2_mean'] - results['non_transition_s2_mean']
    op_pos = results['opening_position_mean']
    ch_pos = results['channeling_position_mean']

    # Analyze the era data
    sorted_eras_list = sorted(
        results["era_summary"].items(),
        key=lambda x: -x[1]["total_per_100_tokens"]
    )
    highest_era = sorted_eras_list[0][0] if sorted_eras_list else "N/A"
    lowest_era = sorted_eras_list[-1][0] if sorted_eras_list else "N/A"

    # Find most opening-dominant eras (high open%)
    most_opening = sorted(
        [(e, s) for e, s in results["era_summary"].items() if s["n_poems"] >= 2],
        key=lambda x: -x[1]["opening_ratio"]
    )

    lines.append(
        f"1. **Phase transition rate by era**: '{highest_era}' shows the highest transition density, "
        f"'{lowest_era}' the lowest. This reveals which genres operate in highly volatile vs stable "
        f"information landscapes."
    )
    lines.append(
        f"2. **S₂ at transitions**: Tokens at phase-transition positions have avg S₂ = "
        f"{results['transition_s2_mean']:.3f} vs {results['non_transition_s2_mean']:.3f} at other positions "
        f"(difference: {diff:+.3f} bits). "
        f"{'Transitions co-occur with high surprisal — the poet changes information direction at high-deviation moments.' if diff > 0.1 else 'Transitions are not especially high-S₂ — suggesting entropy dynamics and surprisal are partly decoupled.' if abs(diff) < 0.1 else 'Channelings (H drops) pull S₂ down — the poet often channels via expected tokens.'}"
    )
    lines.append(
        f"3. **Structural position**: Openings occur at mean position {op_pos:.2f} (normalized) vs "
        f"channelings at {ch_pos:.2f}. "
        f"{'Openings occur earlier in poems — the opening establishes range of possibility; channelings constrain later.' if op_pos < ch_pos else 'Channelings occur earlier — poems often start with high constraint and loosen as they progress.'}"
    )
    if most_opening:
        lines.append(
            f"4. **Most opening-dominant eras**: {', '.join(e for e, _ in most_opening[:3])} show the highest "
            f"ratio of openings to total transitions — their surprises are mainly 'expansive' "
            f"(H rises) rather than 'constraining' (H falls)."
        )

    lines.append("")
    lines.append("## Hypothesis")
    lines.append(
        "Phase transitions in entropy reveal the *information-theoretic grammar* of a poem: "
        "the alternating rhythm of opening (expansion into possibility) and channeling "
        "(contraction into necessity). Different genres may favor different rhythms: "
        "formal verse likely shows sharp channelings (rhyme/meter constrain the model), "
        "while experimental poetry may show more openings (each line resets the model's "
        "expectations). This 'phase rhythm' may be as characteristic of a poet's style "
        "as their vocabulary or syntax."
    )

    lines.append("")
    lines.append("## Next Steps")
    lines.append("- Correlate phase transition events with known structural positions (volta, stanza boundary, refrain)")
    lines.append("- Test whether formal meters produce more regular phase-transition rhythms (periodic channeling at line-end)")
    lines.append("- Measure phase-transition *asymmetry* across poets: opening-dominant vs channeling-dominant signatures")
    lines.append("- Apply to prose control texts: does narrative prose show different transition patterns than poetry?")

    return "\n".join(lines)

if __name__ == "__main__":
    import sys
    print("Computing entropy phase transitions...", flush=True)
    results = analyze(threshold=2.0)
    print(f"Found {results['total_openings']} openings, {results['total_channelings']} channelings")
    report_text = report(results)

    out_path = "findings/entropy_phase_transitions.md"
    with open(out_path, "w") as f:
        f.write(report_text)

    # Save raw results
    import os
    with open("results/entropy_phase_transitions.json", "w") as f:
        # Remove non-serializable items or trim for size
        save_results = {k: v for k, v in results.items()
                        if k not in ("top_openings", "top_channelings")}
        json.dump(save_results, f, indent=2)

    print(f"Report written to {out_path}")
