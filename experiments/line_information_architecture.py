"""
Line-Level Information Architecture

Research question: treating the LINE (not the token) as the unit of analysis,
what is the distribution of information load across lines? Is there line-level
S₂ momentum — does a high-load line predict the next line's load? What structural
features characterize heavy vs light lines?

This is distinct from line_number_profile.py, which only looks at the FIRST token
of each line. Here we sum S₂ across all non-artifact tokens in the line.
"""

import json
import os
import math
from collections import defaultdict

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")


def load_corpus():
    path = os.path.join(RESULTS_DIR, "corpus_results.json")
    with open(path) as f:
        return json.load(f)


def split_into_lines(tokens):
    """Split token list into lines using '\n' tokens as delimiters.
    Returns list of lines, each line is a list of token dicts.
    Excludes pure newline tokens from each line.
    """
    lines = []
    current_line = []
    for tok in tokens:
        if tok["token"] == "\n" or tok["token"] == "\r\n":
            if current_line:
                lines.append(current_line)
            current_line = []
        else:
            current_line.append(tok)
    if current_line:
        lines.append(current_line)
    return lines


def line_s2_load(line_tokens, artifact_threshold=0.9):
    """Compute mean artifact-free S₂ for a line."""
    clean = [t for t in line_tokens if t["p_newline"] < artifact_threshold]
    if not clean:
        return None
    return sum(t["s2"] for t in clean) / len(clean)


def line_total_s2(line_tokens, artifact_threshold=0.9):
    """Compute total (sum) artifact-free S₂ for a line."""
    clean = [t for t in line_tokens if t["p_newline"] < artifact_threshold]
    if not clean:
        return None
    return sum(t["s2"] for t in clean)


def classify_line_tokens(line_tokens):
    """Return (n_tokens, n_content, n_function, n_punct) for a line."""
    punct = set(".,;:!?-—\"'()")
    n_tokens = len(line_tokens)
    n_content = 0
    n_function = 0
    n_punct = 0
    function_words = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "shall", "can", "not", "no", "it", "its",
        "i", "he", "she", "they", "we", "you", "my", "his", "her", "their",
        "our", "your", "this", "that", "which", "who", "what", "as", "if",
        "so", "then", "when", "where", "while", "though", "although",
    }
    for t in line_tokens:
        word = t["token"].strip().lower().strip(".,;:!?-—\"'()")
        if any(c in punct for c in t["token"].strip()):
            n_punct += 1
        elif word in function_words:
            n_function += 1
        else:
            n_content += 1
    return n_tokens, n_content, n_function, n_punct


