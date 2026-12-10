"""
Void/Absence Vocabulary and S2 Profiles
Hypothesis: words evoking absence, silence, and nothingness have systematically
different S2 profiles than presence/fullness words, and poets use them
in characteristic ways — either as high-S2 "ruptures" or low-entropy cliches.
"""

import json
import re
from collections import defaultdict

def load_corpus():
    with open("results/corpus_results.json") as f:
        return json.load(f)

# Vocabulary groups
VOID_WORDS = {
    "nothing", "nothingness", "void", "empty", "emptiness", "silence", "silent",
    "hush", "quiet", "still", "stillness", "hollow", "blank", "dark", "darkness",
    "shadow", "absence", "absent", "nowhere", "never", "none", "no", "not",
    "without", "lacking", "gone", "vanished", "lost", "forgotten", "forgotten",
    "invisible", "unseen", "unknown", "unmoved", "unnamed", "unspoken",
    "wordless", "soundless", "breathless", "motionless", "lifeless", "endless",
    "nothing", "void", "null", "zero", "naught", "aught", "nil"
}

# Positive/presence counterparts for comparison
PRESENCE_WORDS = {
    "something", "everything", "all", "full", "fullness", "sound", "loud",
    "noise", "bright", "brightness", "light", "presence", "here", "always",
    "everywhere", "some", "any", "yes", "with", "having", "found", "seen",
    "visible", "known", "spoken", "wordful", "living", "endless", "whole",
    "being", "existence", "real", "true", "clear", "open"
}

def normalize_token(tok):
    return tok.strip().lower().lstrip("Ġ").strip(".,;:!?\"'()[]{}—-")

def analyze_vocabulary_group(corpus, word_set, label):
    matches = []
    for poem in corpus:
        meta = poem.get("metadata", {})
        author = meta.get("author", "Unknown")
        era = meta.get("era", "unknown")
        for tok in poem.get("tokens", []):
            norm = normalize_token(tok["token"])
            if norm in word_set:
                matches.append({
                    "token": tok["token"].strip(),
                    "norm": norm,
                    "s2": tok["s2"],
                    "surprisal": tok["surprisal"],
                    "entropy": tok["entropy"],
                    "rank": tok["rank"],
                    "position": tok["position"],
                    "author": author,
                    "era": era,
                    "alternatives": tok.get("alternatives", [])[:3]
                })
    return matches

def compute_stats(matches):
    if not matches:
        return {}
    s2s = [m["s2"] for m in matches]
    surprisals = [m["surprisal"] for m in matches]
    entropies = [m["entropy"] for m in matches]
    pos_ratio = sum(1 for s in s2s if s > 0) / len(s2s)
    return {
        "n": len(matches),
        "avg_s2": round(sum(s2s) / len(s2s), 4),
        "avg_surprisal": round(sum(surprisals) / len(surprisals), 4),
        "avg_entropy": round(sum(entropies) / len(entropies), 4),
        "pos_s2_ratio": round(pos_ratio, 4),
        "max_s2": round(max(s2s), 4),
        "min_s2": round(min(s2s), 4),
        "std_s2": round((sum((s - sum(s2s)/len(s2s))**2 for s in s2s)/len(s2s))**0.5, 4)
    }

def top_void_moments(matches, n=20):
    """Highest S2 void/absence token moments — where poet chose absence over model's expectation."""
    sorted_m = sorted(matches, key=lambda x: x["s2"], reverse=True)
    top = []
    for m in sorted_m[:n]:
        alts = [a["token"].strip() for a in m["alternatives"]]
        top.append({
            "token": m["token"],
            "s2": m["s2"],
            "author": m["author"],
            "era": m["era"],
            "model_predicted": alts,
            "rank": m["rank"]
        })
    return top

