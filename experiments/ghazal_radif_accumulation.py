"""
Ghazal Radif Accumulation: Progressive Entropy Reduction at the Refrain

Hypothesis: In a ghazal, the radif (the word or phrase repeated at the end of
the second line of every couplet) creates a progressive entropy well. As the
poem unfolds, GPT-2 contextually learns to expect the radif, so entropy at the
radif token(s) should decrease monotonically across occurrences.

Simultaneously, the token immediately BEFORE the radif (the "pivot word") may
maintain or increase its S2: each couplet approaches the radif from a new
semantic direction, so the pivot must bridge an unexpected semantic gap.

We call this the "radif trap": the form guarantees the landing but leaves the
approach open. The poet's craft is in managing that approach.

Ghazals tested (all from corpus era='ghazal'):
  - Heather McHugh "Ghazal of the Better-Unbegun" (radif: "fire")
  - Synthetic Ghazal of Night (radif: "night")
  - Agha Shahid Ali "Even the Rain" (radif: "even the rain", era=postcolonial)
  - Research Ghazal of Return     (radif: "home")
  - Research Ghazal of the Dark   (radif: "the dark")
  - Research Ghazal of Enough     (radif: "enough")
  - Research Ghazal of the Name   (radif: "my name")
  - Research Ghazal of the Rain   (radif: "rain")

Artifact filter: p(newline) >= 0.9 tokens excluded throughout.
"""

import json
import math
import statistics
from collections import defaultdict

CORPUS_PATH = "results/corpus_results.json"
P_NEWLINE_THRESHOLD = 0.9


def load_corpus():
    with open(CORPUS_PATH) as f:
        return json.load(f)


# Manually specify radifs (the token sequence we look for at end of each second
# couplet line). We use stripped token text, case-insensitive matching.
GHAZAL_RADIFS = {
    "Ghazal of the Better-Unbegun": ["fire"],
    "Synthetic Ghazal of Night (α inheritance test)": ["night"],
    "Even the Rain": ["even", "the", "rain"],
    "Ghazal of Return": ["home"],
    "Ghazal of the Dark": ["the", "dark"],
    "Ghazal of Enough": ["enough"],
    "Ghazal of the Name": ["my", "name"],
    "Ghazal of the Rain": ["rain"],
}


def find_radif_occurrences(tokens, radif_tokens):
    """
    Find all positions where the radif (token sequence) appears just before
    a newline or end of text. Returns list of occurrences, each being a dict
    with the radif tokens' data and the pivot (token just before the radif).

    We search for radif as a sequence of tokens whose stripped, lowercased text
    matches radif_tokens, followed shortly by a newline token.
    """
    r_len = len(radif_tokens)
    occurrences = []

    for i in range(len(tokens) - r_len):
        # Check if this position matches the radif token sequence
        window = [tokens[i + j]["token"].strip().lower().lstrip("Ġ") for j in range(r_len)]
        if window == radif_tokens:
            # Check that a newline follows within 2 tokens
            following = [tokens[i + r_len + k] for k in range(min(3, len(tokens) - i - r_len))]
            has_newline = any(t.get("p_newline", 0) >= P_NEWLINE_THRESHOLD for t in following)
            is_at_end = (i + r_len >= len(tokens))

            if has_newline or is_at_end:
                # Gather radif token data (excluding newline artifacts)
                radif_slice = [tokens[i + j] for j in range(r_len)
                               if tokens[i + j].get("p_newline", 0) < P_NEWLINE_THRESHOLD]
                if not radif_slice:
                    continue

                # Pivot: the clean token just before the radif
                pivot = None
                for back in range(1, 6):
                    if i - back >= 0:
                        t = tokens[i - back]
                        if t.get("p_newline", 0) < P_NEWLINE_THRESHOLD:
                            pivot = t
                            break

                avg_radif_entropy = statistics.mean(t["entropy"] for t in radif_slice)
                avg_radif_s2 = statistics.mean(t["s2"] for t in radif_slice)

                occurrences.append({
                    "occurrence_num": len(occurrences) + 1,
                    "position": i,
                    "radif_entropy": avg_radif_entropy,
                    "radif_s2": avg_radif_s2,
                    "first_radif_token_entropy": radif_slice[0]["entropy"],
                    "first_radif_token_s2": radif_slice[0]["s2"],
                    "pivot_token": pivot["token"].strip() if pivot else "",
                    "pivot_entropy": pivot["entropy"] if pivot else None,
                    "pivot_s2": pivot["s2"] if pivot else None,
                })

    return occurrences


