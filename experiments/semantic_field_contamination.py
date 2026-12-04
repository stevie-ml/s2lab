"""
Semantic Field Contamination: When Poems Borrow Vocabulary from Outside Their Domain

Hypothesis: Poetry's most surprising moments (high S2) often come from "contaminating"
vocabulary — words from a semantic field that is foreign to the poem's dominant domain.
e.g., scientific language in a nature poem, domestic language in a war poem.

Method:
1. Build lexicons for ~10 semantic fields
2. For each poem, classify content tokens into fields
3. Identify dominant field (most common)
4. Compare S2 of in-field vs out-of-field tokens (excluding function words, stanza artifacts)
5. Find poets with the highest contamination ratios
6. Build a cross-field matrix: which field pairs produce the highest S2?
"""

import json
import os
import re
from collections import defaultdict

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")

# ── Semantic field lexicons ──────────────────────────────────────────────────
# Each field: core vocabulary plus morphological variants covered by prefix matching
FIELDS = {
    "nature": {
        "tokens": {
            "tree", "trees", "forest", "wood", "woods", "leaf", "leaves", "branch", "branches",
            "flower", "flowers", "rose", "roses", "grass", "meadow", "field", "fields",
            "river", "stream", "brook", "lake", "sea", "ocean", "wave", "waves", "shore",
            "sky", "cloud", "clouds", "rain", "snow", "wind", "storm", "sun", "moon", "star",
            "stars", "light", "dark", "darkness", "night", "dawn", "dusk", "spring", "summer",
            "autumn", "winter", "season", "earth", "ground", "stone", "rock", "mountain",
            "hill", "valley", "garden", "bird", "birds", "song", "fly", "flies", "wing",
            "wings", "bee", "bees", "fish", "water", "fire", "flame", "smoke", "air",
            "breeze", "mist", "fog", "frost", "ice", "blossom", "bloom", "seed", "root",
            "roots", "soil", "sand", "dust", "dew", "tide", "moon", "moonlight", "sunlight",
            "shadow", "noon", "evening", "morning", "day", "night", "wood", "oak", "elm",
            "pine", "cedar", "birch", "willow", "vine", "moss", "fern", "heather",
            "nightingale", "sparrow", "eagle", "hawk", "swan", "dove", "raven", "crow",
            "wolf", "deer", "fox", "rabbit", "horse", "cow", "sheep", "lamb",
        }
    },
    "body": {
        "tokens": {
            "body", "flesh", "bone", "bones", "blood", "skin", "hand", "hands", "eye",
            "eyes", "ear", "ears", "mouth", "lips", "tongue", "throat", "heart", "breast",
            "chest", "arm", "arms", "leg", "legs", "foot", "feet", "head", "face", "hair",
            "finger", "fingers", "thumb", "knee", "knees", "shoulder", "shoulders", "back",
            "spine", "rib", "ribs", "lung", "lungs", "brain", "mind", "nerve", "nerves",
            "vein", "veins", "pulse", "breath", "breathe", "sigh", "weep", "wept", "cry",
            "tears", "smile", "laugh", "kiss", "touch", "feel", "hurt", "pain", "wound",
            "wounds", "scar", "scars", "sweat", "blush", "pale", "tremble", "trembling",
            "shiver", "shake", "shaking", "nod", "bow", "kneel", "rise", "fall", "sleep",
            "dream", "wake", "born", "birth", "alive", "dead", "die", "dying", "death",
        }
    },
    "death_mortality": {
        "tokens": {
            "death", "dead", "die", "died", "dying", "grave", "tomb", "coffin", "buried",
            "burial", "mourn", "mourning", "grief", "loss", "lost", "gone", "absent",
            "ghost", "ghosts", "spirit", "spirits", "soul", "souls", "heaven", "hell",
            "afterlife", "eternal", "eternity", "immortal", "mortality", "perish", "perished",
            "decay", "rot", "dust", "ashes", "funeral", "elegy", "requiem", "dirge",
            "corpse", "shroud", "skull", "bone", "bones", "pale", "cold", "silence",
            "stillness", "nothingness", "void", "abyss", "dark", "darkness", "shadow",
            "fade", "fading", "wither", "withered", "ruin", "ruins", "relic", "memory",
            "memories", "forget", "forgotten", "remember", "remembrance",
        }
    },
    "spiritual_religious": {
        "tokens": {
            "god", "lord", "christ", "jesus", "holy", "sacred", "divine", "heaven",
            "angel", "angels", "saint", "saints", "prayer", "pray", "faith", "grace",
            "soul", "spirit", "blessed", "blessing", "sin", "salvation", "redemption",
            "church", "cathedral", "altar", "cross", "bible", "scripture", "gospel",
            "eternal", "immortal", "temple", "shrine", "priest", "prophet", "prophet",
            "psalm", "hymn", "worship", "devotion", "miracle", "paradise", "eden",
            "creation", "creator", "almighty", "piety", "pious", "righteous", "virtue",
            "mercy", "forgiveness", "confession", "repentance", "covenant", "vision",
            "revelation", "transcend", "transcendence", "mystical", "mysticism",
        }
    },
    "domestic_everyday": {
        "tokens": {
            "house", "home", "room", "door", "window", "wall", "floor", "ceiling",
            "kitchen", "table", "chair", "bed", "pillow", "blanket", "curtain", "curtains",
            "shelf", "shelves", "book", "books", "cup", "glass", "plate", "knife",
            "bread", "food", "meal", "cook", "fire", "hearth", "stove", "lamp", "light",
            "street", "road", "path", "garden", "yard", "neighbor", "town", "city",
            "mother", "father", "child", "children", "family", "wife", "husband", "sister",
            "brother", "daughter", "son", "friend", "friends", "letter", "news", "day",
            "morning", "evening", "night", "sleep", "wake", "work", "rest", "walk",
            "talk", "speak", "listen", "eat", "drink", "wear", "cloth", "clothes", "dress",
            "hat", "coat", "shoe", "shoes", "hand", "hands",
        }
    },
    "scientific_technical": {
        "tokens": {
            "atom", "atoms", "molecule", "molecules", "cell", "cells", "particle",
            "particles", "electron", "proton", "neutron", "quantum", "energy", "force",
            "mass", "gravity", "light", "wave", "frequency", "velocity", "acceleration",
            "equation", "formula", "theory", "hypothesis", "experiment", "data", "analysis",
            "calculate", "measure", "measure", "number", "numbers", "zero", "infinity",
            "carbon", "oxygen", "nitrogen", "hydrogen", "chemical", "chemistry", "physics",
            "biology", "evolution", "gene", "genes", "dna", "brain", "neural", "neuron",
            "neurons", "signal", "signals", "circuit", "circuits", "computer", "code",
            "algorithm", "system", "systems", "process", "processes", "mechanism",
            "structure", "function", "variable", "constant", "ratio", "proportion",
            "spectrum", "radiation", "telescope", "microscope", "laboratory",
        }
    },
    "emotional_psychological": {
        "tokens": {
            "love", "hate", "fear", "joy", "grief", "sadness", "anger", "rage",
            "desire", "longing", "hope", "despair", "anxiety", "dread", "shame",
            "pride", "guilt", "envy", "jealousy", "pity", "compassion", "tenderness",
            "loneliness", "solitude", "isolation", "alienation", "yearning", "nostalgia",
            "melancholy", "happiness", "pleasure", "pain", "suffering", "bliss",
            "ecstasy", "agony", "anguish", "torment", "peace", "calm", "serenity",
            "chaos", "confusion", "wonder", "awe", "amazement", "bewilderment",
            "passion", "hunger", "emptiness", "fullness", "boredom", "restlessness",
            "excitement", "terror", "horror", "disgust", "contempt", "admiration",
            "reverence", "devotion", "attachment", "loss", "need", "want",
        }
    },
    "urban_industrial": {
        "tokens": {
            "city", "cities", "street", "streets", "road", "roads", "building",
            "buildings", "factory", "factories", "machine", "machines", "engine",
            "engines", "steel", "iron", "concrete", "brick", "glass", "metal",
            "smoke", "noise", "crowd", "crowds", "traffic", "bridge", "bridges",
            "tower", "towers", "subway", "train", "trains", "car", "cars", "truck",
            "trucks", "electric", "electricity", "wire", "wires", "light", "lights",
            "neon", "advertisement", "newspaper", "phone", "telephone", "radio",
            "television", "screen", "screens", "market", "commerce", "industry",
            "labor", "worker", "workers", "wage", "wages", "money", "cash", "coin",
            "coins", "bank", "banks", "commerce", "trade", "business", "office",
            "desk", "paper", "papers", "clock", "time", "schedule", "modern",
        }
    },
    "war_violence": {
        "tokens": {
            "war", "battle", "fight", "fought", "kill", "killed", "death", "dead",
            "wound", "wounded", "blood", "sword", "gun", "guns", "rifle", "bomb",
            "bombs", "soldier", "soldiers", "army", "armies", "enemy", "enemies",
            "victory", "defeat", "march", "marching", "fire", "shot", "shots",
            "attack", "defense", "siege", "siege", "flag", "flags", "drum", "drums",
            "trumpet", "battle", "front", "trenches", "trench", "bullet", "bullets",
            "cannon", "cannons", "cavalry", "infantry", "corpse", "corpses", "ruin",
            "ruins", "destroy", "destruction", "conquer", "conquest", "power",
            "violence", "brutal", "savage", "massacre", "slaughter", "bleed",
            "bleeding", "fell", "fallen", "hero", "heroes", "sacrifice", "glory",
        }
    },
    "time_history": {
        "tokens": {
            "time", "age", "era", "century", "decade", "year", "years", "past",
            "present", "future", "history", "ancient", "old", "new", "long",
            "long", "eternal", "moment", "moments", "hour", "hours", "minute",
            "day", "days", "night", "nights", "week", "weeks", "month", "months",
            "season", "seasons", "then", "now", "once", "ever", "never", "always",
            "yesterday", "tomorrow", "today", "before", "after", "since", "until",
            "begin", "beginning", "end", "ending", "last", "first", "former",
            "latter", "early", "late", "recent", "modern", "medieval", "classical",
            "forgotten", "remembered", "legacy", "tradition", "generation",
            "generations", "ancestor", "ancestors", "descendant", "descendants",
            "chronicle", "record", "archive", "ruin", "ruins", "monument",
        }
    },
}


