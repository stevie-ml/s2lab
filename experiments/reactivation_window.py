"""
The Reactivation Window: When and How Dead-Zone Clichés Achieve High-S₂

Builds on:
  findings/cliche_reactivation.md  (15.3% of cliché words reach S₂ > 2.0)
  findings/entropy_surprisal_arc_decomposition.md  (surprisal-led front-loading)

Research questions:
  1. At what normalized position in a poem is reactivation most likely?
  2. Does the preceding entropy environment predict reactivation?
  3. Do reactivated clichés require a "entropy lull" vs an "entropy spike"?
  4. How does the pre-cliché S₂ context differ between reactivated and dead uses?
"""

import json
from collections import defaultdict
import statistics

RESULTS_PATH = "results/corpus_results.json"
OUTPUT_PATH  = "results/reactivation_window.json"

# Same list as cliche_reactivation.py
CLICHE_WORDS = {
    "world", "soul", "door", "hands", "word", "thing", "hair",
    "way", "heart", "eyes", "love", "light", "dark", "night",
    "life", "death", "time", "sky", "earth", "sea", "wind",
    "fire", "water", "stone", "hand", "face", "voice", "mind",
    "dream", "blood", "silence", "shadow", "sun", "moon",
}

REACTIVATION_THRESHOLD = 2.0
DEAD_THRESHOLD = 0.0        # confirmed "dead" use — truly below expected


def normalise(tok):
    return tok.strip().lower().lstrip("Ġ").lstrip(" ").lstrip("Ċ")


def clean_tokens(tokens):
    """Return tokens with stanza-break artifacts removed (but keep index mapping)."""
    return [(i, t) for i, t in enumerate(tokens) if t.get("p_newline", 0) < 0.9]


def bucket(pos_norm, n=10):
    """Return decile (0-9) of normalized poem position."""
    b = int(pos_norm * n)
    return min(b, n - 1)


