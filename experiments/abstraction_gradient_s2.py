"""
Abstraction Gradient and S₂: Does specificity = surprise?

Tests whether the ABSTRACTION LEVEL of a word predicts its S₂ in poetry.
Cognitive semantics distinguishes: super-abstract → abstract-emotional →
abstract-conceptual → concrete-generic → concrete-specific → proper nouns.

Key hypothesis: "Poetic vocabulary" (love, death, beauty, soul) may be LOW S₂
because GPT-2 has absorbed so much poetry that these words are expected.
Concrete-specific vocabulary (daisy, nightingale, granite) may be HIGH S₂
because it departs from the model's expectations.

If confirmed, this inverts the common view that abstract poetry is "harder" —
information-theoretically, concrete specificity is what surprises.
"""

import json
import os
import statistics
from collections import defaultdict

RESULTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "results")
FINDINGS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "findings")

# ─── Lexicons by abstraction level ──────────────────────────────────────────

# Level 1: Super-abstract philosophical / ontological vocabulary
SUPER_ABSTRACT = {
    "being", "existence", "reality", "infinity", "eternity", "essence",
    "truth", "nothingness", "void", "chaos", "cosmos", "totality",
    "substance", "becoming", "unity", "multiplicity", "transcendence",
    "immanence", "absolute", "relative", "universal", "particular",
    "eternal", "temporal", "infinite", "finite", "nothing", "everything",
    "everywhere", "nowhere", "always", "never",
}

# Level 2: Abstract emotional / experiential — classic "poetic" vocabulary
ABSTRACT_EMOTIONAL = {
    "love", "death", "grief", "hope", "fear", "joy", "sorrow", "pain",
    "beauty", "sadness", "happiness", "anger", "longing", "despair",
    "bliss", "anguish", "delight", "shame", "wonder", "awe", "envy",
    "pride", "guilt", "regret", "nostalgia", "yearning", "ecstasy",
    "melancholy", "rapture", "dread", "loneliness", "desire", "passion",
    "tenderness", "bitterness", "rage", "serenity", "terror", "bliss",
    "devotion", "reverence", "compassion", "pity", "remorse",
}

# Level 3: Abstract conceptual — ideas, forces, states
ABSTRACT_CONCEPTUAL = {
    "time", "life", "mind", "soul", "spirit", "world", "nature", "God",
    "faith", "sin", "grace", "heaven", "hell", "fate", "fortune", "chance",
    "power", "knowledge", "memory", "thought", "dream", "vision", "shadow",
    "darkness", "light", "silence", "music", "art", "poetry", "language",
    "history", "future", "past", "present", "space", "earth", "air", "fire",
    "water", "night", "day", "morning", "evening", "spring", "winter",
    "summer", "autumn", "season", "war", "peace", "freedom", "justice",
    "truth", "wisdom", "folly", "virtue", "evil", "good", "wrong", "right",
}

# Level 4: Concrete generic — common physical objects / natural things
CONCRETE_GENERIC = {
    "flower", "tree", "bird", "stone", "river", "mountain", "sky", "cloud",
    "rain", "wind", "sun", "moon", "star", "sea", "wave", "leaf", "grass",
    "road", "door", "window", "hand", "eye", "heart", "face", "voice",
    "song", "word", "book", "fire", "snow", "ice", "bread", "wine",
    "blood", "bone", "flesh", "skin", "hair", "foot", "head", "mouth",
    "field", "garden", "wood", "forest", "lake", "shore", "sand", "dust",
    "smoke", "flame", "rain", "dew", "tide", "hill", "valley", "peak",
    "animal", "plant", "fruit", "seed", "root", "branch", "blossom",
}

