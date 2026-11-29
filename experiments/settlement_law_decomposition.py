"""
Settlement Law Decomposition: What Drives S2 to Fall in the Second Half of Poems?

Builds on findings/mode_trajectory_within_poem.md and findings/counter_trend_escalation.md,
both of which established the "universal settlement law": in 63-73% of poems, entropy and
S2 fall from first to second half.

Three competing hypotheses:
  A) LEXICAL DEPLETION: Poems introduce surprising vocabulary in the first half; the
     second half re-uses those words, which the model has now "seen" (via context) and
     can predict. Settlement = running out of new words.

  B) POETIC CONVENTION: Even NEW words in the second half have lower S2. Poets
     deliberately choose more conventional language as they close — the settlement is
     a rhetorical strategy, not statistical exhaustion.

  C) SYNTACTIC SHIFT: The second half has more function words / closing syntactic
     structures (prepositions, conjunctions, particles) that are inherently low-S2.

Test: for each poem, track "first appearance" vs "repeat appearance" tokens separately
across the two halves. If lexical depletion drives settlement, first-appearance tokens
in the second half should have SIMILAR S2 to first-appearance tokens in the first half
(only repeats drive the drop). If poetic convention drives it, even first-appearance
tokens in the second half should have lower S2.
"""

import json
import statistics
from pathlib import Path
from collections import defaultdict

results_path = Path("results/corpus_results.json")
with open(results_path) as f:
    corpus = json.load(f)

NEWLINE_THRESHOLD = 0.9
MIN_TOKENS = 40

def get_clean_tokens(tokens):
    return [t for t in tokens
            if t.get("p_newline", 0) < NEWLINE_THRESHOLD
            and t.get("token", "") not in ["<|endoftext|>"]]


# ---- Per-poem analysis ----

# For each poem: track s2 by (half, occurrence_type)
# occurrence_type: "new" = first time this token string appears in poem
#                  "repeat" = already seen in this poem

poem_stats = []

for item in corpus:
    meta = item.get("metadata", {})
    if meta.get("era") == "control":
        continue

    clean = get_clean_tokens(item.get("tokens", []))
    if len(clean) < MIN_TOKENS:
        continue

    n = len(clean)
    mid = n // 2

    seen_tokens = set()

    # Buckets: (half, occurrence_type) -> list of s2 values
    buckets = {
        ("first", "new"): [],
        ("first", "repeat"): [],
        ("second", "new"): [],
        ("second", "repeat"): [],
    }

    for i, tok in enumerate(clean):
        half = "first" if i < mid else "second"
        token_str = tok.get("token", "").strip().lower()
        occ = "repeat" if token_str in seen_tokens else "new"
        seen_tokens.add(token_str)
        s2 = tok.get("s2")
        if s2 is not None:
            buckets[(half, occ)].append(s2)

    # Require at least 5 tokens in each category to include poem
    if any(len(v) < 5 for v in buckets.values()):
        continue

    # Compute means
    means = {k: statistics.mean(v) for k, v in buckets.items()}

    # Fraction of new tokens in each half
    first_total = len(buckets[("first", "new")]) + len(buckets[("first", "repeat")])
    second_total = len(buckets[("second", "new")]) + len(buckets[("second", "repeat")])
    first_new_frac = len(buckets[("first", "new")]) / first_total if first_total > 0 else 0
    second_new_frac = len(buckets[("second", "new")]) / second_total if second_total > 0 else 0

    # Overall first-half vs second-half S2
    first_all = buckets[("first", "new")] + buckets[("first", "repeat")]
    second_all = buckets[("second", "new")] + buckets[("second", "repeat")]
    first_mean = statistics.mean(first_all)
    second_mean = statistics.mean(second_all)

    poem_stats.append({
        "title": meta.get("title", "?"),
        "author": meta.get("author", "?"),
        "era": meta.get("era", "?"),
        "n_tokens": n,
        "first_new_frac": first_new_frac,
        "second_new_frac": second_new_frac,
        "new_depletion": first_new_frac - second_new_frac,  # positive = fewer new words in 2nd half
        # S2 by bucket
        "s2_first_new": means[("first", "new")],
        "s2_first_repeat": means[("first", "repeat")],
        "s2_second_new": means[("second", "new")],
        "s2_second_repeat": means[("second", "repeat")],
        # Overall
        "s2_first": first_mean,
        "s2_second": second_mean,
        "s2_drift": second_mean - first_mean,  # negative = settlement
        # Settlement attribution
        # How much does the new-word S2 drop explain the total drop?
        "new_word_drift": means[("second", "new")] - means[("first", "new")],
        "repeat_word_drift": means[("second", "repeat")] - means[("first", "repeat")],
    })