def run():
    corpus = load_corpus()

    # Collect per-poem line data
    # Only use English poems with ≥4 lines of real content
    all_line_loads = []          # mean S₂ per clean line
    transition_counts = defaultdict(int)   # (high/low → high/low)
    era_line_data = defaultdict(list)      # era → [mean S₂ per line]
    heavy_lines = []             # top 5% by mean S₂
    light_lines = []             # bottom 5% by mean S₂

    per_poem_sequences = []  # for Markov analysis

    n_poems_used = 0
    for poem in corpus:
        era = poem["metadata"].get("era", "unknown")
        lang = poem["metadata"].get("language", "en")
        if lang not in ("en", "", None):
            continue

        lines = split_into_lines(poem["tokens"])
        # Require at least 4 non-trivial lines
        line_loads = []
        line_meta = []
        for line in lines:
            load = line_s2_load(line)
            if load is None:
                continue
            n_tok, n_cont, n_func, n_punc = classify_line_tokens(line)
            if n_tok < 2:  # skip very short lines (single token)
                continue
            line_loads.append(load)
            line_meta.append({
                "load": load,
                "n_tokens": n_tok,
                "n_content": n_cont,
                "n_function": n_func,
                "n_punct": n_punc,
                "text": " ".join(t["token"] for t in line).strip(),
                "title": poem["metadata"].get("title", ""),
                "author": poem["metadata"].get("author", ""),
                "era": era,
            })

        if len(line_loads) < 4:
            continue

        n_poems_used += 1
        all_line_loads.extend(line_loads)
        per_poem_sequences.append(line_loads)
        for load_meta in line_meta:
            era_line_data[era].append(load_meta["load"])

        # Collect heavy/light lines
        for lm in line_meta:
            heavy_lines.append(lm)
            light_lines.append(lm)

    # --- Global distribution stats ---
    all_sorted = sorted(all_line_loads)
    n_total = len(all_sorted)
    p5 = all_sorted[int(n_total * 0.05)]
    p25 = all_sorted[int(n_total * 0.25)]
    p50 = all_sorted[int(n_total * 0.50)]
    p75 = all_sorted[int(n_total * 0.75)]
    p95 = all_sorted[int(n_total * 0.95)]
    mean = sum(all_sorted) / n_total
    variance = sum((x - mean) ** 2 for x in all_sorted) / n_total
    std = math.sqrt(variance)

    dist_stats = {
        "n_lines": n_total,
        "n_poems": n_poems_used,
        "mean": round(mean, 3),
        "std": round(std, 3),
        "p5": round(p5, 3),
        "p25": round(p25, 3),
        "p50": round(p50, 3),
        "p75": round(p75, 3),
        "p95": round(p95, 3),
    }

    # --- Line-level S₂ Markov transitions ---
    # High = above median for the poem, Low = below median
    hh = hl = lh = ll = 0
    for seq in per_poem_sequences:
        med = sorted(seq)[len(seq) // 2]
        for i in range(len(seq) - 1):
            is_high_i = seq[i] > med
            is_high_j = seq[i + 1] > med
            if is_high_i and is_high_j:
                hh += 1
            elif is_high_i and not is_high_j:
                hl += 1
            elif not is_high_i and is_high_j:
                lh += 1
            else:
                ll += 1

    total_trans = hh + hl + lh + ll
    transitions = {
        "HH": round(hh / (hh + hl) * 100, 1) if (hh + hl) > 0 else 0,
        "HL": round(hl / (hh + hl) * 100, 1) if (hh + hl) > 0 else 0,
        "LH": round(lh / (lh + ll) * 100, 1) if (lh + ll) > 0 else 0,
        "LL": round(ll / (lh + ll) * 100, 1) if (lh + ll) > 0 else 0,
        "n_transitions": total_trans,
    }

    # --- Era comparison ---
    era_summary = {}
    for era, loads in sorted(era_line_data.items(), key=lambda x: -sum(x[1]) / max(len(x[1]), 1)):
        if len(loads) < 10:
            continue
        m = sum(loads) / len(loads)
        v = sum((x - m) ** 2 for x in loads) / len(loads)
        era_summary[era] = {
            "n": len(loads),
            "mean": round(m, 3),
            "std": round(math.sqrt(v), 3),
            "pct_positive": round(sum(1 for x in loads if x > 0) / len(loads) * 100, 1),
        }

    # --- Heavy vs light lines ---
    threshold = int(n_total * 0.05)
    heavy_lines_sorted = sorted(heavy_lines, key=lambda x: -x["load"])[:threshold]
    light_lines_sorted = sorted(light_lines, key=lambda x: x["load"])[:threshold]

    # Characterize heavy lines
    heavy_content_ratio = sum(
        l["n_content"] / max(l["n_tokens"], 1) for l in heavy_lines_sorted
    ) / max(len(heavy_lines_sorted), 1)
    light_content_ratio = sum(
        l["n_content"] / max(l["n_tokens"], 1) for l in light_lines_sorted
    ) / max(len(light_lines_sorted), 1)

    heavy_avg_len = sum(l["n_tokens"] for l in heavy_lines_sorted) / max(len(heavy_lines_sorted), 1)
    light_avg_len = sum(l["n_tokens"] for l in light_lines_sorted) / max(len(light_lines_sorted), 1)

    # Sample heavy and light lines
    sample_heavy = [
        {"load": round(l["load"], 2), "text": l["text"][:80], "author": l["author"], "era": l["era"]}
        for l in heavy_lines_sorted[:20]
    ]
    sample_light = [
        {"load": round(l["load"], 2), "text": l["text"][:80], "author": l["author"], "era": l["era"]}
        for l in light_lines_sorted[:20]
    ]

    # --- Within-poem position: normalized line position ---
    position_buckets = defaultdict(list)  # bucket_index -> [loads]
    n_buckets = 5  # quintiles: opening, early, middle, late, closing
    for seq in per_poem_sequences:
        n = len(seq)
        for i, load in enumerate(seq):
            bucket = min(int(i / n * n_buckets), n_buckets - 1)
            position_buckets[bucket].append(load)

    position_profile = []
    labels = ["opening (0-20%)", "early (20-40%)", "middle (40-60%)", "late (60-80%)", "closing (80-100%)"]
    for b in range(n_buckets):
        loads = position_buckets[b]
        if loads:
            m = sum(loads) / len(loads)
            position_profile.append({
                "position": labels[b],
                "n": len(loads),
                "mean_s2": round(m, 3),
                "pct_positive": round(sum(1 for x in loads if x > 0) / len(loads) * 100, 1),
            })

    results = {
        "distribution": dist_stats,
        "markov_transitions": transitions,
        "era_summary": era_summary,
        "position_profile": position_profile,
        "heavy_lines": {
            "avg_content_ratio": round(heavy_content_ratio, 3),
            "avg_line_length": round(heavy_avg_len, 1),
            "sample": sample_heavy,
        },
        "light_lines": {
            "avg_content_ratio": round(light_content_ratio, 3),
            "avg_line_length": round(light_avg_len, 1),
            "sample": sample_light,
        },
    }

    out_path = os.path.join(RESULTS_DIR, "line_information_architecture.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Saved to {out_path}")
    return results


if __name__ == "__main__":
    r = run()
    print("Distribution:", r["distribution"])
    print("Markov:", r["markov_transitions"])