# Level 5: Concrete specific — precise, named, non-generic species/objects
CONCRETE_SPECIFIC = {
    # Flowers and plants
    "rose", "daisy", "lily", "violet", "orchid", "poppy", "tulip", "iris",
    "lavender", "jasmine", "lotus", "daffodil", "primrose", "hawthorn",
    "clover", "heather", "thistle", "nettle", "fern", "moss", "lichen",
    "oak", "elm", "ash", "birch", "pine", "cedar", "walnut", "willow",
    "cherry", "apple", "pear", "plum", "fig", "olive", "vine", "wheat",
    # Birds
    "nightingale", "sparrow", "swallow", "hawk", "eagle", "owl", "dove",
    "robin", "wren", "lark", "raven", "crow", "finch", "thrush", "swift",
    "heron", "swan", "crane", "curlew", "plover", "cuckoo", "lapwing",
    # Other creatures
    "fox", "deer", "wolf", "rabbit", "hare", "badger", "mole", "weasel",
    "salmon", "trout", "whale", "dolphin", "bee", "wasp", "moth", "beetle",
    "spider", "worm", "snail", "serpent", "viper", "falcon", "kestrel",
    # Minerals / materials
    "granite", "marble", "flint", "chalk", "clay", "amber", "ivory",
    "obsidian", "slate", "basalt", "quartz", "crystal", "diamond", "ruby",
    "emerald", "pearl", "silver", "gold", "copper", "iron", "steel", "brass",
    # Specific weather / water
    "mist", "fog", "frost", "sleet", "hail", "drizzle", "torrent", "flood",
    "puddle", "brook", "stream", "creek", "cascade", "cataract", "glacier",
    # Foods and spices
    "honey", "vinegar", "salt", "pepper", "cinnamon", "clove", "ginger",
    "saffron", "myrrh", "frankincense", "balsam", "resin",
}

# All levels in order of abstraction
LEVELS = {
    "1_super_abstract": SUPER_ABSTRACT,
    "2_abstract_emotional": ABSTRACT_EMOTIONAL,
    "3_abstract_conceptual": ABSTRACT_CONCEPTUAL,
    "4_concrete_generic": CONCRETE_GENERIC,
    "5_concrete_specific": CONCRETE_SPECIFIC,
}

LEVEL_LABELS = {
    "1_super_abstract": "Super-abstract (being, truth, eternity)",
    "2_abstract_emotional": "Abstract-emotional (love, death, grief)",
    "3_abstract_conceptual": "Abstract-conceptual (time, soul, nature)",
    "4_concrete_generic": "Concrete-generic (flower, tree, sky)",
    "5_concrete_specific": "Concrete-specific (nightingale, granite, daisy)",
}

ARTIFACT_P = 0.90


def newline_prob(tok):
    return sum(a["prob"] for a in tok.get("alternatives", []) if a["token"].strip("\r\n") == "")


def classify_token(token_str):
    """Return the abstraction level of a token, or None."""
    clean = token_str.strip().lower().rstrip("'\".,;:!?-—")
    for level, wordset in LEVELS.items():
        if clean in wordset:
            return level
    return None


