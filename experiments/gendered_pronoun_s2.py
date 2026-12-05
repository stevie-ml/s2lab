"""
Gendered Pronouns and S₂: Does GPT-2 Find 'She' More Surprising Than 'He'?

Research question: Within 3rd-person reference in poetry, do feminine pronouns
(she/her/hers), masculine pronouns (he/him/his), and gender-neutral pronouns
(they/them/their) differ systematically in S₂?

GPT-2 was trained on a corpus with historical gender bias (internet text, books).
We'd expect:
  - 'he' to be predicted more readily in agentive contexts (lower S₂)
  - 'she' to carry higher S₂ as a less-expected alternative
  - 'they' (singular) to be highest S₂ as a newer usage

We also examine:
  1. S₂ distribution for each pronoun type
  2. What GPT-2 predicted INSTEAD of the gendered pronoun (the 'unsaid')
  3. How this varies by literary era
  4. Local context: does the entity being described affect the gender surprise?
"""

import json
from collections import defaultdict
import statistics

RESULTS_PATH = "results/corpus_results.json"

# Canonical groupings (all lowercase, stripped of leading space for matching)
MASCULINE = {"he", "him", "his"}
FEMININE = {"she", "her", "hers"}
NEUTRAL_GENDERED = {"they", "them", "their", "theirs"}

ERA_ORDER = [
    "old_english", "early_modern", "17th_century", "18th_century",
    "romantic", "victorian", "19th_century", "modernist", "imagist",
    "harlem_renaissance", "mid_century", "confessional", "beat",
    "new_york_school", "contemporary", "language", "postcolonial",
]


def normalize_token(token: str) -> str:
    return token.strip().lower()


def classify_pronoun(token: str):
    t = normalize_token(token)
    if t in MASCULINE:
        return "masculine"
    if t in FEMININE:
        return "feminine"
    if t in NEUTRAL_GENDERED:
        return "neutral_plural_or_nonbinary"
    return None


def load_data(path):
    with open(path) as f:
        return json.load(f)


def extract_pronoun_tokens(poem_result):
    """Return list of dicts with pronoun token info."""
    meta = poem_result["metadata"]
    if meta.get("language", "en") != "en":
        return []
    if meta.get("era") == "control":
        return []

    hits = []
    for tok in poem_result.get("tokens", []):
        gender = classify_pronoun(tok["token"])
        if gender is None:
            continue
        # Exclude stanza-break artifact (p_newline >= 0.9)
        if tok.get("p_newline", 0) >= 0.9:
            continue
        # Build the top-3 alternatives the model predicted instead
        alts = [a["token"].strip().lower() for a in tok.get("alternatives", [])[:3]]
        hits.append({
            "token": normalize_token(tok["token"]),
            "gender": gender,
            "s2": tok["s2"],
            "surprisal": tok["surprisal"],
            "entropy": tok["entropy"],
            "rank": tok["rank"],
            "prob": tok["prob"],
            "context": tok.get("context_before", ""),
            "top3_alts": alts,
            "era": meta.get("era", "unknown"),
            "year": meta.get("year"),
            "author": meta.get("author", ""),
            "title": meta.get("title", ""),
        })
    return hits


def stats(values):
    if not values:
        return {"n": 0, "mean": None, "median": None, "std": None, "pos_pct": None}
    n = len(values)
    mean = sum(values) / n
    med = statistics.median(values)
    std = statistics.stdev(values) if n > 1 else 0.0
    pos_pct = 100.0 * sum(1 for v in values if v > 0) / n
    return {"n": n, "mean": round(mean, 3), "median": round(med, 3),
            "std": round(std, 3), "pos_pct": round(pos_pct, 1)}


def main():
    data = load_data(RESULTS_PATH)
    all_hits = []
    for poem in data:
        all_hits.extend(extract_pronoun_tokens(poem))

    # ── 1. Overall stats by gender group ───────────────────────────────────────
    by_gender = defaultdict(list)
    for h in all_hits:
        by_gender[h["gender"]].append(h["s2"])

    overall = {}
    for gender, vals in sorted(by_gender.items()):
        overall[gender] = stats(vals)

    # ── 2. Individual token breakdown ──────────────────────────────────────────
    by_token = defaultdict(list)
    for h in all_hits:
        by_token[h["token"]].append(h["s2"])

    token_stats = {}
    for tok, vals in sorted(by_token.items()):
        token_stats[tok] = stats(vals)

    # ── 3. What did GPT-2 predict instead? Top 10 alternatives for each gender ─
    alt_counts = defaultdict(lambda: defaultdict(int))
    for h in all_hits:
        for alt in h["top3_alts"]:
            alt_counts[h["gender"]][alt] += 1

    top_alts = {}
    for gender, counter in alt_counts.items():
        sorted_alts = sorted(counter.items(), key=lambda x: -x[1])[:10]
        top_alts[gender] = sorted_alts

    # ── 4. By era ──────────────────────────────────────────────────────────────
    era_gender = defaultdict(lambda: defaultdict(list))
    for h in all_hits:
        era_gender[h["era"]][h["gender"]].append(h["s2"])

    # Eras with enough data (>=5 tokens in any gender)
    era_summary = {}
    for era, genders in era_gender.items():
        total = sum(len(v) for v in genders.values())
        if total < 10:
            continue
        era_summary[era] = {g: stats(v) for g, v in genders.items()}

    # ── 5. High-S₂ 'she' moments: where was feminine presence most unexpected? ─
    she_hits = [h for h in all_hits if h["gender"] == "feminine"]
    top_she = sorted(she_hits, key=lambda h: h["s2"], reverse=True)[:10]

    he_hits = [h for h in all_hits if h["gender"] == "masculine"]
    top_he = sorted(he_hits, key=lambda h: h["s2"], reverse=True)[:10]

    # ── 6. Rank distribution: how often is the actual pronoun GPT-2's top pick? ─
    rank_dist = defaultdict(lambda: defaultdict(int))
    for h in all_hits:
        bucket = "rank_1" if h["rank"] == 1 else \
                 "rank_2_5" if h["rank"] <= 5 else \
                 "rank_6_20" if h["rank"] <= 20 else "rank_21+"
        rank_dist[h["gender"]][bucket] += 1

    # Save results
    output = {
        "overall_by_gender": overall,
        "by_token": token_stats,
        "top_predicted_instead": top_alts,
        "by_era": era_summary,
        "top_she_surprises": [
            {"title": h["title"], "author": h["author"], "era": h["era"],
             "token": h["token"], "s2": h["s2"], "context": h["context"],
             "top3_alts": h["top3_alts"]}
            for h in top_she
        ],
        "top_he_surprises": [
            {"title": h["title"], "author": h["author"], "era": h["era"],
             "token": h["token"], "s2": h["s2"], "context": h["context"],
             "top3_alts": h["top3_alts"]}
            for h in top_he
        ],
        "rank_distribution_by_gender": {g: dict(v) for g, v in rank_dist.items()},
    }

    out_path = "results/gendered_pronoun_s2.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)

    print(f"Results saved to {out_path}")
    return output


if __name__ == "__main__":
    main()
