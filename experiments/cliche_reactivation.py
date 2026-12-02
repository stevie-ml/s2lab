"""
Cliché Reactivation: When Poets Rescue Dead-Zone Words

Builds on dead_zone_analysis.md which identified 'soul', 'world', 'door' etc.
as near-dead-zone tokens (almost always low/negative S₂).

This experiment finds all instances where a cliché word appears at HIGH S₂
(> 2.0 bits), examines the surrounding context and suppressed alternatives,
and characterizes the linguistic mechanisms of reactivation.
"""

import json
import re
from collections import defaultdict

RESULTS_PATH = "results/corpus_results.json"
OUTPUT_PATH = "results/cliche_reactivation.json"

# Near-dead-zone words from dead_zone_analysis.md (pos_ratio < 20%, avg_s2 < -1.5)
# Include space-prefixed (GPT-2 BPE) and bare forms
CLICHE_WORDS = {
    "world", "soul", "door", "hands", "word", "thing", "hair",
    "way", "heart", "eyes", "love", "light", "dark", "night",
    "life", "death", "time", "sky", "earth", "sea", "wind",
    "fire", "water", "stone", "hand", "face", "voice", "mind",
    "dream", "blood", "silence", "shadow", "sun", "moon",
}

REACTIVATION_THRESHOLD = 2.0   # S₂ must exceed this to count as reactivation


def normalise(tok):
    return tok.strip().lower().lstrip("Ġ").lstrip(" ").lstrip("Ċ")


def classify_mechanism(token_data, context, top_alt_tokens):
    """Rough taxonomy of what made the cliché surprising."""
    tok = token_data["token"].strip().lower()
    s2 = token_data["s2"]
    rank = token_data["rank"]
    p_newline = token_data.get("p_newline", 0)

    # Previous context hints
    ctx_lower = context.lower() if context else ""

    if p_newline > 0.7:
        return "LINE_OPENING_RESCUE"  # model expected newline/pause; poet placed cliché
    if rank > 1000:
        return "LEXICAL_ESCAPE"       # the word itself was deeply unexpected
    if rank > 100:
        return "MODERATE_ESCAPE"
    # If rank is low but S₂ is high, entropy must be very low → model was overconfident
    if token_data["entropy"] < 1.0:
        return "LOW_ENTROPY_TRAP"     # model was extremely confident in something else
    # If previous word is unusual / high-S₂
    return "CONTEXT_DISRUPTION"       # preceding context made this word unexpected


