"""
Semantic Pioneer vs. Orphan: The Temporal Direction of Surprise

For each high-S2 token (surprise event), we ask:
  - Does this token's semantic field PRECEDE it in the poem? (backward context)
  - Does this token's semantic field FOLLOW it in the poem? (forward context)

This yields a 2×2 taxonomy of surprise moments:
  - PIONEER: not in backward ctx, present in forward ctx
    → token INTRODUCES a new semantic thread that the poem then develops
  - ORPHAN: not in backward ctx, not in forward ctx
    → a one-off semantic intrusion, isolated
  - ARRIVAL: present in backward ctx, not in forward ctx
    → token arrives within an established field, then the field is abandoned
  - CONFLUENCE: present in both backward and forward ctx
    → token is semantically consistent with both what came before and what follows

Research question: What proportion of poetic surprise is each type?
Do eras or poets differ in their preference for pioneer vs. orphan moves?
"""

import json
import os
from collections import defaultdict

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")

# Same field lexicons as semantic_field_contamination.py (abbreviated for speed)
FIELDS = {
    "nature": {
        "tree", "trees", "forest", "wood", "woods", "leaf", "leaves", "branch",
        "flower", "flowers", "rose", "roses", "grass", "meadow", "river", "stream",
        "lake", "sea", "ocean", "wave", "shore", "sky", "cloud", "clouds", "rain",
        "snow", "wind", "storm", "sun", "moon", "star", "stars", "earth", "ground",
        "stone", "rock", "mountain", "hill", "valley", "garden", "bird", "birds",
        "wing", "wings", "bee", "fish", "water", "fire", "flame", "air", "breeze",
        "mist", "fog", "frost", "ice", "blossom", "bloom", "seed", "root", "soil",
        "sand", "dust", "dew", "tide", "oak", "elm", "pine", "birch", "willow",
        "nightingale", "sparrow", "eagle", "swan", "dove", "raven", "wolf", "deer",
    },
    "body": {
        "body", "flesh", "bone", "bones", "blood", "skin", "hand", "hands", "eye",
        "eyes", "ear", "ears", "mouth", "lips", "tongue", "throat", "heart", "breast",
        "chest", "arm", "arms", "leg", "legs", "foot", "feet", "head", "face", "hair",
        "finger", "fingers", "knee", "knees", "shoulder", "back", "lung", "lungs",
        "brain", "mind", "nerve", "veins", "pulse", "breath", "breathe", "sigh",
        "tears", "smile", "laugh", "kiss", "touch", "pain", "wound", "scar",
    },
    "death_mortality": {
        "death", "dead", "die", "died", "dying", "grave", "tomb", "coffin", "buried",
        "mourn", "grief", "loss", "ghost", "spirit", "soul", "heaven", "hell",
        "eternal", "immortal", "mortality", "perish", "decay", "dust", "ashes",
        "funeral", "corpse", "shroud", "skull", "fade", "wither", "ruin", "void",
    },
    "spiritual_religious": {
        "god", "lord", "christ", "holy", "sacred", "divine", "heaven", "angel",
        "saint", "prayer", "faith", "grace", "soul", "blessed", "sin", "salvation",
        "church", "altar", "cross", "eternal", "temple", "psalm", "hymn", "worship",
        "miracle", "paradise", "creation", "mercy", "vision", "transcend", "mystical",
    },
    "domestic_everyday": {
        "house", "home", "room", "door", "window", "wall", "floor", "kitchen",
        "table", "chair", "bed", "pillow", "curtain", "book", "cup", "glass",
        "plate", "bread", "meal", "hearth", "lamp", "street", "road", "path",
        "mother", "father", "child", "children", "family", "wife", "husband",
        "sister", "brother", "daughter", "son", "friend", "letter", "cloth",
    },
    "emotional_psychological": {
        "love", "hate", "fear", "joy", "grief", "sadness", "anger", "rage",
        "desire", "longing", "hope", "despair", "anxiety", "dread", "shame",
        "pride", "guilt", "envy", "pity", "tenderness", "loneliness", "solitude",
        "yearning", "nostalgia", "melancholy", "happiness", "pleasure", "pain",
        "suffering", "bliss", "ecstasy", "agony", "anguish", "peace", "calm",
        "wonder", "awe", "passion", "emptiness", "terror", "horror",
    },
    "time_history": {
        "time", "age", "era", "century", "decade", "year", "years", "past",
        "present", "future", "history", "ancient", "old", "eternal", "moment",
        "hour", "day", "days", "night", "yesterday", "tomorrow", "begin", "end",
        "last", "first", "early", "late", "modern", "generation", "ancestor",
        "legacy", "tradition", "forgotten", "chronicle", "monument",
    },
    "urban_industrial": {
        "city", "street", "building", "factory", "machine", "engine", "steel",
        "iron", "concrete", "brick", "crowd", "bridge", "tower", "subway", "train",
        "car", "electric", "wire", "neon", "newspaper", "phone", "computer",
        "market", "commerce", "worker", "wage", "money", "bank", "office", "clock",
    },
    "war_violence": {
        "war", "battle", "fight", "kill", "killed", "wound", "blood", "sword",
        "gun", "rifle", "bomb", "soldier", "army", "enemy", "victory", "defeat",
        "march", "fire", "attack", "trench", "bullet", "cannon", "destroy",
        "violence", "massacre", "slaughter", "hero", "sacrifice", "glory",
    },
}

