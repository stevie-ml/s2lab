"""
Sacred Vocabulary Context-Dependence Experiment
================================================
Research question: Do "sacred" tokens have systematically different S2 values
when they appear in religious/biblical poetry vs. secular poetry?

Hypothesis: Sacred vocabulary (god, soul, divine, thy, etc.) has LOWER S2
in biblical/religious contexts (where it's formulaic and expected) and HIGHER S2
in secular poetry (where it creates marked contrast or irony).

This tests whether a word's information-theoretic signature depends on
the TRADITION it inhabits, not just its lexical content.
"""

import json
import sys
from collections import defaultdict
import statistics

sys.path.insert(0, '/home/user/s2lab')

SACRED_TOKENS = {
    # Divine names
    "god", "God", "lord", "Lord", "divine", "deity", "holy", "sacred",
    # Soul/spirit
    "soul", "spirit", "spirits", "souls",
    # Archaic address (KJV register)
    "thy", "thee", "thou", "thine", "hath", "doth", "hast",
    # Religious states
    "blessed", "eternal", "eternal", "salvation", "redemption", "grace",
    "glory", "mercy", "prayer", "pray", "heaven", "heavenly",
    # Love in mystical sense
    "beloved", "beloved",
    # Other mystical terms
    "transcend", "infinite", "void", "mystery", "mystical",
}

# Strip leading space (GPT-2 tokenizer adds spaces)
SACRED_VARIANTS = set()
for tok in SACRED_TOKENS:
    SACRED_VARIANTS.add(tok)
    SACRED_VARIANTS.add(" " + tok)
    SACRED_VARIANTS.add(tok.capitalize())
    SACRED_VARIANTS.add(" " + tok.capitalize())

# Era groupings
ERA_GROUPS = {
    "biblical": ["biblical"],
    "mystical": ["mystical"],
    "pre_modern_religious": ["metaphysical", "early_modern"],  # Donne, Herbert, etc.
    "romantic_secular": ["romantic"],
    "victorian_secular": ["victorian"],
    "modernist_secular": ["modernist", "imagist", "objectivist"],
    "contemporary_secular": ["contemporary", "confessional", "new_york_school"],
    "control": ["control"],
}


def classify_era(era):
    for group, eras in ERA_GROUPS.items():
        if era in eras:
            return group
    return "other"