def compute_monotonicity_score(values):
    """Return fraction of consecutive pairs that are decreasing (entropy) or
    increasing (s2 becoming more negative = decreasing is 'more conformist')."""
    if len(values) < 2:
        return None
    pairs = [(values[i], values[i + 1]) for i in range(len(values) - 1)]
    decreasing = sum(1 for a, b in pairs if b < a)
    return decreasing / len(pairs)


def spearman_rho(xs, ys):
    """Simple Spearman correlation between occurrence number and values."""
    n = len(xs)
    if n < 3:
        return None

    def ranks(arr):
        sorted_idx = sorted(range(n), key=lambda i: arr[i])
        r = [0] * n
        for rank, idx in enumerate(sorted_idx, 1):
            r[idx] = rank
        return r

    rx = ranks(xs)
    ry = ranks(ys)
    d2 = sum((rx[i] - ry[i]) ** 2 for i in range(n))
    return 1 - 6 * d2 / (n * (n * n - 1))


def analyze_ghazal(poem_data):
    """Full analysis of one ghazal poem."""
    title = poem_data["metadata"]["title"]
    tokens = poem_data.get("tokens", [])

    radif_tokens = GHAZAL_RADIFS.get(title)
    if radif_tokens is None:
        return None

    occurrences = find_radif_occurrences(tokens, radif_tokens)
    if len(occurrences) < 3:
        return {"title": title, "error": f"only {len(occurrences)} occurrences found", "occurrences": occurrences}

    occ_nums = [o["occurrence_num"] for o in occurrences]
    entropies = [o["radif_entropy"] for o in occurrences]
    s2s = [o["radif_s2"] for o in occurrences]
    pivot_s2s = [o["pivot_s2"] for o in occurrences if o["pivot_s2"] is not None]
    pivot_entropies = [o["pivot_entropy"] for o in occurrences if o["pivot_entropy"] is not None]

    entropy_mono = compute_monotonicity_score(entropies)
    s2_mono = compute_monotonicity_score(s2s)

    entropy_rho = spearman_rho(occ_nums, entropies)
    s2_rho = spearman_rho(occ_nums, s2s)

    # Entropy drop: first vs last occurrence
    entropy_drop = entropies[0] - entropies[-1]
    entropy_drop_pct = entropy_drop / entropies[0] * 100 if entropies[0] > 0 else 0

    return {
        "title": title,
        "radif": " ".join(radif_tokens),
        "n_occurrences": len(occurrences),
        "first_entropy": entropies[0],
        "last_entropy": entropies[-1],
        "entropy_drop": entropy_drop,
        "entropy_drop_pct": entropy_drop_pct,
        "mean_entropy": statistics.mean(entropies),
        "entropy_monotonicity": entropy_mono,
        "entropy_rho_occ": entropy_rho,
        "first_s2": s2s[0],
        "last_s2": s2s[-1],
        "mean_s2": statistics.mean(s2s),
        "s2_monotonicity": s2_mono,
        "s2_rho_occ": s2_rho,
        "mean_pivot_s2": statistics.mean(pivot_s2s) if pivot_s2s else None,
        "mean_pivot_entropy": statistics.mean(pivot_entropies) if pivot_entropies else None,
        "occurrences": occurrences,
    }


