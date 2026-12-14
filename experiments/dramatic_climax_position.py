"""
Dramatic Climax Position Analysis
Where does maximum S2 surprise occur in a poem, and does it follow literary structure?

Literary theory predicts:
  - Sonnets: volta at ~64% (Petrarchan line 9/14) or ~93% (Shakespearean couplet)
  - Haiku: kireji (cut) at ~67% (line 2/3) or early (line 1/3)
  - Ballads: climax in final stanza (~75-100%)
  - Free verse: no structural prediction
  - Elegies: typically delayed catharsis (second half)

We test whether information-theoretic climaxes align with these literary predictions.
"""
import json
import numpy as np
from collections import defaultdict
import statistics

RESULTS_PATH = "results/corpus_results.json"
OUTPUT_PATH = "results/dramatic_climax_position.json"

def load_data():
    with open(RESULTS_PATH) as f:
        return json.load(f)

def find_climax(poem, min_tokens=10, exclude_stanza_breaks=True):
    """Find position of maximum S2, normalized to 0-1."""
    tokens = poem["tokens"]
    if exclude_stanza_breaks:
        tokens = [t for t in tokens if t.get("p_newline", 0) < 0.9]
    # Also filter out initial BOS / very short contexts
    tokens = [t for t in tokens if t.get("position", 0) > 2]

    if len(tokens) < min_tokens:
        return None

    max_s2 = max(t["s2"] for t in tokens)
    # Find position of maximum (use first if ties)
    max_token = None
    for t in tokens:
        if t["s2"] == max_s2:
            max_token = t
            break

    if max_token is None:
        return None

    pos_idx = tokens.index(max_token)
    relative_pos = pos_idx / (len(tokens) - 1) if len(tokens) > 1 else 0.5

    return {
        "relative_position": relative_pos,
        "max_s2": max_s2,
        "token": max_token["token"],
        "alternatives_top1": max_token["alternatives"][0]["token"] if max_token.get("alternatives") else "",
        "n_tokens": len(tokens),
        "entropy_at_peak": max_token["entropy"],
    }

def analyze_era(poems_by_era, era_name):
    """Analyze climax position statistics for one era."""
    positions = [p["relative_position"] for p in poems_by_era]
    max_s2s = [p["max_s2"] for p in poems_by_era]

    if not positions:
        return None

    return {
        "era": era_name,
        "n_poems": len(positions),
        "mean_climax_pos": round(statistics.mean(positions), 3),
        "median_climax_pos": round(statistics.median(positions), 3),
        "std_climax_pos": round(statistics.stdev(positions) if len(positions) > 1 else 0, 3),
        "q25_pos": round(np.percentile(positions, 25), 3),
        "q75_pos": round(np.percentile(positions, 75), 3),
        "mean_max_s2": round(statistics.mean(max_s2s), 2),
        # Where fraction of climaxes fall
        "first_third": round(sum(1 for p in positions if p < 0.333) / len(positions), 3),
        "mid_third": round(sum(1 for p in positions if 0.333 <= p < 0.667) / len(positions), 3),
        "final_third": round(sum(1 for p in positions if p >= 0.667) / len(positions), 3),
        # Volta zone test: 55-75% of poem
        "volta_zone": round(sum(1 for p in positions if 0.55 <= p <= 0.75) / len(positions), 3),
    }

def volta_test(poems_by_era, era_name):
    """Test whether fixed_form / sonnet climaxes cluster around volta position."""
    positions = [p["relative_position"] for p in poems_by_era]
    if not positions:
        return None

    # Petrarchan volta: ~64% (line 9 of 14)
    # Shakespearean couplet: ~93% (last 2 lines of 14)
    near_petrarchan = sum(1 for p in positions if 0.57 <= p <= 0.72) / len(positions)
    near_shakespearean = sum(1 for p in positions if p >= 0.86) / len(positions)

    return {
        "era": era_name,
        "n": len(positions),
        "near_petrarchan_volta": round(near_petrarchan, 3),
        "near_shakespearean_couplet": round(near_shakespearean, 3),
    }

def haiku_kireji_test(haiku_poems):
    """Test whether haiku climaxes cluster at the cut word position."""
    positions = [p["relative_position"] for p in haiku_poems]
    if not positions:
        return {}

    # Kireji after line 1 (~33%) or end of line 2 (~67%)
    after_line1 = sum(1 for p in positions if 0.25 <= p <= 0.42) / len(positions)
    after_line2 = sum(1 for p in positions if 0.57 <= p <= 0.76) / len(positions)

    return {
        "n_haiku": len(positions),
        "near_kireji_line1": round(after_line1, 3),
        "near_kireji_line2": round(after_line2, 3),
        "positions": [round(p, 3) for p in sorted(positions)],
    }

def poet_analysis(data):
    """Find poets with most consistent climax positioning."""
    by_poet = defaultdict(list)
    for poem in data:
        clim = find_climax(poem)
        if clim and poem["metadata"]["n_tokens"] >= 15:
            by_poet[poem["metadata"]["author"]].append(clim["relative_position"])

    results = []
    for author, positions in by_poet.items():
        if len(positions) >= 4:
            std = statistics.stdev(positions) if len(positions) > 1 else 0
            results.append({
                "author": author,
                "n_poems": len(positions),
                "mean_pos": round(statistics.mean(positions), 3),
                "std_pos": round(std, 3),
                "positions": [round(p, 3) for p in sorted(positions)],
            })

    return sorted(results, key=lambda x: x["std_pos"])