def run():
    with open("results/corpus_results.json") as f:
        data = json.load(f)

    # Collect sacred token occurrences by era group
    occurrences = defaultdict(list)   # group -> list of (token_text, s2, entropy, surprisal, poem_title, era)
    era_poem_counts = defaultdict(int)
    era_total_tokens = defaultdict(int)

    for poem in data:
        meta = poem["metadata"]
        era = meta.get("era", "")
        group = classify_era(era)
        era_poem_counts[group] += 1

        for tok in poem.get("tokens", []):
            token_text = tok["token"]
            era_total_tokens[group] += 1

            # Skip newlines (artifact)
            if token_text.strip() == "":
                continue
            if tok.get("p_newline", 0) > 0.9:
                continue

            # Check if this is a sacred token
            normalized = token_text.strip()
            if normalized in SACRED_TOKENS or normalized.lower() in SACRED_TOKENS:
                occurrences[group].append({
                    "token": token_text.strip(),
                    "s2": tok["s2"],
                    "entropy": tok["entropy"],
                    "surprisal": tok["surprisal"],
                    "rank": tok["rank"],
                    "title": meta["title"],
                    "author": meta["author"],
                    "era": era,
                    "alternatives_top": tok["alternatives"][0]["token"] if tok.get("alternatives") else "",
                })

    print("=== Sacred Vocabulary Context-Dependence ===\n")
    print(f"Sacred token set size: {len(SACRED_TOKENS)}\n")

    # Summary table
    print("| Era Group | Poems | Sacred Tokens | Avg S2 | Median S2 | Avg Entropy | Avg Rank |")
    print("|---|---|---|---|---|---|---|")

    group_data = {}
    for group in ["biblical", "mystical", "pre_modern_religious", "romantic_secular",
                  "victorian_secular", "modernist_secular", "contemporary_secular", "control"]:
        occ = occurrences.get(group, [])
        n_poems = era_poem_counts.get(group, 0)
        if not occ:
            print(f"| {group} | {n_poems} | 0 | — | — | — | — |")
            continue

        s2_vals = [o["s2"] for o in occ]
        entropy_vals = [o["entropy"] for o in occ]
        rank_vals = [o["rank"] for o in occ]

        avg_s2 = statistics.mean(s2_vals)
        med_s2 = statistics.median(s2_vals)
        avg_ent = statistics.mean(entropy_vals)
        avg_rank = statistics.mean(rank_vals)

        group_data[group] = {
            "n": len(occ),
            "avg_s2": avg_s2,
            "med_s2": med_s2,
            "avg_ent": avg_ent,
            "avg_rank": avg_rank,
            "occurrences": occ,
        }
        print(f"| {group} | {n_poems} | {len(occ)} | {avg_s2:.3f} | {med_s2:.3f} | {avg_ent:.3f} | {avg_rank:.1f} |")

    print()

    # Per-token analysis: which sacred tokens appear in both biblical and secular?
    print("\n## Per-token breakdown: biblical vs. modernist_secular\n")
    biblical_by_tok = defaultdict(list)
    modern_by_tok = defaultdict(list)

    for o in occurrences.get("biblical", []):
        biblical_by_tok[o["token"].lower()].append(o["s2"])
    for o in occurrences.get("modernist_secular", []):
        modern_by_tok[o["token"].lower()].append(o["s2"])

    shared_tokens = set(biblical_by_tok.keys()) & set(modern_by_tok.keys())
    print(f"Tokens appearing in BOTH biblical and modernist_secular: {sorted(shared_tokens)}\n")
    print("| Token | Biblical N | Biblical AvgS2 | Modern N | Modern AvgS2 | Δ (Modern-Biblical) |")
    print("|---|---|---|---|---|---|")

    deltas = []
    for tok in sorted(shared_tokens):
        b_vals = biblical_by_tok[tok]
        m_vals = modern_by_tok[tok]
        b_avg = statistics.mean(b_vals)
        m_avg = statistics.mean(m_vals)
        delta = m_avg - b_avg
        deltas.append((tok, len(b_vals), b_avg, len(m_vals), m_avg, delta))

    for tok, bn, ba, mn, ma, delta in sorted(deltas, key=lambda x: -abs(x[5])):
        direction = "↑" if delta > 0 else "↓"
        print(f"| {tok} | {bn} | {ba:.2f} | {mn} | {ma:.2f} | {direction}{abs(delta):.2f} |")

    # Top examples: highest S2 for sacred tokens in secular contexts
    print("\n## Most surprising sacred token uses (secular context, high S2)\n")
    secular_occ = []
    for group in ["romantic_secular", "modernist_secular", "contemporary_secular"]:
        secular_occ.extend(occurrences.get(group, []))
    secular_occ_sorted = sorted(secular_occ, key=lambda x: -x["s2"])[:15]
    print("| Token | S2 | Era | Poem | Top Alternative |")
    print("|---|---|---|---|---|")
    for o in secular_occ_sorted:
        print(f"| {o['token']} | {o['s2']:.2f} | {o['era']} | {o['title'][:40]} | {o['alternatives_top']} |")

    print("\n## Most conformist sacred token uses (biblical context, low S2)\n")
    biblical_occ = sorted(occurrences.get("biblical", []), key=lambda x: x["s2"])[:15]
    print("| Token | S2 | Era | Poem | Top Alternative |")
    print("|---|---|---|---|---|")
    for o in biblical_occ:
        print(f"| {o['token']} | {o['s2']:.2f} | {o['era']} | {o['title'][:40]} | {o['alternatives_top']} |")

    # Entropy comparison: when these sacred tokens appear, is the model more/less uncertain?
    print("\n## Entropy at sacred token positions by group\n")
    print("High entropy = model was uncertain BEFORE seeing the token")
    print("Low entropy = model was confident, so the token was especially unexpected if high-S2\n")
    print("| Group | Avg Entropy | Frac High-Entropy (>5 bits) | Avg S2 |")
    print("|---|---|---|---|")
    for group in ["biblical", "pre_modern_religious", "romantic_secular", "modernist_secular", "contemporary_secular"]:
        occ = occurrences.get(group, [])
        if not occ:
            continue
        ents = [o["entropy"] for o in occ]
        s2s = [o["s2"] for o in occ]
        high_e = sum(1 for e in ents if e > 5) / len(ents)
        print(f"| {group} | {statistics.mean(ents):.2f} | {high_e:.1%} | {statistics.mean(s2s):.2f} |")

    # Save results
    output = {
        "group_summary": {
            g: {k: v for k, v in gd.items() if k != "occurrences"}
            for g, gd in group_data.items()
        },
        "per_token_deltas": [
            {"token": tok, "biblical_n": bn, "biblical_avg_s2": ba,
             "modern_n": mn, "modern_avg_s2": ma, "delta": delta}
            for tok, bn, ba, mn, ma, delta in deltas
        ],
    }
    with open("results/sacred_vocabulary_context.json", "w") as f:
        json.dump(output, f, indent=2)
    print("\nResults saved to results/sacred_vocabulary_context.json")

    return output


if __name__ == "__main__":
    run()