def main():
    corpus = load_corpus()

    # Collect ghazal poems + Even the Rain
    target_titles = set(GHAZAL_RADIFS.keys())
    target_poems = [p for p in corpus
                    if p["metadata"]["title"] in target_titles]

    print(f"Found {len(target_poems)} target ghazal poems")

    results = []
    for poem in target_poems:
        result = analyze_ghazal(poem)
        if result:
            results.append(result)

    # Print per-poem table
    print("\n" + "=" * 95)
    print("GHAZAL RADIF ACCUMULATION: ENTROPY AT RADIF ACROSS OCCURRENCES")
    print("=" * 95)
    print(f"\n{'Poem (radif)':<38} {'N':>4} {'H₁':>6} {'Hₙ':>6} {'ΔH':>6} {'ΔH%':>6} {'H_mono':>8} {'H_ρ':>6} {'PivS2':>7}")
    print("-" * 95)

    for r in results:
        if "error" in r:
            print(f"  {r['title'][:35]:<38} {'ERR':>4} {r['error']}")
            continue
        label = f"{r['title'][:25]} ({r['radif'][:8]})"
        print(f"{label:<38} {r['n_occurrences']:>4} "
              f"{r['first_entropy']:>6.2f} {r['last_entropy']:>6.2f} "
              f"{r['entropy_drop']:>6.2f} {r['entropy_drop_pct']:>5.1f}% "
              f"{r['entropy_monotonicity']:>8.2f} "
              f"{r['entropy_rho_occ']:>6.2f} "
              f"{r['mean_pivot_s2']:>7.2f}" if r.get("mean_pivot_s2") else "")

    # Print per-occurrence detail for key poems
    print("\n\nPER-OCCURRENCE DETAIL")
    print("=" * 95)
    for r in results:
        if "error" in r or r["n_occurrences"] < 3:
            continue
        print(f"\n{r['title']} (radif: '{r['radif']}')")
        print(f"{'Occ':>4} {'Radif H':>8} {'Radif S2':>9} {'Pivot':>12} {'Pivot S2':>9} {'Pivot H':>8}")
        print("-" * 60)
        for o in r["occurrences"]:
            pivot_s2 = f"{o['pivot_s2']:>9.2f}" if o["pivot_s2"] is not None else "       n/a"
            pivot_h = f"{o['pivot_entropy']:>8.2f}" if o["pivot_entropy"] is not None else "      n/a"
            print(f"  {o['occurrence_num']:>2}  {o['radif_entropy']:>8.2f} {o['radif_s2']:>9.2f} "
                  f"{o['pivot_token']:>12} {pivot_s2} {pivot_h}")

    # Aggregate summary
    valid = [r for r in results if "error" not in r and r["n_occurrences"] >= 4]
    if valid:
        print("\n\nAGGREGATE FINDINGS (N poems ≥ 4 occurrences)")
        print("=" * 95)

        all_entropy_drops = [r["entropy_drop"] for r in valid]
        all_drop_pcts = [r["entropy_drop_pct"] for r in valid]
        all_mono = [r["entropy_monotonicity"] for r in valid if r["entropy_monotonicity"] is not None]
        all_rhos = [r["entropy_rho_occ"] for r in valid if r["entropy_rho_occ"] is not None]
        all_pivot_s2 = [r["mean_pivot_s2"] for r in valid if r.get("mean_pivot_s2") is not None]

        print(f"  Poems analyzed:          {len(valid)}")
        print(f"  Mean entropy drop (H₁→Hₙ): {statistics.mean(all_entropy_drops):>6.2f} bits")
        print(f"  Mean entropy drop %:        {statistics.mean(all_drop_pcts):>5.1f}%")
        print(f"  Mean monotonicity score:    {statistics.mean(all_mono):>6.2f}  (1.0 = perfectly monotone decrease)")
        print(f"  Mean Spearman ρ (occ, H):   {statistics.mean(all_rhos):>6.2f}  (negative = H drops with occurrence)")
        print(f"  Mean pivot S2:              {statistics.mean(all_pivot_s2):>6.2f}  (compare to corpus mean ≈ −0.4)")

        poems_with_drop = sum(1 for r in valid if r["entropy_drop"] > 0)
        print(f"  Poems where entropy drops:  {poems_with_drop}/{len(valid)}")

    # Save
    output = {
        "analysis": "ghazal_radif_accumulation",
        "n_poems": len(results),
        "results": results,
        "aggregate": {
            "n_valid": len(valid) if valid else 0,
            "mean_entropy_drop": statistics.mean(all_entropy_drops) if valid else None,
            "mean_drop_pct": statistics.mean(all_drop_pcts) if valid else None,
            "mean_monotonicity": statistics.mean(all_mono) if valid else None,
            "mean_spearman_rho": statistics.mean(all_rhos) if valid else None,
            "mean_pivot_s2": statistics.mean(all_pivot_s2) if valid else None,
        } if valid else {}
    }

    with open("results/ghazal_radif_accumulation.json", "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nSaved: results/ghazal_radif_accumulation.json")
    return output


if __name__ == "__main__":
    main()