print(f"Poems analyzed: {len(poem_stats)}")

# ---- Aggregate analysis ----

# 1. The settlement law: how many poems show negative s2_drift?
settling_poems = [p for p in poem_stats if p["s2_drift"] < 0]
escalating_poems = [p for p in poem_stats if p["s2_drift"] > 0]
print(f"\nSettling poems (S2 falls): {len(settling_poems)} / {len(poem_stats)} = {len(settling_poems)/len(poem_stats)*100:.1f}%")
print(f"Escalating poems (S2 rises): {len(escalating_poems)} / {len(poem_stats)} = {len(escalating_poems)/len(poem_stats)*100:.1f}%")

# 2. OVERALL means: first vs second half for new vs repeat tokens
print("\n--- Mean S2 by half and occurrence type (all poems) ---")
for key in [("first", "new"), ("first", "repeat"), ("second", "new"), ("second", "repeat")]:
    vals = [p[f"s2_{key[0]}_{key[1]}"] for p in poem_stats]
    print(f"  {key[0]:6s} half, {key[1]:6s} tokens: mean S2 = {statistics.mean(vals):+.3f} (n={len(vals)})")

print(f"\n  First half overall:  {statistics.mean(p['s2_first'] for p in poem_stats):+.3f}")
print(f"  Second half overall: {statistics.mean(p['s2_second'] for p in poem_stats):+.3f}")
print(f"  Overall S2 drift:    {statistics.mean(p['s2_drift'] for p in poem_stats):+.3f}")

# 3. Key test: do new words in the second half have lower S2 than new words in the first half?
new_word_drifts = [p["new_word_drift"] for p in poem_stats]
repeat_word_drifts = [p["repeat_word_drift"] for p in poem_stats]
print(f"\n--- Settlement Decomposition (is it lexical depletion or poetic convention?) ---")
print(f"  New-word S2 drift (2nd - 1st half): {statistics.mean(new_word_drifts):+.3f}")
print(f"  Repeat-word S2 drift:               {statistics.mean(repeat_word_drifts):+.3f}")

new_convention_evidence = sum(1 for d in new_word_drifts if d < 0)
print(f"\n  Poems where EVEN NEW WORDS have lower S2 in 2nd half: {new_convention_evidence}/{len(poem_stats)} = {new_convention_evidence/len(poem_stats)*100:.1f}%")
print(f"  (this is evidence for POETIC CONVENTION, not just lexical depletion)")

# 4. Lexical depletion rate: how much do new words deplete across halves?
depletion_vals = [p["new_depletion"] for p in poem_stats]
print(f"\n--- Lexical Depletion ---")
print(f"  Mean fraction of new tokens in first half:  {statistics.mean(p['first_new_frac'] for p in poem_stats):.3f}")
print(f"  Mean fraction of new tokens in second half: {statistics.mean(p['second_new_frac'] for p in poem_stats):.3f}")
print(f"  Mean depletion (1st - 2nd new_frac):        {statistics.mean(depletion_vals):+.3f}")

# 5. Are the TWO effects correlated? (larger depletion = larger S2 drop?)
# Simple correlation between new_depletion and s2_drift
n = len(poem_stats)
dep = [p["new_depletion"] for p in poem_stats]
drift = [p["s2_drift"] for p in poem_stats]
dep_mean = statistics.mean(dep)
drift_mean = statistics.mean(drift)
cov = sum((d - dep_mean) * (s - drift_mean) for d, s in zip(dep, drift)) / n
dep_std = statistics.stdev(dep)
drift_std = statistics.stdev(drift)
corr = cov / (dep_std * drift_std) if dep_std > 0 and drift_std > 0 else 0
print(f"\n  Correlation (lexical depletion vs S2 drift): r = {corr:.3f}")
print(f"  {'Strong correlation' if abs(corr) > 0.4 else 'Weak correlation'}: lexical depletion {'does' if corr < -0.3 else 'does not'} predict settlement well")