FUNCTION_WORDS = {
    "the", "a", "an", "in", "on", "at", "to", "for", "of", "by", "with",
    "from", "as", "is", "are", "was", "were", "be", "been", "have", "has",
    "had", "do", "does", "did", "will", "would", "could", "should", "may",
    "might", "must", "can", "not", "no", "or", "and", "but", "so", "if",
    "then", "than", "that", "this", "these", "those", "it", "its", "i",
    "my", "me", "you", "your", "he", "she", "him", "her", "his", "we",
    "our", "us", "they", "them", "their", "who", "what", "which", "all",
    "some", "any", "each", "every", "both", "more", "most", "other", "just",
    "also", "even", "still", "here", "there", "about", "up", "out",
    "into", "through", "over", "very", "too", "much", "many", "back",
}


def classify_token_fields(word):
    w = word.strip().lower()
    if not w or not w[0].isalpha() or w in FUNCTION_WORDS or len(w) <= 2:
        return []
    return [f for f, tokens in FIELDS.items() if w in tokens]


def get_fields_in_window(token_list, start, end):
    """Return set of semantic fields present in token_list[start:end]."""
    fields = set()
    for tok in token_list[max(0, start):end]:
        fields.update(classify_token_fields(tok["token"]))
    return fields


def classify_surprise(fields_here, fields_before, fields_after):
    """Classify a high-S2 token into the 2x2 taxonomy."""
    if not fields_here:
        return "unclassified"
    # Check overlap with context windows
    in_before = bool(fields_here & fields_before)
    in_after = bool(fields_here & fields_after)
    if not in_before and in_after:
        return "pioneer"
    elif not in_before and not in_after:
        return "orphan"
    elif in_before and not in_after:
        return "arrival"
    else:  # in_before and in_after
        return "confluence"