def main():
    print("Loading corpus...")
    data = load_data()

    # Collect climax data
    climax_by_era = defaultdict(list)
    all_climaxes = []

    for poem in data:
        clim = find_climax(poem)
        if clim:
            era = poem["metadata"]["era"]
            clim["title"] = poem["metadata"]["title"]
            clim["author"] = poem["metadata"]["author"]
            clim["era"] = era
            clim["year"] = poem["metadata"]["year"]
            climax_by_era[era].append(clim)
            all_climaxes.append(clim)

    print(f"Analyzed {len(all_climaxes)} poems across {len(climax_by_era)} eras")

    # Era-level analysis
    era_stats = []
    for era, poems in sorted(climax_by_era.items()):
        stat = analyze_era(poems, era)
        if stat and stat["n_poems"] >= 3:
            era_stats.append(stat)

    # Sort by mean climax position
    era_stats_by_pos = sorted(era_stats, key=lambda x: x["mean_climax_pos"])

    # Overall distribution
    all_positions = [c["relative_position"] for c in all_climaxes]
    overall = {
        "n_poems": len(all_positions),
        "mean_climax_pos": round(statistics.mean(all_positions), 3),
        "median_climax_pos": round(statistics.median(all_positions), 3),
        "std_climax_pos": round(statistics.stdev(all_positions), 3),
        "first_third": round(sum(1 for p in all_positions if p < 0.333) / len(all_positions), 3),
        "mid_third": round(sum(1 for p in all_positions if 0.333 <= p < 0.667) / len(all_positions), 3),
        "final_third": round(sum(1 for p in all_positions if p >= 0.667) / len(all_positions), 3),
    }

    # Volta test for fixed form poetry
    volta_results = {
        "fixed_form": volta_test(climax_by_era.get("fixed_form", []), "fixed_form"),
        "early_modern": volta_test(climax_by_era.get("early_modern", []), "early_modern"),
        "victorian": volta_test(climax_by_era.get("victorian", []), "victorian"),
        "romantic": volta_test(climax_by_era.get("romantic", []), "romantic"),
    }

    # Haiku kireji test
    haiku_kireji = haiku_kireji_test(climax_by_era.get("haiku", []))

    # Poet consistency
    poet_consistency = poet_analysis(data)

    # Find notable examples
    # Earliest-climax poems (front-loaded surprise)
    front_loaded = sorted(all_climaxes, key=lambda x: x["relative_position"])[:10]
    # Latest-climax poems (end-loaded surprise)
    end_loaded = sorted(all_climaxes, key=lambda x: -x["relative_position"])[:10]
    # Strongest climaxes
    strongest = sorted(all_climaxes, key=lambda x: -x["max_s2"])[:10]

    result = {
        "overall": overall,
        "era_stats": era_stats_by_pos,
        "volta_test": volta_results,
        "haiku_kireji": haiku_kireji,
        "poet_consistency": poet_consistency[:15],
        "front_loaded": [
            {"title": c["title"], "author": c["author"], "era": c["era"],
             "climax_pos": round(c["relative_position"], 3), "token": c["token"], "max_s2": round(c["max_s2"], 2)}
            for c in front_loaded
        ],
        "end_loaded": [
            {"title": c["title"], "author": c["author"], "era": c["era"],
             "climax_pos": round(c["relative_position"], 3), "token": c["token"], "max_s2": round(c["max_s2"], 2)}
            for c in end_loaded
        ],
        "strongest": [
            {"title": c["title"], "author": c["author"], "era": c["era"],
             "climax_pos": round(c["relative_position"], 3), "token": c["token"],
             "unsaid": c["alternatives_top1"], "max_s2": round(c["max_s2"], 2)}
            for c in strongest
        ],
    }

    with open(OUTPUT_PATH, "w") as f:
        json.dump(result, f, indent=2)

    print(f"\n=== Dramatic Climax Position Analysis ===")
    print(f"\nOverall: mean climax at {overall['mean_climax_pos']:.1%} through poem")
    print(f"First third: {overall['first_third']:.1%} | Mid: {overall['mid_third']:.1%} | Final: {overall['final_third']:.1%}")

    print("\nEra climax positions (sorted early → late):")
    print(f"{'Era':<25} {'N':>4} {'Mean Pos':>9} {'Std':>6} {'Early%':>7} {'Mid%':>6} {'Late%':>6} {'Volta%':>7}")
    print("-" * 80)
    for s in era_stats_by_pos:
        print(f"{s['era']:<25} {s['n_poems']:>4} {s['mean_climax_pos']:>9.3f} "
              f"{s['std_climax_pos']:>6.3f} {s['first_third']:>7.1%} {s['mid_third']:>6.1%} "
              f"{s['final_third']:>6.1%} {s['volta_zone']:>7.1%}")

    print("\nVolta zone test (55-75% of poem):")
    for era, vt in volta_results.items():
        if vt:
            print(f"  {era}: {vt['near_petrarchan_volta']:.1%} near Petrarchan volta, "
                  f"{vt['near_shakespearean_couplet']:.1%} near Shakespearean couplet")

    print(f"\nHaiku kireji: {haiku_kireji.get('near_kireji_line1', 0):.1%} after L1, "
          f"{haiku_kireji.get('near_kireji_line2', 0):.1%} after L2")

    print("\nMost consistent climax positions by poet:")
    for p in poet_consistency[:8]:
        print(f"  {p['author']}: mean={p['mean_pos']:.2f} ± {p['std_pos']:.2f} (n={p['n_poems']})")

    print(f"\nResults saved to {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
