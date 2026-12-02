"""
Nominal vs. Verbal Poetry: Does noun-to-verb ratio predict S2 profiles?

Imagist theory explicitly privileged the noun (concrete image) over abstract
verbal structures. Black Mountain / Projectivist poetics favored process and
movement (verbs). Does this theoretical distinction manifest in GPT-2 S2?

For each poem:
1. POS-tag the text using NLTK
2. Compute N/V ratio = count(nouns) / max(count(verbs), 1)
3. Compute S2 statistics (mean, std, spike rate)
4. Correlate N/V ratio with S2 stats
5. Compare across eras and by poet
"""

import json
import os
import re
import sys
import statistics
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Use proxy-allowed NLTK
os.environ["NLTK_ALLOW_PROXIED_URLOPEN"] = "1"
import nltk

try:
    nltk.data.find("taggers/averaged_perceptron_tagger_eng")
except LookupError:
    nltk.download("averaged_perceptron_tagger_eng", quiet=True)
try:
    nltk.data.find("tokenizers/punkt_tab")
except LookupError:
    nltk.download("punkt_tab", quiet=True)

from nltk import word_tokenize, pos_tag

# Penn Treebank POS tag prefixes for nouns and verbs
NOUN_PREFIXES = ("NN",)   # NN, NNS, NNP, NNPS
VERB_PREFIXES = ("VB",)   # VB, VBD, VBG, VBN, VBP, VBZ

def get_noun_verb_counts(text):
    """Return (nouns, verbs, total_words) for a text."""
    tokens = word_tokenize(text.lower())
    tags = pos_tag(tokens)
    nouns = sum(1 for _, tag in tags if tag.startswith("NN"))
    verbs = sum(1 for _, tag in tags if tag.startswith("VB"))
    return nouns, verbs, len(tokens)

def get_pos_s2_breakdown(text, s2_tokens):
    """
    For each clean token in s2_tokens, attempt to POS-tag it and
    return lists of S2 values grouped by noun / verb / other.
    """
    tokens = word_tokenize(text.lower())
    tags = pos_tag(tokens)
    # Build a lookup: normalized word -> list of POS tags (can appear multiple times)
    word_pos_map = defaultdict(list)
    for word, tag in tags:
        clean = re.sub(r"[^\w]", "", word).strip()
        if clean:
            word_pos_map[clean].append(tag)

    pos_s2 = {"noun": [], "verb": [], "other": []}

    for tok in s2_tokens:
        s2 = tok.get("s2")
        if s2 is None:
            continue
        p_newline = tok.get("p_newline", 0) or 0
        if p_newline > 0.9:
            continue
        raw = tok.get("token", "")
        clean = re.sub(r"[^\w]", "", raw.strip().lower())
        if not clean:
            continue

        pos_list = word_pos_map.get(clean, [])
        if pos_list:
            tag = pos_list[0]  # take first occurrence's tag
            if tag.startswith("NN"):
                pos_s2["noun"].append(s2)
            elif tag.startswith("VB"):
                pos_s2["verb"].append(s2)
            else:
                pos_s2["other"].append(s2)
        else:
            pos_s2["other"].append(s2)

    return pos_s2


# Load corpus results
with open("results/corpus_results.json") as f:
    data = json.load(f)

# Load original poem texts for POS tagging
from corpus.poems import POEMS
poem_texts = {(p["title"], p["author"]): p["text"] for p in POEMS}

results = []
era_data = defaultdict(list)

