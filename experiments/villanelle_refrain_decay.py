"""
Villanelle Refrain Decay — Does S2 Decrease as Refrains Repeat?
=================================================================
A villanelle has two refrain lines (A1 and A2) that repeat across 5 tercets
and a final quatrain. This experiment asks:

  Does GPT-2's S2 (surprisal - entropy) DECREASE for the same line
  each time it recurs? If yes, the model builds within-poem structural
  expectation — it learns the refrain's pattern from prior context.

Hypothesis: S2 is highest at the FIRST occurrence of each refrain and
  decreases systematically across later occurrences, as:
    (a) Surprisal drops: the model starts to expect the exact words
    (b) Entropy also drops: the model grows more confident in general,
        but surprisal drops faster → net S2 decrease

We test on the 3 villanelles in the corpus. For each refrain:
  - Locate all token positions corresponding to each occurrence
  - Track avg S2, avg surprisal, and avg entropy per occurrence
  - Report the decay curve (occurrence 1→2→3→4→5)

Null result: S2 is flat across occurrences (no within-poem learning).
Positive result: S2 decreases — the poet's deviation from expectation
  'wears off' structurally, even as the semantic content stays fixed.
"""

import json
import re
import sys
from collections import defaultdict

sys.path.insert(0, '.')
from engine import analyze_poem as compute_s2


# ── The three villanelles in the corpus ───────────────────────────────────────

VILLANELLES = [
    {
        "title": "The House on the Hill",
        "author": "Edwin Arlington Robinson",
        "year": 1894,
        "era": "villanelle",
        "text": """They are all gone away,
The House is shut and still,
There is nothing more to say.

Through broken walls and gray
The winds blow bleak and shrill:
They are all gone away.

Nor is there one to-day
To speak them good or ill:
There is nothing more to say.

Why is it then we stray
Around the sunken sill?
They are all gone away,

And our poor fancy-play
For them is wasted skill:
There is nothing more to say.

There is ruin and decay
In the House on the Hill:
They are all gone away,
There is nothing more to say.""",
        # A1 = "They are all gone away," (line 1)
        # A2 = "There is nothing more to say." (line 3)
        "refrain_A1": "They are all gone away",
        "refrain_A2": "There is nothing more to say",
    },
    {
        "title": "Villanelle of the Poet's Road",
        "author": "Ernest Dowson",
        "year": 1896,
        "era": "villanelle",
        "text": """Wine and woman and song,
Three things garnish our way:
Yet is day over long.

Lest we do our youth wrong,
Gather them while we may:
Wine and woman and song.

Three things render us strong,
Vine leaves, kisses and bay;
Yet is day over long.

Unto us they belong,
Us the bitter and gay,
Wine and woman and song.

We, of the old and strong,
What is better to say?
Yet is day over long.

Wine and woman and song,
Three things garnish our way:
Yet is day over long.""",
        "refrain_A1": "Wine and woman and song",
        "refrain_A2": "Yet is day over long",
    },
    {
        "title": "Villanelle of the Unsaid",
        "author": "Synthetic (shadow-poem meta-poem)",
        "year": 2024,
        "era": "villanelle",
        "text": """The model wanted 'the', I wrote 'this moon'.
It wanted 'and', I gave it 'nevertheless'.
I write against the grain of late and soon.

The corpus of the unsaid is a boon:
each word I chose records what I suppress.
The model wanted 'the', I wrote 'this moon'.

Every poet keeps a second tune,
the ghost-text underneath, the palimpsest.
I write against the grain of late and soon.

What language wants is daylight, afternoon,
the expected word, the worn-out tenderness.
The model wanted 'the', I wrote 'this moon'.

The oracle of language speaks at noon:
the top prediction is the consciousness.
I write against the grain of late and soon.

This villanelle is my divergence rune:
each repetition measured, each excess.
The model wanted 'the', I wrote 'this moon'.
I write against the grain of late and soon.""",
        "refrain_A1": "The model wanted 'the', I wrote 'this moon'",
        "refrain_A2": "I write against the grain of late and soon",
    },
]


