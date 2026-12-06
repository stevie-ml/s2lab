"""
Thematic Vocabulary S2 Signatures
==================================
Classify poems by dominant theme (death, love, nature, time, body, divine) using
keyword matching, then compare:
 1. Overall poem S2 by theme
 2. S2 of thematic-keyword tokens within their home poems vs. in non-home poems
 3. Whether "home theme" words are more or less surprising in their expected context
 4. Cross-era breakdown: which eras produce most thematically concentrated S2
"""

import json
import os
import statistics
from collections import defaultdict

RESULTS_PATH = os.path.join(os.path.dirname(__file__), "..", "results", "corpus_results.json")
OUT_PATH = os.path.join(os.path.dirname(__file__), "..", "results", "thematic_vocabulary_s2.json")
FINDINGS_PATH = os.path.join(os.path.dirname(__file__), "..", "findings", "thematic_vocabulary_s2.md")

ARTIFACT_P = 0.90

THEMES = {
    "death": [
        "death", "dead", "die", "dying", "died", "grave", "tomb", "corpse",
        "funeral", "coffin", "buried", "ghost", "mourning", "elegy", "epitaph",
        "skull", "bones", "ashes", "depart", "departed", "perish", "mortality",
        "immortal", "immortality", "afterlife", "heaven", "paradise", "soul",
    ],
    "love": [
        "love", "loved", "lover", "loving", "heart", "desire", "beloved",
        "passion", "kiss", "embrace", "adore", "adored", "romance", "longing",
        "devotion", "tender", "darling", "sweetheart", "affection", "fond",
        "beauty", "beautiful", "enchant", "enchanted",
    ],
    "nature": [
        "flower", "flowers", "tree", "trees", "leaf", "leaves", "rain", "wind",
        "sky", "cloud", "clouds", "river", "sea", "ocean", "mountain", "stone",
        "bird", "birds", "light", "sunlight", "moon", "moonlight", "star",
        "stars", "garden", "earth", "forest", "grass", "spring", "summer",
        "autumn", "winter", "wave", "waves",
    ],
    "time": [
        "time", "hour", "hours", "year", "years", "moment", "eternal", "forever",
        "age", "ages", "century", "yesterday", "tomorrow", "today", "past",
        "future", "present", "memory", "remember", "forget", "once", "always",
        "never", "still", "ancient", "old",
    ],
    "body": [
        "eye", "eyes", "hand", "hands", "face", "mouth", "lips", "voice",
        "head", "breast", "heart", "blood", "bone", "skin", "hair", "foot",
        "feet", "arm", "arms", "ear", "ears", "tongue", "neck", "chest",
        "finger", "fingers", "cheek",
    ],
    "divine": [
        "god", "gods", "goddess", "lord", "holy", "sacred", "heaven", "angel",
        "angels", "prayer", "pray", "soul", "spirit", "divine", "grace",
        "faith", "glory", "blessed", "worship", "temple", "altar", "sin",
        "salvation", "eternal",
    ],
}

def newline_prob(tok):
    return sum(a["prob"] for a in tok["alternatives"] if a["token"].strip("\r\n") == "")

def clean_tokens(tokens):
    return [t for t in tokens if newline_prob(t) < ARTIFACT_P]

def token_matches_theme(token_text, theme_words):
    t = token_text.strip().lower().strip(".,!?;:\"'()")
    return t in theme_words

def classify_poem(poem, min_hits=3):
    """Return dict of theme->hit_count for this poem, and the dominant theme if any."""
    text_lower = " ".join(t["token"].lower() for t in poem["tokens"])
    hits = {}
    for theme, words in THEMES.items():
        count = sum(1 for w in words if f" {w} " in f" {text_lower} " or f" {w}\n" in text_lower)
        if count >= min_hits:
            hits[theme] = count
    if not hits:
        return None, {}
    dominant = max(hits, key=hits.get)
    return dominant, hits