def main():
    with open(os.path.join(RESULTS_DIR, "corpus_results.json")) as f:
        corpus = json.load(f)

    S2_THRESHOLD = 2.0
    WINDOW = 10  # tokens to look before/after

    # Global counters
    type_counts = defaultdict(int)
    type_s2 = defaultdict(list)

    # Era breakdown
    era_types = defaultdict(lambda: defaultdict(int))
    era_s2 = defaultdict(lambda: defaultdict(list))

    # Poet breakdown
    poet_types = defaultdict(lambda: defaultdict(int))
    poet_total = defaultdict(int)

    # Examples for each type
    examples = defaultdict(list)

    poems_analyzed = 0

    for poem in corpus:
        meta = poem.get("metadata", {})
        era = meta.get("era", "unknown")
        author = meta.get("author", "unknown")
        title = meta.get("title", "")
        lang = meta.get("language", "en")

        if lang != "en":
            continue

        tokens = poem.get("tokens", [])
        if len(tokens) < 20:
            continue

        # Clean: remove stanza-break artifacts
        clean = [t for t in tokens if t.get("p_newline", 0) < 0.9]
        if len(clean) < 15:
            continue

        poems_analyzed += 1

        for idx, tok in enumerate(clean):
            if tok["s2"] < S2_THRESHOLD:
                continue

            tok_fields = classify_token_fields(tok["token"])
            if not tok_fields:
                continue  # unclassifiable token (function word or no field match)

            fields_before = get_fields_in_window(clean, idx - WINDOW, idx)
            fields_after = get_fields_in_window(clean, idx + 1, idx + 1 + WINDOW)

            tok_fields_set = set(tok_fields)
            category = classify_surprise(tok_fields_set, fields_before, fields_after)

            type_counts[category] += 1
            type_s2[category].append(tok["s2"])

            era_types[era][category] += 1
            era_s2[era][category].append(tok["s2"])

            poet_types[author][category] += 1
            poet_total[author] += 1

            if len(examples[category]) < 5:
                context = tok.get("context_before", "")
                examples[category].append({
                    "token": tok["token"].strip(),
                    "s2": round(tok["s2"], 2),
                    "fields": list(tok_fields_set),
                    "context": context[-60:] if context else "",
                    "title": title,
                    "author": author,
                })

    print(f"\nPoems analyzed: {poems_analyzed}")
    total = sum(type_counts.values())
    print(f"Total classified high-S2 events: {total}\n")

    # --- Global taxonomy ---
    print("=" * 60)
    print("GLOBAL TAXONOMY OF HIGH-S2 EVENTS")
    print("=" * 60)
    print(f"{'Type':<14} {'Count':>7} {'%':>7} {'Avg S2':>8}")
    print("-" * 44)
    for t in ["pioneer", "orphan", "arrival", "confluence"]:
        n = type_counts[t]
        pct = 100 * n / total if total else 0
        avg_s2 = sum(type_s2[t]) / len(type_s2[t]) if type_s2[t] else 0
        print(f"{t:<14} {n:>7} {pct:>6.1f}% {avg_s2:>8.3f}")

    # --- Examples for each type ---
    print("\n" + "=" * 60)
    print("EXAMPLES BY TYPE")
    print("=" * 60)
    for t in ["pioneer", "orphan", "arrival", "confluence"]:
        print(f"\n--- {t.upper()} ---")
        for ex in examples[t]:
            print(f"  '{ex['token']}' (S2={ex['s2']}, fields={ex['fields']})")
            print(f"    context: ...{ex['context']}")
            print(f"    from: '{ex['title']}' by {ex['author']}")

    # --- Era breakdown ---
    print("\n" + "=" * 60)
    print("BY ERA (Pioneer% | Orphan% | Arrival% | Confluence% | n)")
    print("=" * 60)

    era_data = []
    for era, type_dict in era_types.items():
        n = sum(type_dict.values())
        if n < 20:
            continue
        p = 100 * type_dict["pioneer"] / n
        o = 100 * type_dict["orphan"] / n
        a = 100 * type_dict["arrival"] / n
        c = 100 * type_dict["confluence"] / n
        era_data.append((era, p, o, a, c, n))

    era_data.sort(key=lambda x: -x[1])  # sort by pioneer%
    print(f"{'Era':<25} {'Pioneer%':>9} {'Orphan%':>8} {'Arrival%':>9} {'Conflu%':>8} {'n':>6}")
    print("-" * 70)
    for row in era_data:
        print(f"{row[0]:<25} {row[1]:>8.1f}% {row[2]:>7.1f}% {row[3]:>8.1f}% {row[4]:>7.1f}% {row[5]:>6}")

    # --- Poet breakdown (top 20 by total events) ---
    print("\n" + "=" * 60)
    print("BY POET (top 20 by event count, sorted by Pioneer%)")
    print("=" * 60)
    poet_data = []
    for author, type_dict in poet_types.items():
        n = sum(type_dict.values())
        if n < 15:
            continue
        p = 100 * type_dict["pioneer"] / n
        o = 100 * type_dict["orphan"] / n
        poet_data.append((author, p, o, n))
    poet_data.sort(key=lambda x: -x[1])

    print(f"{'Poet':<35} {'Pioneer%':>9} {'Orphan%':>8} {'n':>6}")
    print("-" * 65)
    for row in poet_data[:20]:
        print(f"{row[0]:<35} {row[1]:>8.1f}% {row[2]:>7.1f}% {row[3]:>6}")

    # Save results
    output = {
        "poems_analyzed": poems_analyzed,
        "total_events": total,
        "global_taxonomy": {
            t: {
                "count": type_counts[t],
                "pct": round(100 * type_counts[t] / total, 2) if total else 0,
                "avg_s2": round(sum(type_s2[t]) / len(type_s2[t]), 3) if type_s2[t] else 0,
            }
            for t in ["pioneer", "orphan", "arrival", "confluence"]
        },
        "examples": {t: examples[t] for t in ["pioneer", "orphan", "arrival", "confluence"]},
        "era_breakdown": {
            era: {
                t: {
                    "count": era_types[era][t],
                    "pct": round(100 * era_types[era][t] / sum(era_types[era].values()), 2)
                    if sum(era_types[era].values()) else 0,
                    "avg_s2": round(sum(era_s2[era][t]) / len(era_s2[era][t]), 3)
                    if era_s2[era][t] else 0,
                }
                for t in ["pioneer", "orphan", "arrival", "confluence"]
            }
            for era in era_types if sum(era_types[era].values()) >= 20
        },
    }

    out_path = os.path.join(RESULTS_DIR, "semantic_pioneer_vs_orphan.json")
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nResults saved to {out_path}")


if __name__ == "__main__":
    main()