def find_refrain_occurrences(tokens, refrain_text):
    """
    Find all positions where a refrain phrase appears in the token stream.
    Uses a sliding-window approach: for each start position i, greedily
    accumulate non-empty word tokens until they spell out the refrain or overshoot.
    Returns list of occurrence dicts.
    """
    refrain_clean = re.sub(r"[',.\-?!:;]", "", refrain_text).strip().lower()
    refrain_words = refrain_clean.split()
    n = len(tokens)
    occurrences = []

    i = 0
    while i < n:
        word_tokens = []
        accumulated_words = []
        j = i
        matched = False

        while j < n:
            tok_text = re.sub(r"[',.\-?!:;]", "", tokens[j]["token"].strip()).lower()
            if tok_text:  # skip punctuation-only / whitespace-only tokens
                accumulated_words.append(tok_text)
                word_tokens.append(tokens[j])
                if accumulated_words == refrain_words:
                    matched = True
                    break
                if len(accumulated_words) > len(refrain_words):
                    break  # overshot, no match from this start
            j += 1

        if matched:
            s2_vals = [t["s2"] for t in word_tokens]
            surp_vals = [t["surprisal"] for t in word_tokens]
            ent_vals = [t["entropy"] for t in word_tokens]
            occurrences.append({
                "occurrence_num": len(occurrences) + 1,
                "start_position": tokens[i]["position"],
                "n_tokens": len(word_tokens),
                "avg_s2": sum(s2_vals) / len(s2_vals),
                "avg_surprisal": sum(surp_vals) / len(surp_vals),
                "avg_entropy": sum(ent_vals) / len(ent_vals),
                "token_texts": [t["token"] for t in word_tokens],
                "s2_per_token": s2_vals,
            })
            i = j + 1  # advance past the matched refrain
        else:
            i += 1

    return occurrences


def analyze_villanelle(poem_dict):
    print(f"\n{'='*60}")
    print(f"Analyzing: {poem_dict['title']} ({poem_dict['year']})")
    print(f"Author: {poem_dict['author']}")

    result = compute_s2(
        poem_dict["text"],
        title=poem_dict["title"],
        author=poem_dict["author"],
        year=poem_dict["year"],
        era=poem_dict["era"],
    )

    tokens = result["tokens"]
    print(f"Total tokens: {len(tokens)}")
    print(f"Avg S2 (poem): {result['summary']['avg_s2']:.4f}")

    # Find occurrences of each refrain
    for label, refrain_key in [("A1", "refrain_A1"), ("A2", "refrain_A2")]:
        refrain_text = poem_dict[refrain_key]
        occurrences = find_refrain_occurrences(tokens, refrain_text)
        print(f"\n  Refrain {label}: \"{refrain_text}\"")
        print(f"  Found {len(occurrences)} occurrence(s)")
        for occ in occurrences:
            print(f"    Occ #{occ['occurrence_num']} @ token pos {occ['start_position']}: "
                  f"avg_S2={occ['avg_s2']:.4f}  surp={occ['avg_surprisal']:.4f}  "
                  f"ent={occ['avg_entropy']:.4f}  tokens={''.join(occ['token_texts'])!r}")

    return result, tokens