def classify_token(word_lower):
    """Return list of field names the word belongs to."""
    matched = []
    for field, data in FIELDS.items():
        if word_lower in data["tokens"]:
            matched.append(field)
    return matched


def is_content_word(token):
    """Filter out function words and punctuation."""
    stripped = token.strip()
    if not stripped or not stripped[0].isalpha():
        return False
    lower = stripped.lower()
    function_words = {
        "the", "a", "an", "in", "on", "at", "to", "for", "of", "by", "with",
        "from", "as", "is", "are", "was", "were", "be", "been", "being", "have",
        "has", "had", "do", "does", "did", "will", "would", "could", "should",
        "may", "might", "must", "shall", "can", "not", "no", "nor", "or", "and",
        "but", "so", "yet", "if", "then", "than", "that", "this", "these", "those",
        "it", "its", "i", "my", "me", "you", "your", "he", "she", "him", "her",
        "his", "we", "our", "us", "they", "them", "their", "who", "what", "which",
        "when", "where", "how", "why", "all", "some", "any", "each", "every",
        "both", "few", "more", "most", "other", "such", "own", "same", "just",
        "also", "even", "still", "back", "here", "there", "about", "up", "out",
        "into", "through", "over", "again", "very", "too", "much", "many",
    }
    return lower not in function_words and len(lower) > 2