for poem_idx, poem in enumerate(data):
    meta = poem.get("metadata", {})
    lang = meta.get("language", "en")
    if lang != "en":
        continue

    era = meta.get("era", "unknown")
    author = meta.get("author", "unknown")
    title = meta.get("title", "unknown")

    text_key = (title, author)
    text = poem_texts.get(text_key, "")
    if not text or len(text.strip()) < 20:
        continue

    tokens = poem.get("tokens", [])
    # Collect clean S2 values
    s2_vals = [
        t["s2"] for t in tokens
        if t.get("s2") is not None
        and (t.get("p_newline", 0) or 0) < 0.9
        and t.get("token", "").strip()
    ]
    if len(s2_vals) < 15:
        continue

    # Compute N/V ratio from full poem text
    n, v, total = get_noun_verb_counts(text)
    if total == 0:
        continue
    nv_ratio = n / max(v, 1)
    noun_pct = n / max(total, 1)
    verb_pct = v / max(total, 1)

    # S2 stats
    mean_s2 = statistics.mean(s2_vals)
    std_s2 = statistics.stdev(s2_vals) if len(s2_vals) > 1 else 0
    spike_rate = sum(1 for x in s2_vals if x >= 3.0) / len(s2_vals)
    neg_rate = sum(1 for x in s2_vals if x <= -2.0) / len(s2_vals)

    # Per-POS S2 breakdown
    pos_s2 = get_pos_s2_breakdown(text, tokens)

    result = {
        "title": title,
        "author": author,
        "era": era,
        "nv_ratio": round(nv_ratio, 3),
        "noun_pct": round(noun_pct, 3),
        "verb_pct": round(verb_pct, 3),
        "noun_count": n,
        "verb_count": v,
        "total_words": total,
        "mean_s2": round(mean_s2, 3),
        "std_s2": round(std_s2, 3),
        "spike_rate": round(spike_rate, 4),
        "neg_rate": round(neg_rate, 4),
        "noun_mean_s2": round(statistics.mean(pos_s2["noun"]), 3) if pos_s2["noun"] else None,
        "verb_mean_s2": round(statistics.mean(pos_s2["verb"]), 3) if pos_s2["verb"] else None,
        "other_mean_s2": round(statistics.mean(pos_s2["other"]), 3) if pos_s2["other"] else None,
        "n_tokens": len(s2_vals),
    }
    results.append(result)
    era_data[era].append(result)

print(f"Analyzed {len(results)} English poems")

# --- Per-era aggregates ---
era_summary = {}
for era, poems in era_data.items():
    if len(poems) < 3:
        continue
    nv_ratios = [p["nv_ratio"] for p in poems]
    mean_s2s = [p["mean_s2"] for p in poems]
    spike_rates = [p["spike_rate"] for p in poems]
    noun_s2s = [p["noun_mean_s2"] for p in poems if p["noun_mean_s2"] is not None]
    verb_s2s = [p["verb_mean_s2"] for p in poems if p["verb_mean_s2"] is not None]
    era_summary[era] = {
        "n": len(poems),
        "mean_nv_ratio": round(statistics.mean(nv_ratios), 3),
        "mean_s2": round(statistics.mean(mean_s2s), 3),
        "mean_spike_rate": round(statistics.mean(spike_rates), 4),
        "noun_mean_s2": round(statistics.mean(noun_s2s), 3) if noun_s2s else None,
        "verb_mean_s2": round(statistics.mean(verb_s2s), 3) if verb_s2s else None,
        "nv_noun_s2_gap": None,
    }
    if era_summary[era]["noun_mean_s2"] and era_summary[era]["verb_mean_s2"]:
        era_summary[era]["nv_noun_s2_gap"] = round(
            era_summary[era]["noun_mean_s2"] - era_summary[era]["verb_mean_s2"], 3
        )

# --- Overall stats ---
all_nv = [p["nv_ratio"] for p in results]
all_s2 = [p["mean_s2"] for p in results]

