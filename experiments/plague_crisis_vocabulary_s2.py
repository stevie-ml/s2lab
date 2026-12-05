"""
Crisis Vocabulary and S2: Does Context Make Death Predictable?

Hypothesis: "Crisis vocabulary" tokens (death, plague, sick, die, grave, corpse…)
have LOWER S2 in crisis-domain poems (they are contextually expected once the
semantic field is established) and HIGHER S2 in non-crisis poems (they arrive
unexpectedly in a poem about daffodils or love).

This tests the contextual prediction hypothesis: GPT-2's confidence about the next
token depends heavily on the established semantic field. In a plague poem, "die"
is not surprising. In a romantic lyric, it is a Straussian ambush.

Additionally: we analyze the new plague_poetry era's S2 profile and compare it
to structurally similar eras (elegy, metaphysical, mystical).
"""

import json
import re
from collections import defaultdict

with open("results/corpus_results.json") as f:
    corpus = json.load(f)

# ── Crisis vocabulary (death, plague, disease, mortality words) ───────────────
# Roots checked via startswith / exact match after lowercasing and stripping punctuation

CRISIS_ROOTS = {
    # Death words
    "death", "die", "died", "dies", "dying", "dead", "deadly",
    # Plague / disease
    "plague", "sick", "sickness", "disease", "fever", "pestilence",
    "infection", "infect", "contagion", "epidemic", "pox",
    # Corpse / burial
    "corpse", "grave", "tomb", "coffin", "burial", "bury", "buried",
    "shroud", "hearse", "funeral", "mortuary", "mortality",
    # Decay
    "decay", "rot", "perish", "worm", "worms",
    # Specific Nashe-era words
    "physic",
}

CRISIS_ERAS = {"plague_poetry", "elegy", "war_poetry", "mystical"}
NON_CRISIS_ERAS = {"romantic", "imagist", "new_york_school", "contemporary", "modernist"}

def clean(tok):
    return tok.lower().strip(" ,.!?;:\"'—-\n")

def is_crisis_word(token_str):
    t = clean(token_str)
    return t in CRISIS_ROOTS or any(t.startswith(r) for r in CRISIS_ROOTS if len(r) > 4)

def is_clean_token(tok_entry):
    return tok_entry.get("p_newline", 0) < 0.9

# ── Collect data ──────────────────────────────────────────────────────────────
crisis_in_crisis    = []  # crisis word tokens in crisis-era poems
crisis_in_noncris   = []  # crisis word tokens in non-crisis-era poems
baseline_crisis     = []  # all clean tokens in crisis-era poems (not crisis words)
baseline_noncris    = []  # all clean tokens in non-crisis-era poems (not crisis words)

crisis_word_examples = defaultdict(list)   # word → list of (era, s2)

for poem in corpus:
    era = poem.get("metadata", {}).get("era", "")
    for tok in poem["tokens"]:
        if not is_clean_token(tok):
            continue
        s2 = tok["s2"]
        is_cw = is_crisis_word(tok["token"])
        if era in CRISIS_ERAS:
            if is_cw:
                crisis_in_crisis.append(s2)
                crisis_word_examples[clean(tok["token"])].append((era, s2))
            else:
                baseline_crisis.append(s2)
        elif era in NON_CRISIS_ERAS:
            if is_cw:
                crisis_in_noncris.append(s2)
                crisis_word_examples[clean(tok["token"])].append((era, s2))
            else:
                baseline_noncris.append(s2)

# ── Plague-era poem-level stats ───────────────────────────────────────────────
plague_poems = [p for p in corpus if p.get("metadata", {}).get("era") == "plague_poetry"]
plague_stats = []
for poem in plague_poems:
    clean_toks = [t for t in poem["tokens"] if is_clean_token(t)]
    if not clean_toks:
        continue
    s2s = [t["s2"] for t in clean_toks]
    cw_s2s = [t["s2"] for t in clean_toks if is_crisis_word(t["token"])]
    plague_stats.append({
        "title": poem["metadata"]["title"],
        "author": poem["metadata"]["author"],
        "year": poem["metadata"]["year"],
        "n_clean": len(s2s),
        "avg_s2": sum(s2s) / len(s2s),
        "n_crisis_words": len(cw_s2s),
        "avg_crisis_s2": sum(cw_s2s) / len(cw_s2s) if cw_s2s else None,
    })

def mean(lst): return sum(lst) / len(lst) if lst else float("nan")
def pct_pos(lst): return 100 * sum(1 for x in lst if x > 0) / len(lst) if lst else 0.0

print("=" * 60)
print("CRISIS VOCABULARY & S2: DOES CONTEXT MAKE DEATH PREDICTABLE?")
print("=" * 60)
print()

print("── 1. PLAGUE-ERA POEM PROFILES ──────────────────────────────")
print(f"{'Title':<40} {'Author':<20} {'Year':>4}  {'Avg S2':>7}  {'Crisis words':>12}  {'Crisis S2':>9}")
print("-" * 100)
for p in sorted(plague_stats, key=lambda x: x["year"]):
    cw_s2 = f"{p['avg_crisis_s2']:.3f}" if p["avg_crisis_s2"] is not None else "  n/a"
    print(f"{p['title'][:39]:<40} {p['author'][:19]:<20} {p['year']:>4}  "
          f"{p['avg_s2']:>7.3f}  {p['n_crisis_words']:>12}  {cw_s2:>9}")