def main():
    with open(os.path.join(RESULTS_DIR, "corpus_results.json")) as f:
        corpus = json.load(f)

    print(f"Loaded {len(corpus)} poems")

    poem_analyses = []
    field_pair_s2 = defaultdict(list)  # (dominant_field, intruding_field) -> [s2 values]
    all_in_field = []
    all_out_field = []
    poet_stats = defaultdict(lambda: {"in": [], "out": [], "contamination_ratio": 0})

    for poem in corpus:
        meta = poem["metadata"]
        tokens = poem["tokens"]

        # filter: artifact-free content tokens with field classification
        classified = []
        for tok in tokens:
            if tok["p_newline"] >= 0.9:
                continue
            token_str = tok["token"].strip()
            if not is_content_word(token_str):
                continue
            fields = classify_token(token_str.lower())
            classified.append({
                "token": token_str,
                "s2": tok["s2"],
                "fields": fields,
            })

        if len(classified) < 10:
            continue

        # count field frequencies
        field_counts = defaultdict(int)
        for c in classified:
            for f in c["fields"]:
                field_counts[f] += 1

        if not field_counts:
            continue

        dominant = max(field_counts, key=field_counts.get)
        dominant_count = field_counts[dominant]
        total_classified = sum(1 for c in classified if c["fields"])

        if total_classified < 5 or dominant_count < 3:
            continue

        in_field_s2 = []
        out_field_s2 = []
        out_field_examples = defaultdict(list)

        for c in classified:
            if not c["fields"]:
                continue
            if dominant in c["fields"]:
                in_field_s2.append(c["s2"])
            else:
                out_field_s2.append(c["s2"])
                for f in c["fields"]:
                    field_pair_s2[(dominant, f)].append(c["s2"])
                    out_field_examples[f].append((c["token"], c["s2"]))

        if not in_field_s2 or not out_field_s2:
            continue

        mean_in = sum(in_field_s2) / len(in_field_s2)
        mean_out = sum(out_field_s2) / len(out_field_s2)
        contamination_ratio = len(out_field_s2) / (len(in_field_s2) + len(out_field_s2))

        all_in_field.extend(in_field_s2)
        all_out_field.extend(out_field_s2)

        author = meta.get("author", "Unknown")
        poet_stats[author]["in"].extend(in_field_s2)
        poet_stats[author]["out"].extend(out_field_s2)

        poem_analyses.append({
            "title": meta.get("title", "?"),
            "author": author,
            "era": meta.get("era", "?"),
            "dominant_field": dominant,
            "in_field_n": len(in_field_s2),
            "out_field_n": len(out_field_s2),
            "mean_in_s2": round(mean_in, 3),
            "mean_out_s2": round(mean_out, 3),
            "out_minus_in": round(mean_out - mean_in, 3),
            "contamination_ratio": round(contamination_ratio, 3),
            "out_field_examples": {
                k: sorted(v, key=lambda x: -x[1])[:3]
                for k, v in out_field_examples.items()
            },
        })

    print(f"\nAnalyzed {len(poem_analyses)} poems with sufficient field classification")

    # Overall result
    global_mean_in = sum(all_in_field) / len(all_in_field) if all_in_field else 0
    global_mean_out = sum(all_out_field) / len(all_out_field) if all_out_field else 0
    print(f"\n=== GLOBAL RESULT ===")
    print(f"In-field tokens: {len(all_in_field)}, mean S2 = {global_mean_in:.3f}")
    print(f"Out-of-field tokens: {len(all_out_field)}, mean S2 = {global_mean_out:.3f}")
    print(f"Delta (out - in): {global_mean_out - global_mean_in:.3f}")

    # Cross-field matrix: mean S2 for each (dominant, intruding) pair
    pair_stats = {}
    for (dom, intru), vals in field_pair_s2.items():
        if len(vals) >= 5:
            pair_stats[f"{dom}→{intru}"] = {
                "n": len(vals),
                "mean_s2": round(sum(vals) / len(vals), 3),
            }

    print(f"\n=== TOP CROSS-FIELD COMBINATIONS (by mean S2) ===")
    top_pairs = sorted(pair_stats.items(), key=lambda x: -x[1]["mean_s2"])[:15]
    for pair, stats in top_pairs:
        print(f"  {pair}: n={stats['n']}, mean S2={stats['mean_s2']:.3f}")

    # Top poems by contamination effect (out_minus_in)
    top_poems = sorted(poem_analyses, key=lambda x: -x["out_minus_in"])[:15]
    print(f"\n=== TOP POEMS BY CONTAMINATION EFFECT (out - in S2) ===")
    for p in top_poems:
        print(f"  {p['title'][:40]} ({p['author'][:20]}) | dom: {p['dominant_field']}")
        print(f"    in={p['mean_in_s2']:.2f}, out={p['mean_out_s2']:.2f}, delta={p['out_minus_in']:.2f}, contam={p['contamination_ratio']:.2f}")

    # Poet-level contamination analysis
    poet_results = []
    for poet, stats in poet_stats.items():
        if len(stats["in"]) >= 10 and len(stats["out"]) >= 5:
            mean_in_p = sum(stats["in"]) / len(stats["in"])
            mean_out_p = sum(stats["out"]) / len(stats["out"])
            poet_results.append({
                "poet": poet,
                "in_n": len(stats["in"]),
                "out_n": len(stats["out"]),
                "mean_in_s2": round(mean_in_p, 3),
                "mean_out_s2": round(mean_out_p, 3),
                "delta": round(mean_out_p - mean_in_p, 3),
                "contam_ratio": round(len(stats["out"]) / (len(stats["in"]) + len(stats["out"])), 3),
            })

    top_poets = sorted(poet_results, key=lambda x: -x["delta"])[:20]
    print(f"\n=== POETS WITH HIGHEST CONTAMINATION EFFECT ===")
    for p in top_poets:
        print(f"  {p['poet']}: in={p['mean_in_s2']:.2f}, out={p['mean_out_s2']:.2f}, delta={p['delta']:.2f}, ratio={p['contam_ratio']:.2f}")

    # Dominant field distribution
    dom_counts = defaultdict(int)
    dom_s2_delta = defaultdict(list)
    for p in poem_analyses:
        dom_counts[p["dominant_field"]] += 1
        dom_s2_delta[p["dominant_field"]].append(p["out_minus_in"])

    print(f"\n=== DOMINANT FIELD DISTRIBUTION & CONTAMINATION EFFECT ===")
    for field, count in sorted(dom_counts.items(), key=lambda x: -x[1]):
        vals = dom_s2_delta[field]
        mean_delta = sum(vals) / len(vals) if vals else 0
        print(f"  {field}: {count} poems, mean contamination delta={mean_delta:.3f}")

    # Save results
    output = {
        "global": {
            "in_field_n": len(all_in_field),
            "out_field_n": len(all_out_field),
            "global_mean_in_s2": round(global_mean_in, 3),
            "global_mean_out_s2": round(global_mean_out, 3),
            "delta": round(global_mean_out - global_mean_in, 3),
        },
        "poems": poem_analyses,
        "poet_stats": top_poets,
        "cross_field_pairs": dict(sorted(pair_stats.items(), key=lambda x: -x[1]["mean_s2"])),
        "dominant_field_distribution": {
            k: {
                "count": dom_counts[k],
                "mean_contamination_delta": round(sum(dom_s2_delta[k]) / len(dom_s2_delta[k]), 3)
                if dom_s2_delta[k] else 0,
            }
            for k in dom_counts
        },
    }

    out_path = os.path.join(RESULTS_DIR, "semantic_field_contamination.json")
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