# Bin poems by N/V ratio quartiles and compute mean S2 per bin
sorted_by_nv = sorted(results, key=lambda x: x["nv_ratio"])
n = len(sorted_by_nv)
q1_poems = sorted_by_nv[:n//4]
q2_poems = sorted_by_nv[n//4:n//2]
q3_poems = sorted_by_nv[n//2:3*n//4]
q4_poems = sorted_by_nv[3*n//4:]

quartile_stats = []
for label, poems in [("Q1 (noun-poorest)", q1_poems), ("Q2", q2_poems),
                     ("Q3", q3_poems), ("Q4 (noun-richest)", q4_poems)]:
    q_nv = [p["nv_ratio"] for p in poems]
    q_s2 = [p["mean_s2"] for p in poems]
    q_spike = [p["spike_rate"] for p in poems]
    q_noun_s2 = [p["noun_mean_s2"] for p in poems if p["noun_mean_s2"] is not None]
    q_verb_s2 = [p["verb_mean_s2"] for p in poems if p["verb_mean_s2"] is not None]
    quartile_stats.append({
        "label": label,
        "n": len(poems),
        "mean_nv_ratio": round(statistics.mean(q_nv), 3),
        "mean_s2": round(statistics.mean(q_s2), 3),
        "mean_spike_rate": round(statistics.mean(q_spike), 4),
        "noun_mean_s2": round(statistics.mean(q_noun_s2), 3) if q_noun_s2 else None,
        "verb_mean_s2": round(statistics.mean(q_verb_s2), 3) if q_verb_s2 else None,
    })

# --- Per-poet averages ---
poet_data = defaultdict(list)
for p in results:
    poet_data[p["author"]].append(p)

poet_summary = {}
for author, poems in poet_data.items():
    if len(poems) < 2:
        continue
    poet_summary[author] = {
        "n": len(poems),
        "mean_nv_ratio": round(statistics.mean([p["nv_ratio"] for p in poems]), 3),
        "mean_s2": round(statistics.mean([p["mean_s2"] for p in poems]), 3),
        "mean_spike_rate": round(statistics.mean([p["spike_rate"] for p in poems]), 4),
        "noun_mean_s2": round(statistics.mean([p["noun_mean_s2"] for p in poems
                                               if p["noun_mean_s2"] is not None]), 3)
                        if any(p["noun_mean_s2"] for p in poems) else None,
        "verb_mean_s2": round(statistics.mean([p["verb_mean_s2"] for p in poems
                                               if p["verb_mean_s2"] is not None]), 3)
                        if any(p["verb_mean_s2"] for p in poems) else None,
    }

# Save results
output = {
    "poems": results,
    "era_summary": era_summary,
    "quartile_stats": quartile_stats,
    "poet_summary": poet_summary,
    "corpus_stats": {
        "n_poems": len(results),
        "mean_nv_ratio": round(statistics.mean(all_nv), 3),
        "median_nv_ratio": round(sorted(all_nv)[len(all_nv)//2], 3),
        "min_nv_ratio": round(min(all_nv), 3),
        "max_nv_ratio": round(max(all_nv), 3),
    }
}

with open("results/nominal_verbal_ratio.json", "w") as f:
    json.dump(output, f, indent=2)

print(f"Corpus N/V ratio: mean={output['corpus_stats']['mean_nv_ratio']}, "
      f"median={output['corpus_stats']['median_nv_ratio']}")
print("\nQuartile breakdown:")
for q in quartile_stats:
    print(f"  {q['label']:25s}: N/V={q['mean_nv_ratio']:.2f}, "
          f"mean_S2={q['mean_s2']:+.3f}, spike_rate={q['mean_spike_rate']:.3f}, "
          f"noun_S2={q['noun_mean_s2']}, verb_S2={q['verb_mean_s2']}")

print("\nTop 10 most noun-heavy eras:")
sorted_eras = sorted(era_summary.items(), key=lambda x: x[1]["mean_nv_ratio"], reverse=True)
for era, stats in sorted_eras[:10]:
    print(f"  {era:30s}: N/V={stats['mean_nv_ratio']:.2f}, "
          f"mean_S2={stats['mean_s2']:+.3f}, noun_S2={stats['noun_mean_s2']}, "
          f"verb_S2={stats['verb_mean_s2']}, gap={stats['nv_noun_s2_gap']}")

print("\nTop 10 most verb-heavy eras:")
for era, stats in sorted_eras[-10:]:
    print(f"  {era:30s}: N/V={stats['mean_nv_ratio']:.2f}, "
          f"mean_S2={stats['mean_s2']:+.3f}, noun_S2={stats['noun_mean_s2']}, "
          f"verb_S2={stats['verb_mean_s2']}, gap={stats['nv_noun_s2_gap']}")

print("\nSaved to results/nominal_verbal_ratio.json")