# 6. Era breakdown: which eras show the strongest settlement EVEN among new words?
era_stats = defaultdict(list)
for p in poem_stats:
    era_stats[p["era"]].append(p)

print(f"\n--- Era Breakdown: New-word S2 drift (evidence for POETIC CONVENTION) ---")
era_rows = []
for era, poems in era_stats.items():
    if len(poems) < 3:
        continue
    new_drifts = [p["new_word_drift"] for p in poems]
    overall_drifts = [p["s2_drift"] for p in poems]
    era_rows.append({
        "era": era,
        "n": len(poems),
        "new_word_drift": statistics.mean(new_drifts),
        "overall_drift": statistics.mean(overall_drifts),
        "pct_convention": sum(1 for d in new_drifts if d < 0) / len(new_drifts) * 100,
    })

era_rows.sort(key=lambda x: x["new_word_drift"])

print(f"\n{'Era':<22} {'n':>4} {'New-word drift':>14} {'Overall drift':>14} {'Convention%':>12}")
print("-" * 70)
for row in era_rows:
    print(f"{row['era']:<22} {row['n']:>4} {row['new_word_drift']:>14.3f} {row['overall_drift']:>14.3f} {row['pct_convention']:>12.1f}%")

# 7. Top 10 poems with STRONGEST convention effect (new words settle hardest)
print(f"\n--- Top 10 poems: strongest convention evidence (new word drift most negative) ---")
sorted_convention = sorted(poem_stats, key=lambda p: p["new_word_drift"])[:10]
for p in sorted_convention:
    print(f"  [{p['era']}] {p['author']}: {p['title'][:50]}")
    print(f"    New-word drift: {p['new_word_drift']:+.3f}, Repeat-word drift: {p['repeat_word_drift']:+.3f}")

# 8. Top 10 poems with WEAKEST convention effect (new words RISE in second half)
print(f"\n--- Top 10 poems: weakest convention / escalating new words ---")
sorted_anti = sorted(poem_stats, key=lambda p: p["new_word_drift"], reverse=True)[:10]
for p in sorted_anti:
    print(f"  [{p['era']}] {p['author']}: {p['title'][:50]}")
    print(f"    New-word drift: {p['new_word_drift']:+.3f}, Repeat-word drift: {p['repeat_word_drift']:+.3f}")

# Save results
output = {
    "summary": {
        "n_poems": len(poem_stats),
        "settlement_pct": len(settling_poems) / len(poem_stats) * 100,
        "escalation_pct": len(escalating_poems) / len(poem_stats) * 100,
        "mean_s2_first_new": statistics.mean(p["s2_first_new"] for p in poem_stats),
        "mean_s2_first_repeat": statistics.mean(p["s2_first_repeat"] for p in poem_stats),
        "mean_s2_second_new": statistics.mean(p["s2_second_new"] for p in poem_stats),
        "mean_s2_second_repeat": statistics.mean(p["s2_second_repeat"] for p in poem_stats),
        "mean_new_word_drift": statistics.mean(new_word_drifts),
        "mean_repeat_word_drift": statistics.mean(repeat_word_drifts),
        "pct_convention_poems": new_convention_evidence / len(poem_stats) * 100,
        "depletion_correlation": corr,
        "mean_first_new_frac": statistics.mean(p["first_new_frac"] for p in poem_stats),
        "mean_second_new_frac": statistics.mean(p["second_new_frac"] for p in poem_stats),
    },
    "poems": poem_stats,
    "era_breakdown": era_rows,
}

out_path = Path("results/settlement_law_decomposition.json")
with open(out_path, "w") as f:
    json.dump(output, f, indent=2)

print(f"\nResults saved to {out_path}")
