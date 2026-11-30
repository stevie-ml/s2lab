"""
Rhyme Anticipation: Does GPT-2 show a distinctive entropy signature BEFORE a rhyming word?

Hypothesis: At positions immediately preceding a rhyme slot, GPT-2's entropy is LOWER
than before non-rhyming line endings. This would mean the model "senses" phonological
constraint narrowing the prediction space — a form of phonological priming.

Method:
1. For each English poem, identify rhyming line pairs (3-char suffix matching)
2. Extract the last N tokens of each line (before the final content word)
3. Compare entropy profiles at positions -4, -3, -2, -1, 0 (rhyme word) across
   rhyming vs. non-rhyming lines
4. Test whether entropy drops more steeply approaching rhyme slots

If GPT-2 shows lower entropy pre-rhyme, it has learned (from training data)
to anticipate rhyme-constrained vocabulary — the phonological constraint
propagates backwards through context.
"""

import json
import re
from collections import defaultdict

def load_corpus(path="results/corpus_results.json"):
    with open(path) as f:
        return json.load(f)

def get_rhyme_suffix(word, n=3):
    """Return last n chars of a word (lowercase) for rhyme detection."""
    word = re.sub(r"[^\w]", "", word.lower())
    if len(word) >= n:
        return word[-n:]
    return word

def detect_rhymes(lines, window=4, min_suffix=3):
    """
    For each line, check if its final content word rhymes with any line
    within `window` lines. Returns set of line indices that are rhyming.
    """
    # Extract final content word per line
    line_endings = []
    for line in lines:
        words = line.strip().split()
        # Find last alphabetic word
        content_words = [w for w in words if re.search(r'[a-zA-Z]', w)]
        if content_words:
            line_endings.append(get_rhyme_suffix(content_words[-1], min_suffix))
        else:
            line_endings.append(None)

    rhyming_lines = set()
    for i, suffix_i in enumerate(line_endings):
        if suffix_i is None or len(suffix_i) < 2:
            continue
        for j in range(max(0, i - window), min(len(line_endings), i + window + 1)):
            if i == j:
                continue
            suffix_j = line_endings[j]
            if suffix_j and suffix_j == suffix_i:
                rhyming_lines.add(i)
                rhyming_lines.add(j)
                break

    return rhyming_lines

def analyze_poem_rhyme_anticipation(poem, max_lookback=5):
    """
    For a single poem, return per-position entropy data for:
    - rhyming lines (last max_lookback tokens before final content word)
    - non-rhyming lines (same)

    Returns lists of (position_from_end, entropy, is_rhyming) tuples.
    """
    metadata = poem.get("metadata", {})
    if metadata.get("language", "en") != "en":
        return []
    if metadata.get("era") in ["control", "cliche_test"]:
        return []

    tokens = poem.get("tokens", [])
    if len(tokens) < 10:
        return []

    # Reconstruct poem text to split into lines
    # Use newline tokens (p_newline >= 0.9) as line boundaries
    lines_token_indices = []
    current_line = []
    for i, tok in enumerate(tokens):
        if tok.get("p_newline", 0) >= 0.9:
            if current_line:
                lines_token_indices.append(current_line)
            current_line = []
        else:
            current_line.append(i)
    if current_line:
        lines_token_indices.append(current_line)

    if len(lines_token_indices) < 4:
        return []

    # Build text lines for rhyme detection
    text_lines = []
    for line_idxs in lines_token_indices:
        line_text = " ".join(tokens[i]["token"].strip() for i in line_idxs)
        text_lines.append(line_text)

    rhyming_set = detect_rhymes(text_lines, window=4, min_suffix=3)

    results = []
    for line_num, line_idxs in enumerate(lines_token_indices):
        if len(line_idxs) < 2:
            continue
        is_rhyming = (line_num in rhyming_set)

        # We want positions -max_lookback to 0 (where 0 = last token of line)
        # filter out newline-artifact tokens: only consider p_newline < 0.9
        clean_idxs = [i for i in line_idxs if tokens[i].get("p_newline", 0) < 0.9]
        if len(clean_idxs) < 2:
            continue

        # For each of the last min(max_lookback, len) positions
        n_take = min(max_lookback, len(clean_idxs))
        for offset in range(n_take):
            # offset 0 = last token, offset 1 = second-to-last, etc.
            token_idx = clean_idxs[-(offset + 1)]
            tok = tokens[token_idx]
            entropy = tok.get("entropy", None)
            surprisal = tok.get("surprisal", None)
            s2 = tok.get("s2", None)
            if entropy is None:
                continue
            results.append({
                "position": -offset,  # 0 = final token, -1 = penultimate, etc.
                "entropy": entropy,
                "surprisal": surprisal,
                "s2": s2,
                "is_rhyming": is_rhyming,
                "era": metadata.get("era", "unknown"),
                "author": metadata.get("author", "unknown"),
                "token": tok.get("token", ""),
            })

    return results