def by_word(matches):
    """Stats grouped by specific void/absence word."""
    by_w = defaultdict(list)
    for m in matches:
        by_w[m["norm"]].append(m["s2"])
    result = []
    for word, s2s in by_w.items():
        if len(s2s) >= 3:
            avg = sum(s2s) / len(s2s)
            pos = sum(1 for s in s2s if s > 0) / len(s2s)
            result.append({"word": word, "n": len(s2s), "avg_s2": round(avg, 3),
                           "pos_ratio": round(pos, 3)})
    return sorted(result, key=lambda x: x["avg_s2"], reverse=True)

def by_era(matches):
    """Stats grouped by era."""
    by_e = defaultdict(list)
    for m in matches:
        by_e[m["era"]].append(m["s2"])
    result = []
    for era, s2s in by_e.items():
        if len(s2s) >= 5:
            avg = sum(s2s) / len(s2s)
            result.append({"era": era, "n": len(s2s), "avg_s2": round(avg, 3)})
    return sorted(result, key=lambda x: x["avg_s2"], reverse=True)

def by_author(matches):
    """Stats grouped by author."""
    by_a = defaultdict(list)
    for m in matches:
        by_a[m["author"]].append(m["s2"])
    result = []
    for author, s2s in by_a.items():
        if len(s2s) >= 5:
            avg = sum(s2s) / len(s2s)
            result.append({"author": author, "n": len(s2s), "avg_s2": round(avg, 3)})
    return sorted(result, key=lambda x: x["avg_s2"], reverse=True)

def void_vs_presence_comparison(void_matches, presence_matches):
    """Direct comparison of void vs presence word statistics."""
    void_stats = compute_stats(void_matches)
    presence_stats = compute_stats(presence_matches)
    return {"void": void_stats, "presence": presence_stats}

def model_predicted_at_void(void_matches, top_n=20):
    """What did GPT-2 predict when poets wrote void/absence words?"""
    alt_counts = defaultdict(int)
    for m in void_matches:
        for alt in m["alternatives"]:
            norm_alt = normalize_token(alt["token"])
            alt_counts[norm_alt] += 1
    return sorted(alt_counts.items(), key=lambda x: x[1], reverse=True)[:top_n]

def main():
    corpus = load_corpus()
    print(f"Corpus: {len(corpus)} poems")

    void_matches = analyze_vocabulary_group(corpus, VOID_WORDS, "void")
    presence_matches = analyze_vocabulary_group(corpus, PRESENCE_WORDS, "presence")
    print(f"Void tokens found: {len(void_matches)}")
    print(f"Presence tokens found: {len(presence_matches)}")

    comparison = void_vs_presence_comparison(void_matches, presence_matches)
    top_void = top_void_moments(void_matches, n=25)
    word_stats = by_word(void_matches)
    era_stats = by_era(void_matches)
    author_stats = by_author(void_matches)
    model_preds = model_predicted_at_void(void_matches)

    results = {
        "comparison": comparison,
        "top_void_moments": top_void,
        "word_stats": word_stats,
        "era_stats": era_stats,
        "author_stats": author_stats,
        "model_predicted_at_void": [{"token": t, "count": c} for t, c in model_preds]
    }

    out_path = "findings/void_vocabulary_s2.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Saved to {out_path}")
    return results

if __name__ == "__main__":
    r = main()
    print("\n=== VOID vs PRESENCE STATS ===")
    for group, stats in r["comparison"].items():
        print(f"\n{group.upper()}: n={stats['n']}, avg_s2={stats['avg_s2']}, pos_ratio={stats['pos_s2_ratio']}")

    print("\n=== TOP VOID S2 MOMENTS ===")
    for m in r["top_void_moments"][:10]:
        print(f"  '{m['token']}' (s2={m['s2']:.2f}) by {m['author']} | model predicted: {m['model_predicted'][:3]}")

    print("\n=== VOID WORD S2 STATS ===")
    for w in r["word_stats"][:15]:
        print(f"  '{w['word']}': n={w['n']}, avg_s2={w['avg_s2']}, pos_ratio={w['pos_ratio']}")

    print("\n=== MODEL PREDICTED WHEN POET WROTE VOID ===")
    for tok, cnt in [(x['token'], x['count']) for x in r["model_predicted_at_void"][:15]]:
        print(f"  '{tok}': {cnt} times")