def compute_decay_stats(poem_dict, result):
    """Return summary decay stats for each refrain."""
    tokens = result["tokens"]
    output = {
        "title": poem_dict["title"],
        "author": poem_dict["author"],
        "year": poem_dict["year"],
        "poem_avg_s2": result["summary"]["avg_s2"],
        "refrains": {}
    }

    for label, refrain_key in [("A1", "refrain_A1"), ("A2", "refrain_A2")]:
        refrain_text = poem_dict[refrain_key]
        occurrences = find_refrain_occurrences(tokens, refrain_text)
        if len(occurrences) >= 2:
            first_s2 = occurrences[0]["avg_s2"]
            last_s2 = occurrences[-1]["avg_s2"]
            delta_s2 = last_s2 - first_s2
            all_s2 = [o["avg_s2"] for o in occurrences]
            # Is there a monotone decrease?
            diffs = [all_s2[i+1] - all_s2[i] for i in range(len(all_s2)-1)]
            monotone_decrease = all(d <= 0 for d in diffs)
            output["refrains"][label] = {
                "text": refrain_text,
                "n_occurrences": len(occurrences),
                "s2_per_occurrence": [round(o["avg_s2"], 4) for o in occurrences],
                "surprisal_per_occurrence": [round(o["avg_surprisal"], 4) for o in occurrences],
                "entropy_per_occurrence": [round(o["avg_entropy"], 4) for o in occurrences],
                "first_s2": round(first_s2, 4),
                "last_s2": round(last_s2, 4),
                "delta_s2_first_to_last": round(delta_s2, 4),
                "monotone_decrease": monotone_decrease,
                "occurrences": [
                    {
                        "num": o["occurrence_num"],
                        "pos": o["start_position"],
                        "avg_s2": round(o["avg_s2"], 4),
                        "avg_surprisal": round(o["avg_surprisal"], 4),
                        "avg_entropy": round(o["avg_entropy"], 4),
                    }
                    for o in occurrences
                ]
            }
        else:
            output["refrains"][label] = {
                "text": refrain_text,
                "n_occurrences": len(occurrences),
                "note": "insufficient occurrences to compute decay"
            }

    return output


if __name__ == "__main__":
    import json

    all_stats = []
    all_results = {}

    for poem_dict in VILLANELLES:
        result, tokens = analyze_villanelle(poem_dict)
        stats = compute_decay_stats(poem_dict, result)
        all_stats.append(stats)
        all_results[poem_dict["title"]] = result

    # Print summary
    print("\n\n" + "="*60)
    print("SUMMARY: S2 Decay Across Refrain Occurrences")
    print("="*60)

    for stats in all_stats:
        print(f"\n{stats['title']} ({stats['year']})")
        print(f"  Poem avg S2: {stats['poem_avg_s2']:.4f}")
        for label, rdata in stats["refrains"].items():
            if rdata["n_occurrences"] < 2:
                continue
            print(f"\n  Refrain {label}: \"{rdata['text'][:50]}\"")
            print(f"  Occurrences: {rdata['n_occurrences']}")
            print(f"  S2 by occurrence: {rdata['s2_per_occurrence']}")
            print(f"  Surprisal:        {rdata['surprisal_per_occurrence']}")
            print(f"  Entropy:          {rdata['entropy_per_occurrence']}")
            print(f"  Delta S2 (first→last): {rdata['delta_s2_first_to_last']:+.4f}")
            print(f"  Monotone decrease: {rdata['monotone_decrease']}")

    # Aggregate across all poems + refrains
    all_deltas = []
    for stats in all_stats:
        for label, rdata in stats["refrains"].items():
            if rdata["n_occurrences"] >= 2 and "delta_s2_first_to_last" in rdata:
                all_deltas.append(rdata["delta_s2_first_to_last"])

    if all_deltas:
        print(f"\n\nAGGREGATE:")
        print(f"  Mean delta S2 (first→last): {sum(all_deltas)/len(all_deltas):+.4f}")
        print(f"  All negative (decay confirmed): {all(d < 0 for d in all_deltas)}")
        print(f"  Any negative: {any(d < 0 for d in all_deltas)}")
        print(f"  N refrains with ≥2 occurrences: {len(all_deltas)}")

    # Save results
    output = {
        "experiment": "villanelle_refrain_decay",
        "date": "2026-12-17",
        "hypothesis": "S2 decreases across repeated refrain occurrences as GPT-2 builds within-poem structural expectation",
        "poems_analyzed": len(VILLANELLES),
        "results": all_stats,
    }

    with open("results/villanelle_refrain_decay.json", "w") as f:
        json.dump(output, f, indent=2)
    print("\n\nResults saved to results/villanelle_refrain_decay.json")