def main():
    corpus = load_corpus()

    all_results = []
    poems_analyzed = 0
    rhyming_poems = 0

    for poem in corpus:
        results = analyze_poem_rhyme_anticipation(poem, max_lookback=5)
        all_results.extend(results)
        if results:
            poems_analyzed += 1
            if any(r["is_rhyming"] for r in results):
                rhyming_poems += 1

    print(f"Poems analyzed: {poems_analyzed}")
    print(f"Poems with rhyming lines: {rhyming_poems}")
    print(f"Total data points: {len(all_results)}")

    # Aggregate by (position, is_rhyming)
    from collections import defaultdict
    import statistics

    pos_rhyme_data = defaultdict(lambda: {"entropy": [], "surprisal": [], "s2": []})

    for r in all_results:
        key = (r["position"], r["is_rhyming"])
        pos_rhyme_data[key]["entropy"].append(r["entropy"])
        pos_rhyme_data[key]["surprisal"].append(r["surprisal"])
        if r["s2"] is not None:
            pos_rhyme_data[key]["s2"].append(r["s2"])

    print("\n=== Entropy Profile: Approaching Line Ending ===")
    print("Position | Rhyming | N | Avg Entropy | Avg Surprisal | Avg S2")
    print("-" * 70)

    table_data = {}
    for pos in range(0, -6, -1):
        for is_rhyming in [True, False]:
            key = (pos, is_rhyming)
            if key not in pos_rhyme_data:
                continue
            entropies = pos_rhyme_data[key]["entropy"]
            surprisals = pos_rhyme_data[key]["surprisal"]
            s2s = pos_rhyme_data[key]["s2"]
            if not entropies:
                continue
            avg_e = sum(entropies) / len(entropies)
            avg_s = sum(surprisals) / len(surprisals) if surprisals else 0
            avg_s2 = sum(s2s) / len(s2s) if s2s else 0
            table_data[(pos, is_rhyming)] = {
                "n": len(entropies),
                "avg_entropy": avg_e,
                "avg_surprisal": avg_s,
                "avg_s2": avg_s2,
            }
            rtype = "RHYME" if is_rhyming else "FREE "
            print(f"  {pos:3d}  | {rtype} | {len(entropies):5d} | {avg_e:9.3f}   | {avg_s:11.3f}   | {avg_s2:.3f}")

    # Compute delta (rhyme - free) at each position
    print("\n=== Delta (Rhyme - Free) at Each Position ===")
    print("Position | ΔEntropy (rhyme-free) | ΔSurprisal | ΔS2")
    print("-" * 60)
    for pos in range(0, -6, -1):
        r_key = (pos, True)
        f_key = (pos, False)
        if r_key in table_data and f_key in table_data:
            d_e = table_data[r_key]["avg_entropy"] - table_data[f_key]["avg_entropy"]
            d_s = table_data[r_key]["avg_surprisal"] - table_data[f_key]["avg_surprisal"]
            d_s2 = table_data[r_key]["avg_s2"] - table_data[f_key]["avg_s2"]
            print(f"  {pos:3d}  | {d_e:+.3f}                | {d_s:+.3f}      | {d_s2:+.3f}")

    # Era breakdown: which eras show strongest rhyme-anticipation signal?
    print("\n=== Era-Level Analysis: Rhyme Anticipation Signal (position=0) ===")
    era_data = defaultdict(lambda: {"rhyme_entropy": [], "free_entropy": []})
    for r in all_results:
        if r["position"] == 0:  # final position only
            era = r["era"]
            if r["is_rhyming"]:
                era_data[era]["rhyme_entropy"].append(r["entropy"])
            else:
                era_data[era]["free_entropy"].append(r["entropy"])

    print("Era | N_rhyme | N_free | Rhyme_AvgH | Free_AvgH | Delta")
    print("-" * 70)
    era_results = []
    for era, edata in era_data.items():
        if len(edata["rhyme_entropy"]) >= 10 and len(edata["free_entropy"]) >= 10:
            avg_r = sum(edata["rhyme_entropy"]) / len(edata["rhyme_entropy"])
            avg_f = sum(edata["free_entropy"]) / len(edata["free_entropy"])
            era_results.append((era, len(edata["rhyme_entropy"]), len(edata["free_entropy"]), avg_r, avg_f, avg_r - avg_f))

    era_results.sort(key=lambda x: x[5])  # sort by delta
    for row in era_results:
        era, nr, nf, avg_r, avg_f, delta = row
        print(f"{era:25s} | {nr:5d} | {nf:5d} | {avg_r:8.3f}   | {avg_f:8.3f}  | {delta:+.3f}")

    # Save results
    output = {
        "poems_analyzed": poems_analyzed,
        "rhyming_poems": rhyming_poems,
        "total_tokens": len(all_results),
        "position_profiles": {
            f"pos_{pos}_{'rhyme' if is_rhyme else 'free'}": table_data[(pos, is_rhyme)]
            for (pos, is_rhyme) in table_data
        },
        "era_results": [
            {"era": r[0], "n_rhyme": r[1], "n_free": r[2],
             "rhyme_avg_entropy": r[3], "free_avg_entropy": r[4], "delta": r[5]}
            for r in era_results
        ],
    }
    with open("results/rhyme_anticipation.json", "w") as f:
        json.dump(output, f, indent=2)
    print("\nResults saved to results/rhyme_anticipation.json")

if __name__ == "__main__":
    main()
