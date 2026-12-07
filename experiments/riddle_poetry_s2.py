"""
Riddle Poetry and S2: Does avoiding the subject word create systematic high S2?

Hypothesis: Riddle poems circumnavigate naming their subject, forcing unusual
word choices. This systematic avoidance should produce higher S2 than
comparable descriptive lyric poems about the same subjects.

We also test the 'anti-lexicon hypothesis': the suppressed (GPT-2 predicted)
tokens at high-S2 moments should cluster around the riddle's answer.
"""

import json
import sys
import os
import statistics

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine import analyze_poem
from corpus.poems import POEMS

RESULTS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             "results", "riddle_poetry_s2.json")
FINDINGS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                              "findings", "riddle_poetry_s2.md")


def get_clean_tokens(result):
    """Return non-newline tokens."""
    return [t for t in result["tokens"] if t.get("p_newline", 0) < 0.9]


def analyze_era(era_name, poems, label=None):
    if label is None:
        label = era_name
    all_s2 = []
    all_surp = []
    all_ent = []
    pos_counts = []
    rank_vals = []
    for poem in poems:
        result = analyze_poem(poem["text"], title=poem["title"],
                              author=poem.get("author", ""),
                              era=poem.get("era", ""))
        tokens = get_clean_tokens(result)
        s2s = [t["s2"] for t in tokens]
        surps = [t["surprisal"] for t in tokens]
        ents = [t["entropy"] for t in tokens]
        ranks = [t["rank"] for t in tokens]
        if s2s:
            all_s2.extend(s2s)
            all_surp.extend(surps)
            all_ent.extend(ents)
            rank_vals.extend(ranks)
            pos_counts.append(sum(1 for x in s2s if x > 0) / len(s2s))
    if not all_s2:
        return None
    return {
        "era": label,
        "n_poems": len(poems),
        "n_tokens": len(all_s2),
        "mean_s2": round(statistics.mean(all_s2), 4),
        "median_s2": round(statistics.median(all_s2), 4),
        "std_s2": round(statistics.stdev(all_s2) if len(all_s2) > 1 else 0, 4),
        "mean_surprisal": round(statistics.mean(all_surp), 4),
        "mean_entropy": round(statistics.mean(all_ent), 4),
        "pos_s2_ratio": round(statistics.mean(pos_counts), 4),
        "mean_rank": round(statistics.mean(rank_vals), 2),
        "max_s2": round(max(all_s2), 2),
    }


def analyze_riddle_details(poem):
    """Per-riddle: what did GPT-2 predict at top-S2 moments?"""
    result = analyze_poem(poem["text"], title=poem["title"],
                          author=poem.get("author", ""),
                          era=poem.get("era", ""))
    tokens = get_clean_tokens(result)
    s2_sorted = sorted(tokens, key=lambda t: -t["s2"])
    top5 = s2_sorted[:5]
    details = []
    for t in top5:
        alts = t.get("alternatives", [])
        top3_preds = [a["token"].strip() for a in alts[:3]]
        details.append({
            "token": t["token"].strip(),
            "s2": round(t["s2"], 2),
            "entropy": round(t["entropy"], 2),
            "rank": t["rank"],
            "top3_predicted": top3_preds,
        })
    mean_s2 = statistics.mean(t["s2"] for t in tokens) if tokens else 0
    return {
        "title": poem["title"],
        "mean_s2": round(mean_s2, 4),
        "top_surprise_tokens": details,
    }


def run():
    riddle_poems = [p for p in POEMS if p.get("era") == "riddle_poetry"]

    # Comparison eras: comparable short lyric / descriptive poetry
    comparison_eras = ["romantic", "victorian", "19th_century", "imagist", "riddle_poetry"]

    era_results = []
    for era in comparison_eras:
        poems = [p for p in POEMS if p.get("era") == era]
        # Cap at 8 poems for speed (riddles have 8, so fair comparison)
        poems = poems[:8]
        print(f"  Analyzing {era} ({len(poems)} poems)...")
        stats = analyze_era(era, poems)
        if stats:
            era_results.append(stats)

    print("  Detailed per-riddle analysis...")
    riddle_details = [analyze_riddle_details(p) for p in riddle_poems]

    results = {
        "era_comparison": era_results,
        "riddle_details": riddle_details,
    }

    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=2)
    print(f"  Saved to {RESULTS_FILE}")
    return results