def main():
    with open(RESULTS_PATH) as f:
        results = json.load(f)

    # For each poem: classify by theme, store tokens
    theme_poems = defaultdict(list)      # theme -> list of poem dicts
    theme_home_tokens = defaultdict(list)  # theme -> list of S2 for in-theme tokens in home poems
    theme_away_tokens = defaultdict(list)  # theme -> list of S2 for in-theme tokens in non-home poems

    all_poem_theme = {}
    for r in results:
        if r["metadata"].get("language", "en") != "en":
            continue
        if r["metadata"]["era"] == "control":
            continue
        dominant, hits = classify_poem(r)
        if dominant:
            theme_poems[dominant].append(r)
            all_poem_theme[r["metadata"]["title"]] = dominant

    # Compute overall S2 stats by theme
    theme_stats = {}
    for theme, poems in theme_poems.items():
        theme_words_set = set(THEMES[theme])
        all_s2 = []
        for poem in poems:
            clean = clean_tokens(poem["tokens"])
            s2_vals = [t["s2"] for t in clean]
            all_s2.extend(s2_vals)
        if len(all_s2) < 10:
            continue
        theme_stats[theme] = {
            "n_poems": len(poems),
            "n_tokens": len(all_s2),
            "avg_s2": statistics.mean(all_s2),
            "std_s2": statistics.stdev(all_s2) if len(all_s2) > 1 else 0,
            "pos_ratio": sum(1 for x in all_s2 if x > 0) / len(all_s2),
            "max_s2": max(all_s2),
        }

    # Compute S2 of thematic tokens in-home vs away
    # For each token that matches a theme, record its S2 in home vs non-home poems
    for r in results:
        if r["metadata"].get("language", "en") != "en":
            continue
        if r["metadata"]["era"] == "control":
            continue
        dominant = all_poem_theme.get(r["metadata"]["title"])
        clean = clean_tokens(r["tokens"])
        for tok in clean:
            tok_text = tok["token"].strip().lower().strip(".,!?;:\"'()")
            for theme, words in THEMES.items():
                if tok_text in words:
                    if dominant == theme:
                        theme_home_tokens[theme].append(tok["s2"])
                    else:
                        theme_away_tokens[theme].append(tok["s2"])

    # Compile home vs away stats
    home_away = {}
    for theme in THEMES:
        home = theme_home_tokens.get(theme, [])
        away = theme_away_tokens.get(theme, [])
        if len(home) < 5 or len(away) < 5:
            continue
        home_away[theme] = {
            "n_home": len(home),
            "avg_s2_home": statistics.mean(home),
            "n_away": len(away),
            "avg_s2_away": statistics.mean(away),
            "delta": statistics.mean(home) - statistics.mean(away),
        }

    # Cross-era: for each theme, which eras appear most?
    theme_era = defaultdict(lambda: defaultdict(int))
    for r in results:
        if r["metadata"].get("language", "en") != "en":
            continue
        dominant = all_poem_theme.get(r["metadata"]["title"])
        if dominant:
            era = r["metadata"]["era"]
            theme_era[dominant][era] += 1

    # Save results
    output = {
        "theme_stats": theme_stats,
        "home_away": home_away,
        "theme_era": {t: dict(e) for t, e in theme_era.items()},
    }
    with open(OUT_PATH, "w") as f:
        json.dump(output, f, indent=2)

    # --- Write findings markdown ---
    lines = [
        "# Thematic Vocabulary S₂ Signatures: Do Poems About Death Surprise Differently Than Poems About Love?",
        "",
        "**Date:** 2026-12-06",
        "**Experiment:** `experiments/thematic_vocabulary_s2.py`",
        "**Results:** `results/thematic_vocabulary_s2.json`",
        f"**Corpus:** {len(results)} texts, English poetry only, control excluded",
        "",
        "---",
        "",
        "## Research Question",
        "",
        "Poetry clusters around perennial subjects: death, love, nature, time, the body, the divine.",
        "Do poems about *different* subjects have systematically different information-theoretic profiles?",
        "And — crucially — when a poet uses a *death* word in a death poem, is that word",
        "**more or less surprising** to GPT-2 than when the same death word appears in a love poem?",
        "",
        "The *home advantage* hypothesis predicts that thematic keywords in their home poems",
        "will have **lower S₂** (GPT-2 is primed by the whole poem's context to expect them).",
        "The *semantic saturation* hypothesis predicts the opposite:",
        "in a death poem, every death word feels expected — the specific word is still unknown,",
        "but GPT-2 knows death vocabulary is in play and reduces its surprisal.",
        "",
        "---",
        "",
        "## Method",
        "",
        "1. Classify each English poem by dominant theme using keyword matching (≥3 hits required).",
        "2. For six theme categories (death, love, nature, time, body, divine), compute overall poem S₂ statistics.",
        "3. For each thematic keyword token, record S₂ when it appears in a **home poem** (same theme) vs. **away poem** (different theme).",
        "4. Compare Δ(home − away) S₂ to test the home advantage vs. saturation hypotheses.",
        "",
        "---",
        "",
        "## 1. Poem-Level S₂ by Dominant Theme",
        "",
        "*(Sorted by avg S₂, artifact-free tokens, control excluded)*",
        "",
        "| Theme | n poems | n tokens | Avg S₂ | ±Std | Pos% | Max S₂ |",
        "|-------|---------|----------|--------|------|------|--------|",
    ]

    for theme in sorted(theme_stats, key=lambda t: theme_stats[t]["avg_s2"], reverse=True):
        s = theme_stats[theme]
        lines.append(
            f"| **{theme}** | {s['n_poems']} | {s['n_tokens']:,} | "
            f"{s['avg_s2']:.3f} | {s['std_s2']:.2f} | {s['pos_ratio']:.1%} | {s['max_s2']:.2f} |"
        )

    # Finding 1
    best = max(theme_stats, key=lambda t: theme_stats[t]["avg_s2"])
    worst = min(theme_stats, key=lambda t: theme_stats[t]["avg_s2"])
    lines += [
        "",
        f"**Finding 1**: `{best}` poems have the highest average S₂ ({theme_stats[best]['avg_s2']:.3f}); "
        f"`{worst}` poems have the lowest ({theme_stats[worst]['avg_s2']:.3f}). "
        f"Gap = {theme_stats[best]['avg_s2'] - theme_stats[worst]['avg_s2']:.3f} bits.",
        "",
        "---",
        "",
        "## 2. Home vs. Away: Does a Theme Word Surprise More In Its Home Poem?",
        "",
        "*(Positive Δ = home poems have HIGHER S₂ for this theme's keywords → 'semantic liberation')*",
        "*(Negative Δ = home poems have LOWER S₂ → 'semantic saturation': context primes GPT-2)*",
        "",
        "| Theme | n home | Avg S₂ (home) | n away | Avg S₂ (away) | **Δ** | Verdict |",
        "|-------|--------|--------------|--------|--------------|-------|---------|",
    ]

    for theme in sorted(home_away, key=lambda t: home_away[t]["delta"], reverse=True):
        h = home_away[theme]
        delta = h["delta"]
        verdict = "Liberation" if delta > 0 else "Saturation"
        lines.append(
            f"| **{theme}** | {h['n_home']} | {h['avg_s2_home']:.3f} | "
            f"{h['n_away']} | {h['avg_s2_away']:.3f} | **{delta:+.3f}** | {verdict} |"
        )

    # Synthesis
    liberation_themes = [t for t in home_away if home_away[t]["delta"] > 0]
    saturation_themes = [t for t in home_away if home_away[t]["delta"] < 0]
    lines += [
        "",
        f"**Finding 2**: {len(liberation_themes)} themes show **liberation** (home > away S₂): "
        f"{', '.join(liberation_themes) if liberation_themes else 'none'}.",
        f"{len(saturation_themes)} themes show **saturation** (home < away S₂): "
        f"{', '.join(saturation_themes) if saturation_themes else 'none'}.",
        "",
        "The *saturation* result for a theme means GPT-2 is *primed* by the poem's overall context",
        "to expect that vocabulary — the thematic keyword is **informationally cheaper** when it arrives",
        "in its expected poem-type. This is evidence that GPT-2 builds a **working semantic model**",
        "of the poem as it reads and uses it to predict subsequent vocabulary.",
        "",
        "The *liberation* result means that in a poem saturated with one theme, the specific word",
        "chosen within that theme remains unpredictable — GPT-2 knows 'a death word is coming'",
        "but not *which* death word.",
        "",
        "---",
        "",
        "## 3. Dominant Eras per Theme",
        "",
    ]

    for theme in sorted(THEMES.keys()):
        if theme not in theme_era:
            continue
        era_counts = dict(sorted(theme_era[theme].items(), key=lambda x: x[1], reverse=True)[:5])
        era_str = ", ".join(f"{e} ({n})" for e, n in era_counts.items())
        lines.append(f"- **{theme}**: {era_str}")

    lines += [
        "",
        "---",
        "",
        "## Synthesis and Next Steps",
        "",
        "The home-vs-away analysis introduces a new dimension to S₂ research: **context-conditioned",
        "thematic priming**. Prior work (e.g., `semantic_priming_persistence.md`) measured priming",
        "of individual repeated words. This experiment measures priming at the **whole-poem semantic",
        "field level** — whether the established thematic gravity of a poem makes its own vocabulary",
        "more predictable.",
        "",
        "**Suggested next steps:**",
        "1. Control for poem length and era to isolate the thematic effect from confounders.",
        "2. Extend to multi-theme poems: do poems with TWO strong themes show additive saturation?",
        "3. Test whether the saturation effect is stronger for poems with higher thematic keyword density",
        "   (more thematic words → more GPT-2 priming → lower S₂ for each additional theme word).",
    ]

    with open(FINDINGS_PATH, "w") as f:
        f.write("\n".join(lines))

    print(f"Results saved to {OUT_PATH}")
    print(f"Findings saved to {FINDINGS_PATH}")

    # Print summary to stdout
    print("\n--- THEME STATS ---")
    for theme in sorted(theme_stats, key=lambda t: theme_stats[t]["avg_s2"], reverse=True):
        s = theme_stats[theme]
        print(f"  {theme:10s}: {s['n_poems']:3d} poems, avg S2={s['avg_s2']:+.3f}, pos={s['pos_ratio']:.1%}")
    print("\n--- HOME vs AWAY ---")
    for theme in sorted(home_away, key=lambda t: home_away[t]["delta"], reverse=True):
        h = home_away[theme]
        print(f"  {theme:10s}: home={h['avg_s2_home']:+.3f} ({h['n_home']:4d}), "
              f"away={h['avg_s2_away']:+.3f} ({h['n_away']:4d}), Δ={h['delta']:+.3f}")

if __name__ == "__main__":
    main()