print()

print("── 2. CORE HYPOTHESIS: CRISIS WORDS IN CRISIS VS NON-CRISIS CONTEXTS ──")
print(f"  Crisis words in crisis-era poems:    n={len(crisis_in_crisis):4d}  mean S2 = {mean(crisis_in_crisis):+.3f}  pct+ = {pct_pos(crisis_in_crisis):.1f}%")
print(f"  Crisis words in NON-crisis poems:    n={len(crisis_in_noncris):4d}  mean S2 = {mean(crisis_in_noncris):+.3f}  pct+ = {pct_pos(crisis_in_noncris):.1f}%")
print(f"  Baseline (non-crisis words, crisis eras):  mean S2 = {mean(baseline_crisis):+.3f}")
print(f"  Baseline (non-crisis words, non-crisis):   mean S2 = {mean(baseline_noncris):+.3f}")
print()
if len(crisis_in_crisis) > 0 and len(crisis_in_noncris) > 0:
    delta = mean(crisis_in_noncris) - mean(crisis_in_crisis)
    print(f"  DELTA (non-crisis minus crisis contexts): {delta:+.3f} bits")
    if delta > 0:
        print("  CONFIRMED: crisis words are more surprising OUTSIDE crisis-era poems.")
    elif delta < -0.1:
        print("  REVERSED: crisis words are MORE surprising INSIDE crisis-era poems.")
    else:
        print("  NULL: no meaningful context-dependence detected.")
print()

print("── 3. CRISIS WORD BREAKDOWN ─────────────────────────────────")
print(f"{'Word':<15}  {'n_crisis_ctx':>12}  {'s2_crisis':>9}  {'n_other_ctx':>11}  {'s2_other':>8}  {'delta':>6}")
print("-" * 70)
word_stats = {}
for word, entries in sorted(crisis_word_examples.items()):
    in_cris  = [s2 for era, s2 in entries if era in CRISIS_ERAS]
    in_other = [s2 for era, s2 in entries if era not in CRISIS_ERAS]
    if len(in_cris) + len(in_other) < 2:
        continue
    word_stats[word] = {
        "n_cris": len(in_cris), "s2_cris": mean(in_cris),
        "n_other": len(in_other), "s2_other": mean(in_other),
    }

for w, s in sorted(word_stats.items(), key=lambda x: -(x[1]["n_cris"] + x[1]["n_other"])):
    if s["n_cris"] == 0:
        s2c = "  —"
    else:
        s2c = f"{s['s2_cris']:+.3f}"
    if s["n_other"] == 0:
        s2o = "  —"
    else:
        s2o = f"{s['s2_other']:+.3f}"
    if s["n_cris"] > 0 and s["n_other"] > 0:
        d = f"{s['s2_other'] - s['s2_cris']:+.3f}"
    else:
        d = "  —"
    print(f"  {w:<13}  {s['n_cris']:>12}  {s2c:>9}  {s['n_other']:>11}  {s2o:>8}  {d:>6}")
print()

print("── 4. ERA COMPARISON (plague_poetry vs kindred eras) ────────")
target_eras = ["plague_poetry", "elegy", "mystical", "metaphysical", "victorian", "romantic"]
for era_name in target_eras:
    era_poems = [p for p in corpus if p.get("metadata", {}).get("era") == era_name]
    all_s2 = [t["s2"] for p in era_poems for t in p["tokens"] if is_clean_token(t)]
    cw_s2  = [t["s2"] for p in era_poems for t in p["tokens"]
              if is_clean_token(t) and is_crisis_word(t["token"])]
    if not all_s2:
        continue
    print(f"  {era_name:<18}  n_poems={len(era_poems):3d}  avg_S2={mean(all_s2):+.3f}  "
          f"crisis_words={len(cw_s2):3d}  crisis_S2={mean(cw_s2):+.3f}" if cw_s2 else
          f"  {era_name:<18}  n_poems={len(era_poems):3d}  avg_S2={mean(all_s2):+.3f}  crisis_words=  0")
print()

print("── 5. TOP SURPRISE MOMENTS IN PLAGUE POEMS ─────────────────")
plague_tokens = [
    (t["s2"], t["token"], poem["metadata"]["title"], poem["metadata"]["author"])
    for poem in plague_poems
    for t in poem["tokens"]
    if is_clean_token(t) and t["s2"] > 2
]
plague_tokens.sort(reverse=True)
for s2, tok, title, author in plague_tokens[:15]:
    print(f"  S2={s2:+.2f}  {tok!r:<18}  {title[:35]:<35}  {author}")
print()

# Save JSON results
output = {
    "crisis_in_crisis_mean_s2": mean(crisis_in_crisis),
    "crisis_in_noncris_mean_s2": mean(crisis_in_noncris),
    "baseline_crisis_mean_s2": mean(baseline_crisis),
    "baseline_noncris_mean_s2": mean(baseline_noncris),
    "n_crisis_in_crisis": len(crisis_in_crisis),
    "n_crisis_in_noncris": len(crisis_in_noncris),
    "plague_poem_profiles": plague_stats,
    "word_stats": word_stats,
}
import json as json_out
with open("results/plague_crisis_vocabulary_s2.json", "w") as f:
    json_out.dump(output, f, indent=2)
print("Saved: results/plague_crisis_vocabulary_s2.json")