def main():
    data = json.load(open(RESULTS_PATH))

    # Accumulators by group: reactivated, dead, medium
    groups = {
        "reactivated": [],   # S₂ > 2.0
        "dead":        [],   # S₂ < 0.0
        "medium":      [],   # 0.0 ≤ S₂ ≤ 2.0
    }

    # Position decile distributions
    pos_decile_counts   = {"reactivated": defaultdict(int), "dead": defaultdict(int)}
    pos_decile_reac_rate = {}   # fraction reactivated at each decile

    word_reac_by_pos   = defaultdict(lambda: {"reac": 0, "total": 0})
    era_reac_by_pos    = defaultdict(lambda: {"reac": 0, "total": 0})

    for poem in data:
        meta   = poem["metadata"]
        if meta.get("language", "en") not in ("en", "english"):
            continue

        era     = meta.get("era", "unknown")
        tokens  = poem.get("tokens", [])
        clean   = clean_tokens(tokens)
        n_clean = len(clean)
        if n_clean < 20:
            continue

        # Build a quick lookup: clean_index → original_index position info
        clean_s2 = [t["s2"] for _, t in clean]
        clean_ent = [t["entropy"] for _, t in clean]

        for ci, (orig_i, tok_data) in enumerate(clean):
            norm = normalise(tok_data["token"])
            if norm not in CLICHE_WORDS:
                continue

            s2  = tok_data["s2"]
            ent = tok_data["entropy"]
            pos_norm = ci / n_clean          # 0=start, 1=end

            # Preceding clean-token windows (up to 5 tokens back in clean stream)
            pre_s2  = clean_s2[max(0, ci - 5) : ci]
            pre_ent = clean_ent[max(0, ci - 5) : ci]

            avg_pre_s2  = statistics.mean(pre_s2)  if pre_s2  else 0.0
            avg_pre_ent = statistics.mean(pre_ent) if pre_ent else 7.0
            # Trend: is entropy rising or falling into this token?
            if len(pre_ent) >= 2:
                ent_trend = pre_ent[-1] - pre_ent[0]   # + = rising (less confident)
            else:
                ent_trend = 0.0

            record = {
                "word":         norm,
                "era":          era,
                "s2":           s2,
                "entropy":      ent,
                "pos_norm":     pos_norm,
                "pos_decile":   bucket(pos_norm),
                "avg_pre_s2":   avg_pre_s2,
                "avg_pre_ent":  avg_pre_ent,
                "ent_trend":    ent_trend,
                "rank":         tok_data.get("rank", 9999),
            }

            if s2 > REACTIVATION_THRESHOLD:
                groups["reactivated"].append(record)
                pos_decile_counts["reactivated"][bucket(pos_norm)] += 1
            elif s2 < DEAD_THRESHOLD:
                groups["dead"].append(record)
                pos_decile_counts["dead"][bucket(pos_norm)] += 1
            else:
                groups["medium"].append(record)

            # Track per-word and per-era positional reactivation
            is_reac = 1 if s2 > REACTIVATION_THRESHOLD else 0
            word_reac_by_pos[norm]["reac"]  += is_reac
            word_reac_by_pos[norm]["total"] += 1
            era_reac_by_pos[era]["reac"]    += is_reac
            era_reac_by_pos[era]["total"]   += 1

    # --- Summary stats by group ---
    def summary(records):
        if not records:
            return {}
        return {
            "n":                 len(records),
            "mean_pos_norm":     statistics.mean(r["pos_norm"]  for r in records),
            "mean_avg_pre_s2":   statistics.mean(r["avg_pre_s2"]  for r in records),
            "mean_avg_pre_ent":  statistics.mean(r["avg_pre_ent"] for r in records),
            "mean_ent_trend":    statistics.mean(r["ent_trend"]  for r in records),
            "mean_own_entropy":  statistics.mean(r["entropy"]    for r in records),
        }

    group_summaries = {k: summary(v) for k, v in groups.items()}

    # --- Position decile reactivation rate ---
    all_decile_counts = defaultdict(int)
    for group, counts in pos_decile_counts.items():
        for d, n in counts.items():
            all_decile_counts[d] += n
    for d in range(10):
        reac_n = pos_decile_counts["reactivated"].get(d, 0)
        dead_n = pos_decile_counts["dead"].get(d, 0)
        total_n = all_decile_counts[d]
        pos_decile_reac_rate[d] = {
            "reactivated": reac_n,
            "dead": dead_n,
            "total": total_n,
            "reac_rate": reac_n / total_n if total_n else 0,
        }

    # --- Per-word breakdown ---
    word_breakdown = {}
    for w, s in word_reac_by_pos.items():
        t = s["total"]
        r = s["reac"]
        if t >= 5:
            word_breakdown[w] = {
                "total": t,
                "reactivated": r,
                "reac_rate": r / t,
            }
    word_breakdown = dict(sorted(word_breakdown.items(),
                                  key=lambda x: x[1]["reac_rate"], reverse=True))

    # --- Entropy-condition breakdown ---
    # Classify each reactivated token by pre-ent and ent_trend
    def classify_entropy_condition(r):
        pre = r["avg_pre_ent"]
        trend = r["ent_trend"]
        if pre < 5.5:
            if trend < -0.3:
                return "LOW_DROPPING"   # model becoming MORE confident — classic trap
            elif trend > 0.3:
                return "LOW_RISING"     # model relaxing but still focused
            else:
                return "LOW_STABLE"
        elif pre < 7.0:
            if trend < -0.3:
                return "MED_DROPPING"
            elif trend > 0.3:
                return "MED_RISING"
            else:
                return "MED_STABLE"
        else:
            return "HIGH_ENTROPY"       # model was uncertain already (pseudo-surprise)

    entropy_condition_counts = defaultdict(int)
    for r in groups["reactivated"]:
        entropy_condition_counts[classify_entropy_condition(r)] += 1

    # Dead zone same breakdown
    dead_entropy_condition = defaultdict(int)
    for r in groups["dead"]:
        dead_entropy_condition[classify_entropy_condition(r)] += 1

    # --- Top 20 reactivated examples ---
    top_examples = sorted(groups["reactivated"], key=lambda r: r["s2"], reverse=True)[:20]

    output = {
        "group_summaries":          group_summaries,
        "pos_decile_reac_rate":     pos_decile_reac_rate,
        "word_breakdown":           word_breakdown,
        "entropy_conditions_reactivated": dict(entropy_condition_counts),
        "entropy_conditions_dead":        dict(dead_entropy_condition),
        "top_reactivated_examples": top_examples,
        "era_reac_rates": {
            era: {
                "reac_rate": s["reac"] / s["total"] if s["total"] else 0,
                "reac": s["reac"],
                "total": s["total"],
            }
            for era, s in sorted(era_reac_by_pos.items(),
                                  key=lambda x: x[1]["reac"] / max(x[1]["total"], 1),
                                  reverse=True)
            if s["total"] >= 5
        },
    }

    with open(OUTPUT_PATH, "w") as f:
        json.dump(output, f, indent=2)
    print(f"Saved → {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