def main():
    data = json.load(open(RESULTS_PATH))

    reactivations = []        # individual high-S₂ cliché instances
    word_stats = defaultdict(lambda: {"total": 0, "reactivated": 0,
                                       "s2_values": [], "instances": []})
    poet_stats = defaultdict(lambda: {"reactivations": 0, "total_cliche": 0})
    era_stats = defaultdict(lambda: {"reactivations": 0, "total_cliche": 0})
    mechanism_counts = defaultdict(int)

    for poem in data:
        meta = poem["metadata"]
        # English only for clean comparison
        if meta.get("language", "en") not in ("en", "english"):
            continue

        author = meta.get("author", "Unknown")
        era = meta.get("era", "unknown")
        title = meta.get("title", "")
        tokens = poem.get("tokens", [])

        for i, tok_data in enumerate(tokens):
            raw = tok_data["token"]
            norm = normalise(raw)

            if norm not in CLICHE_WORDS:
                continue

            s2 = tok_data["s2"]
            p_newline = tok_data.get("p_newline", 0)

            # Stanza-break artifact filter
            if p_newline >= 0.9:
                continue

            word_stats[norm]["total"] += 1
            poet_stats[author]["total_cliche"] += 1
            era_stats[era]["total_cliche"] += 1

            if s2 > REACTIVATION_THRESHOLD:
                word_stats[norm]["reactivated"] += 1
                word_stats[norm]["s2_values"].append(s2)
                poet_stats[author]["reactivations"] += 1
                era_stats[era]["reactivations"] += 1

                # Context window (prev 5 tokens)
                prev_tokens = [tokens[j]["token"] for j in range(max(0, i-5), i)]
                next_tokens = [tokens[j]["token"] for j in range(i+1, min(len(tokens), i+4))]
                context_str = "".join(prev_tokens)
                top_alts = [a["token"] for a in tok_data.get("alternatives", [])[:3]]

                mechanism = classify_mechanism(tok_data, context_str, top_alts)
                mechanism_counts[mechanism] += 1

                record = {
                    "word": norm,
                    "token": raw,
                    "s2": round(s2, 3),
                    "surprisal": round(tok_data["surprisal"], 3),
                    "entropy": round(tok_data["entropy"], 3),
                    "rank": tok_data["rank"],
                    "p_newline": round(p_newline, 3),
                    "author": author,
                    "era": era,
                    "title": title,
                    "context_before": "".join(prev_tokens[-8:]),
                    "context_after": "".join(next_tokens[:6]),
                    "top_alternatives": top_alts,
                    "mechanism": mechanism,
                }
                reactivations.append(record)
                word_stats[norm]["instances"].append(record)

    # Compute reactivation rates
    word_summary = []
    for w, stats in word_stats.items():
        if stats["total"] >= 5:
            rate = stats["reactivated"] / stats["total"]
            avg_reactivated_s2 = (sum(stats["s2_values"]) / len(stats["s2_values"])
                                  if stats["s2_values"] else 0)
            word_summary.append({
                "word": w,
                "total": stats["total"],
                "reactivated": stats["reactivated"],
                "rate": round(rate, 4),
                "avg_reactivated_s2": round(avg_reactivated_s2, 3),
            })
    word_summary.sort(key=lambda x: x["rate"], reverse=True)

    # Poet league table (min 10 cliché tokens)
    poet_table = []
    for p, stats in poet_stats.items():
        if stats["total_cliche"] >= 10:
            rate = stats["reactivations"] / stats["total_cliche"]
            poet_table.append({
                "author": p,
                "total_cliche": stats["total_cliche"],
                "reactivations": stats["reactivations"],
                "rate": round(rate, 4),
            })
    poet_table.sort(key=lambda x: x["rate"], reverse=True)

    # Era table
    era_table = []
    for e, stats in era_stats.items():
        if stats["total_cliche"] >= 10:
            rate = stats["reactivations"] / stats["total_cliche"]
            era_table.append({
                "era": e,
                "total_cliche": stats["total_cliche"],
                "reactivations": stats["reactivations"],
                "rate": round(rate, 4),
            })
    era_table.sort(key=lambda x: x["rate"], reverse=True)

    # Top 20 most dramatic reactivations
    top_instances = sorted(reactivations, key=lambda x: x["s2"], reverse=True)[:20]

    output = {
        "total_cliche_tokens": sum(v["total"] for v in word_stats.values()),
        "total_reactivations": len(reactivations),
        "global_reactivation_rate": (round(len(reactivations) /
                                     max(1, sum(v["total"] for v in word_stats.values())), 4)),
        "word_summary": word_summary,
        "poet_table": poet_table[:20],
        "era_table": era_table,
        "mechanism_counts": dict(mechanism_counts),
        "top_instances": top_instances,
    }

    json.dump(output, open(OUTPUT_PATH, "w"), indent=2)
    print(f"Saved to {OUTPUT_PATH}")
    print(f"Total cliché tokens: {output['total_cliche_tokens']}")
    print(f"Reactivations: {output['total_reactivations']} "
          f"({output['global_reactivation_rate']*100:.1f}%)")
    print("\nTop reactivated words:")
    for row in word_summary[:10]:
        print(f"  {row['word']:12s}  rate={row['rate']*100:.1f}%  "
              f"n={row['total']:4d}  avg_S₂={row['avg_reactivated_s2']:.2f}")
    print("\nTop reactivating poets:")
    for row in poet_table[:10]:
        print(f"  {row['author'][:25]:25s}  rate={row['rate']*100:.1f}%  "
              f"n={row['total_cliche']:4d}")
    print("\nMechanisms:", dict(mechanism_counts))


if __name__ == "__main__":
    main()
