"""
Confidence Ambush vs. Field Leap: Decomposing S2 by Entropy Context

S2 = surprisal - entropy

For any high-S2 token, there are two fundamentally different paths to get there:

  TYPE I — CONFIDENCE AMBUSH (CA):
    Entropy is LOW (GPT-2 was certain about what comes next).
    The poet escapes a near-certain prediction.
    surprisal ≈ S2 + entropy (surprisal only slightly > S2)
    Example: entropy=0.5, surprisal=10.5 → S2=10.0

  TYPE II — FIELD LEAP (FL):
    Entropy is HIGH (GPT-2 was already uncertain, spreading probability widely).
    The poet still manages to exceed even this broad uncertainty.
    surprisal >> S2 + entropy would not hold; instead surprisal is very large
    Example: entropy=7.0, surprisal=14.0 → S2=7.0

  TYPE III — MIXED STRIKE (MS):
    Moderate entropy. The standard "textbook" S2 event.

Questions:
  1. How common is each type, and does it vary by era?
  2. Do poets have characteristic preferences for one type?
  3. How does rank (position in GPT-2's distribution) differ by type?
  4. What is the semantic character of each type (content vs function word)?
  5. What does the alternative landscape look like for each type?
"""

import json
import statistics
from collections import defaultdict

CORPUS_FILE = "results/corpus_results.json"
OUTPUT_FILE = "results/confidence_ambush_vs_field_leap.json"
ARTIFACT_THRESHOLD = 0.90
S2_THRESHOLD = 3.0  # minimum S2 to be "high"

# Entropy thresholds for classification
CA_ENTROPY_MAX = 3.0   # Confidence Ambush: GPT-2 was quite certain
FL_ENTROPY_MIN = 6.0   # Field Leap: GPT-2 was quite uncertain
# MS: 3.0 <= entropy < 6.0

FUNCTION_WORDS = {
    "the","a","an","this","that","these","those","my","your","his","her","its","our",
    "their","all","both","each","every","few","many","much","some","any","no",
    "in","on","at","to","for","of","with","by","from","up","about","into","through",
    "and","but","or","nor","yet","so","although","because","since","while","if","when",
    "i","me","you","he","him","she","we","us","they","them","who","which","what",
    "is","are","was","were","be","been","have","has","had","do","does","did",
    "will","would","shall","should","may","might","must","can","could",
    "not","very","quite","just","even","only","still","never","ever","always",
    "here","there","now","then","more","most","less","least",
}


def classify_token_type(token_text):
    clean = token_text.strip().lower().lstrip("'\"").rstrip(".,!?;:'\"")
    if clean in FUNCTION_WORDS:
        return "function"
    if not clean.isalpha():
        return "punctuation_other"
    return "content"


def classify_s2_event(entropy):
    if entropy < CA_ENTROPY_MAX:
        return "CA"  # Confidence Ambush
    elif entropy >= FL_ENTROPY_MIN:
        return "FL"  # Field Leap
    else:
        return "MS"  # Mixed Strike


def alternative_diversity(alternatives):
    """Count how many distinct probability bands exist in top-10 alternatives."""
    if not alternatives:
        return 0.0
    probs = [a["prob"] for a in alternatives]
    if not probs:
        return 0.0
    max_p = probs[0]
    if max_p == 0:
        return 0.0
    # Concentration: ratio of top-1 probability to sum of top-10
    top1 = probs[0]
    total = sum(probs)
    return top1 / total if total > 0 else 0.0