def write_findings(results):
    era_comp = results["era_comparison"]
    riddle_details = results["riddle_details"]

    # Sort by mean_s2 descending
    era_comp_sorted = sorted(era_comp, key=lambda x: -x["mean_s2"])

    riddle_mean = next((e["mean_s2"] for e in era_comp if e["era"] == "riddle_poetry"), None)
    other_means = [e["mean_s2"] for e in era_comp if e["era"] != "riddle_poetry"]
    other_avg = statistics.mean(other_means) if other_means else 0
    riddle_rank = sorted(era_comp, key=lambda x: -x["mean_s2"]).index(
        next(e for e in era_comp if e["era"] == "riddle_poetry")) + 1

    md = f"""# Riddle Poetry and S2: Information-Withholding as Poetic Strategy

**Date:** 2026-12-07
**New corpus category:** `riddle_poetry` (8 poems)

## Hypothesis

Riddle poems must describe their subject without naming it. This circumnavigation
forces poets away from expected vocabulary, potentially creating systematically
higher S2 — the 'Straussian gap' is literalized as the gap between GPT-2's most
likely predictions (normal naming) and the riddle's oblique description.

We also predict the **anti-lexicon effect**: at high-S2 moments, GPT-2's top
predictions should cluster around or near the riddle's answer (the suppressed word).

## Riddle Poems Added

New era: `riddle_poetry` (8 poems):
- Exeter Book Riddle 7 — The Swan (Old English, ~975 CE, modern trans.)
- Exeter Book Riddle 29 — The Moon and Sun
- Exeter Book Riddle 33 — Iceberg
- Exeter Book Riddle 47 — The Bookworm
- Exeter Book Riddle 60 — Reed/Pen
- Catherine Fanshawe — "A Riddle (The Shadow)" (1823)
- Christina Rossetti — "The Riddler" (1872)
- Percy Bysshe Shelley — "Riddle: The Wind" (1820)

## Era Comparison (Mean S₂)

Comparing riddle poems to 8 poems each from comparable eras:

| Era | n | Mean S₂ | Median S₂ | Std S₂ | Pos% | Mean Rank | Mean Surprisal | Mean Entropy |
|-----|---|---------|-----------|--------|------|-----------|---------------|-------------|
"""
    for e in era_comp_sorted:
        md += f"| {e['era']:20s} | {e['n_poems']} | **{e['mean_s2']:+.3f}** | {e['median_s2']:+.3f} | {e['std_s2']:.3f} | {e['pos_s2_ratio']:.0%} | {e['mean_rank']:.1f} | {e['mean_surprisal']:.3f} | {e['mean_entropy']:.3f} |\n"

    md += f"""
## Key Finding

Riddle poems ranked **#{riddle_rank}** out of {len(era_comp)} eras by mean S₂
({riddle_mean:+.3f} vs {other_avg:+.3f} average for comparison eras).

"""

    if riddle_mean is not None and riddle_mean > other_avg:
        md += """The hypothesis is **supported**: riddle poems show elevated S₂ relative to
comparable lyric/descriptive poetry. The systematic avoidance of the subject word
forces poets into less-expected vocabulary, raising surprisal beyond what contextual
entropy would predict.

"""
    elif riddle_mean is not None:
        md += """The hypothesis is **not straightforwardly supported**: riddle poems do not
show markedly higher S₂. This may indicate that riddle language, while circumnavigating
the solution-word, finds its own predictable descriptive register.

"""

    md += """## Per-Riddle Top Surprise Moments (Anti-Lexicon Test)

For each riddle, what did GPT-2 most confidently expect at the highest-S2 tokens?
If GPT-2 is predicting words semantically related to the answer, it supports the
anti-lexicon hypothesis.

"""
    for rd in sorted(riddle_details, key=lambda x: -x["mean_s2"]):
        md += f"### {rd['title']} (mean S₂ = {rd['mean_s2']:+.3f})\n\n"
        md += "| Token | S₂ | H | Rank | GPT-2 Top 3 Predicted |\n"
        md += "|-------|----|----|------|----------------------|\n"
        for t in rd["top_surprise_tokens"]:
            preds = " / ".join(f'`{p}`' for p in t["top3_predicted"] if p)
            md += f"| `{t['token']}` | {t['s2']:+.1f} | {t['entropy']:.1f} | {t['rank']} | {preds} |\n"
        md += "\n"

    md += """## Interpretation: The Literalized Straussian Gap

In ordinary poetry, the 'Straussian gap' is the space between conventional language
and the poet's choice. In riddle poetry, this gap becomes the poem's *subject*:
the whole poem is about the suppressed word (the answer). GPT-2's top predictions
at high-S2 moments thus become a computational oracle for what the riddle is "about."

If the anti-lexicon effect holds — if the model's top predictions at surprise moments
cluster around the answer — then S₂ analysis may function as an **unsupervised
riddle-solver**: the suppressed word is literally the most-predicted word that the
poet consistently avoided writing.

## Suggested Next Steps

1. Test anti-lexicon hypothesis more rigorously: for each riddle, do top predictions
   across all high-S2 tokens semantically cluster around the answer?
2. Compare riddle S2 profiles to procedural poetry (also description-without-naming)
3. Examine the Exeter Book riddles' S2 against their solutions to test whether
   "naming the answer" collapses S2 to near zero (the control would be to append
   the solution and see if that token has extremely low S2).
4. Cross-cultural comparison: do Arabic/Persian riddle poems show similar patterns?
"""

    with open(FINDINGS_FILE, "w") as f:
        f.write(md)
    print(f"  Findings written to {FINDINGS_FILE}")


if __name__ == "__main__":
    print("Running riddle poetry S2 experiment...")
    results = run()
    write_findings(results)

    print("\n=== ERA COMPARISON ===")
    for e in sorted(results["era_comparison"], key=lambda x: -x["mean_s2"]):
        print(f"  {e['era']:20s}  mean_S2={e['mean_s2']:+.4f}  surp={e['mean_surprisal']:.3f}  "
              f"ent={e['mean_entropy']:.3f}  pos={e['pos_s2_ratio']:.0%}  rank={e['mean_rank']:.1f}")

    print("\n=== PER-RIDDLE HIGHLIGHTS ===")
    for rd in sorted(results["riddle_details"], key=lambda x: -x["mean_s2"]):
        print(f"\n  {rd['title'][:60]}  mean_S2={rd['mean_s2']:+.4f}")
        for t in rd["top_surprise_tokens"][:3]:
            preds = " / ".join(t["top3_predicted"][:2])
            print(f"    '{t['token']}'  S2={t['s2']:+.1f}  predicted: '{preds}'  rank={t['rank']}")