def run():
    with open(os.path.join(RESULTS_DIR, "corpus_results.json")) as f:
        results = json.load(f)

    # Separate poetry from prose control
    poetry = [r for r in results if r["metadata"]["era"] != "control"]
    prose = [r for r in results if r["metadata"]["era"] == "control"]

    # ── Collect S₂ by level for poetry ──────────────────────────────────────
    level_s2 = {level: [] for level in LEVELS}
    level_tokens = {level: [] for level in LEVELS}
    level_examples = {level: [] for level in LEVELS}  # (token, s2, title, alt_top1)

    for r in poetry:
        for tok in r["tokens"]:
            if newline_prob(tok) >= ARTIFACT_P:
                continue
            level = classify_token(tok["token"])
            if level:
                level_s2[level].append(tok["s2"])
                level_tokens[level].append(tok["token"].strip())
                top_alt = tok["alternatives"][0]["token"] if tok.get("alternatives") else "?"
                if len(level_examples[level]) < 20:
                    level_examples[level].append((tok["token"].strip(), tok["s2"], r["metadata"]["title"][:40], top_alt))

    # ── Collect for prose ───────────────────────────────────────────────────
    prose_level_s2 = {level: [] for level in LEVELS}
    for r in prose:
        for tok in r["tokens"]:
            if newline_prob(tok) >= ARTIFACT_P:
                continue
            level = classify_token(tok["token"])
            if level:
                prose_level_s2[level].append(tok["s2"])

    # ── Summary by era for top 2 and bottom 2 levels ───────────────────────
    # Compare how each era distributes across abstraction levels
    era_level_counts = defaultdict(lambda: {level: 0 for level in LEVELS})
    era_level_s2 = defaultdict(lambda: {level: [] for level in LEVELS})
    for r in poetry:
        era = r["metadata"]["era"]
        for tok in r["tokens"]:
            if newline_prob(tok) >= ARTIFACT_P:
                continue
            level = classify_token(tok["token"])
            if level:
                era_level_counts[era][level] += 1
                era_level_s2[era][level].append(tok["s2"])

    # ── High-S2 examples per level ──────────────────────────────────────────
    # Sort by S2 to get top examples
    top_examples = {}
    for level in LEVELS:
        # Re-collect with full token info for sorting
        level_full = []
        for r in poetry:
            for tok in r["tokens"]:
                if newline_prob(tok) >= ARTIFACT_P:
                    continue
                if classify_token(tok["token"]) == level:
                    top_alt = tok["alternatives"][0]["token"] if tok.get("alternatives") else "?"
                    level_full.append((tok["token"].strip(), tok["s2"], r["metadata"]["title"][:40], top_alt))
        top_examples[level] = sorted(level_full, key=lambda x: x[1], reverse=True)[:10]

    # ── Build result ─────────────────────────────────────────────────────────
    summary = {}
    for level in LEVELS:
        s2s = level_s2[level]
        prose_s2s = prose_level_s2[level]
        summary[level] = {
            "n": len(s2s),
            "mean_s2": statistics.mean(s2s) if s2s else float("nan"),
            "std_s2": statistics.stdev(s2s) if len(s2s) > 1 else float("nan"),
            "pos_ratio": sum(1 for v in s2s if v > 0) / len(s2s) if s2s else float("nan"),
            "prose_n": len(prose_s2s),
            "prose_mean_s2": statistics.mean(prose_s2s) if prose_s2s else float("nan"),
            "sample_tokens": list(set(level_tokens[level]))[:20],
            "top_examples": top_examples[level],
        }

    # ── Era preference for each abstraction level ───────────────────────────
    # Which eras use the most super-abstract / concrete-specific vocabulary?
    era_abstraction_index = {}
    for era, counts in era_level_counts.items():
        total = sum(counts.values())
        if total < 5:
            continue
        # Weighted abstraction score: level 1 = 5 (most abstract), level 5 = 1 (most concrete)
        weights = {"1_super_abstract": 5, "2_abstract_emotional": 4,
                   "3_abstract_conceptual": 3, "4_concrete_generic": 2, "5_concrete_specific": 1}
        weighted_sum = sum(counts[level] * weights[level] for level in LEVELS)
        era_abstraction_index[era] = {
            "abstraction_score": weighted_sum / total if total > 0 else 0,
            "total_classified": total,
            "counts": {l: counts[l] for l in LEVELS},
        }

    result = {
        "summary_by_level": summary,
        "era_abstraction_index": era_abstraction_index,
    }

    with open(os.path.join(RESULTS_DIR, "abstraction_gradient_s2.json"), "w") as f:
        json.dump(result, f, indent=2)

    return result


if __name__ == "__main__":
    result = run()
    print("Results by abstraction level:")
    for level, stats in result["summary_by_level"].items():
        label = LEVEL_LABELS[level]
        print(f"\n{label}")
        print(f"  N (poetry): {stats['n']}, Mean S₂: {stats['mean_s2']:.3f}, "
              f"+S₂%: {stats['pos_ratio']:.1%}, N (prose): {stats['prose_n']}, "
              f"Prose mean: {stats['prose_mean_s2']:.3f}")
        print(f"  Top examples: {stats['top_examples'][:5]}")