def main():
    with open(CORPUS_FILE) as f:
        corpus = json.load(f)

    # Overall event counters
    type_stats = {t: {"count": 0, "s2_sum": 0.0, "surp_sum": 0.0, "ent_sum": 0.0,
                      "rank_sum": 0, "rank_count": 0, "content": 0, "function": 0,
                      "punct": 0, "concentration_sum": 0.0,
                      "examples": []} for t in ("CA", "MS", "FL")}

    era_type_counts = defaultdict(lambda: {"CA": 0, "MS": 0, "FL": 0, "total": 0})
    poet_type_counts = defaultdict(lambda: {"CA": 0, "MS": 0, "FL": 0, "total": 0, "poems": 0})

    # For entropy-surprisal scatter
    scatter_points = {"CA": [], "MS": [], "FL": []}

    # For poem-level analysis
    poem_level = []

    total_poems = 0
    skipped_poems = 0

    for poem in corpus:
        lang = poem["metadata"].get("language", "english")
        if lang not in ("english", "en"):
            skipped_poems += 1
            continue

        era = poem["metadata"].get("era", "unknown")
        author = poem["metadata"].get("author", "Unknown")
        title = poem["metadata"].get("title", "Untitled")
        total_poems += 1

        tokens = poem["tokens"]
        poem_ca = poem_ms = poem_fl = 0
        poem_positions = []  # (position, type, s2)

        for tok in tokens:
            if tok.get("p_newline", 0) >= ARTIFACT_THRESHOLD:
                continue
            s2 = tok["s2"]
            entropy = tok["entropy"]
            surprisal = tok["surprisal"]
            rank = tok.get("rank")
            token_text = tok["token"]
            pos = tok["position"]

            if s2 < S2_THRESHOLD:
                continue

            evt_type = classify_s2_event(entropy)
            tok_type = classify_token_type(token_text)
            alternatives = tok.get("alternatives", [])
            concentration = alternative_diversity(alternatives)

            # Accumulate
            ts = type_stats[evt_type]
            ts["count"] += 1
            ts["s2_sum"] += s2
            ts["surp_sum"] += surprisal
            ts["ent_sum"] += entropy
            ts["concentration_sum"] += concentration
            if rank is not None:
                ts["rank_sum"] += rank
                ts["rank_count"] += 1
            if tok_type == "content":
                ts["content"] += 1
            elif tok_type == "function":
                ts["function"] += 1
            else:
                ts["punct"] += 1

            if len(ts["examples"]) < 20:
                ts["examples"].append({
                    "poem": title,
                    "author": author,
                    "token": token_text,
                    "s2": round(s2, 2),
                    "surprisal": round(surprisal, 2),
                    "entropy": round(entropy, 2),
                    "rank": rank,
                    "top1_alt": alternatives[0]["token"] if alternatives else None,
                    "top1_prob": round(alternatives[0]["prob"], 4) if alternatives else None,
                })

            # Scatter
            scatter_points[evt_type].append({
                "entropy": round(entropy, 3),
                "surprisal": round(surprisal, 3),
                "s2": round(s2, 3),
                "rank": rank,
            })

            # Era / poet
            era_type_counts[era][evt_type] += 1
            era_type_counts[era]["total"] += 1
            poet_type_counts[author][evt_type] += 1
            poet_type_counts[author]["total"] += 1

            # Poem-level
            if evt_type == "CA":
                poem_ca += 1
            elif evt_type == "MS":
                poem_ms += 1
            else:
                poem_fl += 1

            poem_positions.append((pos, evt_type, s2))

        # Register poet poems count
        if poem_ca + poem_ms + poem_fl > 0:
            poet_type_counts[author]["poems"] += 1

        total_events = poem_ca + poem_ms + poem_fl
        if total_events > 0:
            poem_level.append({
                "title": title,
                "author": author,
                "era": era,
                "ca": poem_ca,
                "ms": poem_ms,
                "fl": poem_fl,
                "total_events": total_events,
                "ca_ratio": round(poem_ca / total_events, 3),
                "fl_ratio": round(poem_fl / total_events, 3),
            })

    # Compute averages per type
    type_summary = {}
    for t, ts in type_stats.items():
        n = ts["count"]
        if n == 0:
            type_summary[t] = {"count": 0}
            continue
        total_tok_types = ts["content"] + ts["function"] + ts["punct"]
        type_summary[t] = {
            "count": n,
            "avg_s2": round(ts["s2_sum"] / n, 3),
            "avg_surprisal": round(ts["surp_sum"] / n, 3),
            "avg_entropy": round(ts["ent_sum"] / n, 3),
            "avg_rank": round(ts["rank_sum"] / ts["rank_count"], 1) if ts["rank_count"] else None,
            "avg_top1_concentration": round(ts["concentration_sum"] / n, 3),
            "content_pct": round(ts["content"] / n * 100, 1) if n else 0,
            "function_pct": round(ts["function"] / n * 100, 1) if n else 0,
            "examples": ts["examples"][:10],
        }

    # Era breakdown: ratio of CA to FL
    era_breakdown = {}
    for era, counts in sorted(era_type_counts.items(), key=lambda x: -x[1]["total"]):
        total = counts["total"]
        if total < 10:
            continue
        era_breakdown[era] = {
            "total_events": total,
            "CA_pct": round(counts["CA"] / total * 100, 1),
            "MS_pct": round(counts["MS"] / total * 100, 1),
            "FL_pct": round(counts["FL"] / total * 100, 1),
            "CA_FL_ratio": round(counts["CA"] / max(counts["FL"], 1), 2),
        }

    # Poet breakdown: poets with ≥ 20 high-S2 events
    poet_breakdown = {}
    for poet, counts in sorted(poet_type_counts.items(), key=lambda x: -x[1]["total"]):
        total = counts["total"]
        if total < 20:
            continue
        poet_breakdown[poet] = {
            "total_events": total,
            "poems": counts["poems"],
            "CA_pct": round(counts["CA"] / total * 100, 1),
            "MS_pct": round(counts["MS"] / total * 100, 1),
            "FL_pct": round(counts["FL"] / total * 100, 1),
            "CA_FL_ratio": round(counts["CA"] / max(counts["FL"], 1), 2),
        }

    # Poems most dominated by each type
    poem_level_sorted_ca = sorted(poem_level, key=lambda x: -x["ca_ratio"])[:10]
    poem_level_sorted_fl = sorted(poem_level, key=lambda x: -x["fl_ratio"])[:10]

    # Scatter: take a sample for output (don't dump all points)
    scatter_sample = {}
    for t, pts in scatter_points.items():
        import random
        random.seed(42)
        sample = random.sample(pts, min(200, len(pts)))
        scatter_sample[t] = sample

    output = {
        "metadata": {
            "corpus_poems": total_poems,
            "skipped_non_english": skipped_poems,
            "s2_threshold": S2_THRESHOLD,
            "ca_entropy_max": CA_ENTROPY_MAX,
            "fl_entropy_min": FL_ENTROPY_MIN,
        },
        "type_summary": type_summary,
        "era_breakdown": era_breakdown,
        "poet_breakdown": poet_breakdown,
        "poems_most_ca": poem_level_sorted_ca,
        "poems_most_fl": poem_level_sorted_fl,
        "scatter_sample": scatter_sample,
    }

    with open(OUTPUT_FILE, "w") as f:
        json.dump(output, f, indent=2)

    # Print summary
    total_events = sum(ts["count"] for ts in type_stats.values())
    print(f"\n=== Confidence Ambush vs. Field Leap Analysis ===")
    print(f"Poems analyzed: {total_poems}")
    print(f"Total high-S2 events (S2 ≥ {S2_THRESHOLD}): {total_events}")
    print()
    for t, ts in type_stats.items():
        n = ts["count"]
        pct = n / total_events * 100 if total_events else 0
        print(f"  {t}: {n} events ({pct:.1f}%)")
        if n > 0:
            print(f"       avg S2={ts['s2_sum']/n:.2f}, avg entropy={ts['ent_sum']/n:.2f}, avg surp={ts['surp_sum']/n:.2f}")
            if ts["rank_count"]:
                print(f"       avg rank={ts['rank_sum']/ts['rank_count']:.1f}")
            print(f"       content={ts['content']/n*100:.0f}%, function={ts['function']/n*100:.0f}%")
        print()

    print(f"Results saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
