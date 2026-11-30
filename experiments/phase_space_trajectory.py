"""
Phase Space Trajectory Analysis: How Do Poems Traverse (Surprisal, Entropy) Space?

Previous work mapped where individual tokens sit in (surprisal, entropy) phase space.
This experiment asks: what PATH does a poem trace through that space as it unfolds?

Key idea: treat each poem as a trajectory through 2D (surprisal, entropy) space,
computed via a rolling window. Measure trajectory properties:
  - Total path length (how much ground the poem covers)
  - Number and position of "tonal shifts" (large jumps)
  - Trajectory type: progressive (moves away), oscillatory, or circular (returns)
  - Net displacement (how far poem ends from where it started)
  - Dominant quadrant transitions (Q1→Q2→Q3 patterns)
"""

import json
import math
import numpy as np
from collections import defaultdict, Counter

RESULTS_PATH = "results/corpus_results.json"
OUTPUT_PATH  = "results/phase_space_trajectory.json"
WINDOW       = 8        # tokens per rolling window
MIN_TOKENS   = 30       # minimum artifact-free tokens to include

def load_corpus():
    with open(RESULTS_PATH) as f:
        return json.load(f)

def artifact_free(tokens):
    return [t for t in tokens if t.get("p_newline", 0) < 0.9]

def rolling_windows(tokens, window=WINDOW):
    """Return list of (center_pos, mean_surprisal, mean_entropy) for each window."""
    out = []
    for i in range(len(tokens) - window + 1):
        chunk = tokens[i:i + window]
        s = np.mean([t["surprisal"] for t in chunk])
        h = np.mean([t["entropy"]   for t in chunk])
        center = (tokens[i]["position"] + tokens[i + window - 1]["position"]) / 2
        out.append((center, s, h))
    return out

def path_length(pts):
    if len(pts) < 2:
        return 0.0
    return sum(
        math.hypot(pts[i+1][1]-pts[i][1], pts[i+1][2]-pts[i][2])
        for i in range(len(pts)-1)
    )

def tonal_shifts(pts, top_pct=0.15):
    """Return (position, distance) for the top_pct largest jumps."""
    if len(pts) < 2:
        return []
    dists = []
    for i in range(len(pts)-1):
        d = math.hypot(pts[i+1][1]-pts[i][1], pts[i+1][2]-pts[i][2])
        dists.append((pts[i+1][0], d))
    threshold = sorted(d for _, d in dists)[int(len(dists)*(1-top_pct))]
    return [(pos, d) for pos, d in dists if d >= threshold]

def net_displacement(pts):
    if len(pts) < 2:
        return 0.0
    return math.hypot(pts[-1][1]-pts[0][1], pts[-1][2]-pts[0][2])

def trajectory_type(pts):
    """Classify trajectory: progressive/oscillatory/circular based on displacement/length."""
    if len(pts) < 3:
        return "short"
    pl = path_length(pts)
    nd = net_displacement(pts)
    if pl < 1e-6:
        return "flat"
    ratio = nd / pl  # 1 = perfectly progressive, 0 = perfectly circular
    if ratio > 0.6:
        return "progressive"
    elif ratio < 0.2:
        return "circular"
    else:
        return "oscillatory"

def quadrant(s, h, s_med, h_med):
    if s >= s_med and h >= h_med:
        return "Q1"  # ambiguous surprise
    elif s >= s_med and h < h_med:
        return "Q2"  # confident mismatch
    elif s < s_med and h < h_med:
        return "Q3"  # confident match
    else:
        return "Q4"  # lucky guess

def direction_angle(pts):
    """Net direction of travel in phase space (angle in degrees, 0=east)."""
    if len(pts) < 2:
        return None
    dx = pts[-1][1] - pts[0][1]  # change in surprisal
    dy = pts[-1][2] - pts[0][2]  # change in entropy
    return math.degrees(math.atan2(dy, dx))

def main():
    corpus = load_corpus()

    # Compute corpus-wide median surprisal and entropy (artifact-free)
    all_s, all_h = [], []
    for poem in corpus:
        for t in artifact_free(poem["tokens"]):
            all_s.append(t["surprisal"])
            all_h.append(t["entropy"])
    s_med = np.median(all_s)
    h_med = np.median(all_h)
    print(f"Corpus medians: surprisal={s_med:.2f}, entropy={h_med:.2f}")

    results = []
    type_counter = Counter()
    era_data = defaultdict(list)
    author_data = defaultdict(list)

    # First pass: collect shift distances for global percentile computation
    all_shift_dists = []
    for poem in corpus:
        tokens = artifact_free(poem["tokens"])
        if len(tokens) < MIN_TOKENS:
            continue
        pts = rolling_windows(tokens, WINDOW)
        if len(pts) < 3:
            continue
        for i in range(len(pts)-1):
            d = math.hypot(pts[i+1][1]-pts[i][1], pts[i+1][2]-pts[i][2])
            all_shift_dists.append(d)

    global_shift_p85 = np.percentile(all_shift_dists, 85)
    global_shift_p95 = np.percentile(all_shift_dists, 95)
    print(f"Shift distance p85={global_shift_p85:.3f}, p95={global_shift_p95:.3f}")

    for poem in corpus:
        meta   = poem["metadata"]
        tokens = artifact_free(poem["tokens"])
        if len(tokens) < MIN_TOKENS:
            continue
        pts = rolling_windows(tokens, WINDOW)
        if len(pts) < 3:
            continue

        pl  = path_length(pts)
        nd  = net_displacement(pts)
        tt  = trajectory_type(pts)
        ang = direction_angle(pts)
        shifts = tonal_shifts(pts, top_pct=0.15)
        n_shifts = len([d for _, d in shifts if d > global_shift_p85])

        # Starting and ending quadrant
        start_q = quadrant(pts[0][1], pts[0][2], s_med, h_med)
        end_q   = quadrant(pts[-1][1], pts[-1][2], s_med, h_med)

        # Average position in phase space
        avg_s = np.mean([p[1] for p in pts])
        avg_h = np.mean([p[2] for p in pts])

        # Volatility: std of step distances
        step_dists = [
            math.hypot(pts[i+1][1]-pts[i][1], pts[i+1][2]-pts[i][2])
            for i in range(len(pts)-1)
        ]
        volatility = float(np.std(step_dists))

        entry = {
            "title":       meta.get("title", "?"),
            "author":      meta.get("author", "?"),
            "era":         meta.get("era", "?"),
            "n_tokens":    len(tokens),
            "n_windows":   len(pts),
            "path_length": round(pl, 3),
            "net_disp":    round(nd, 3),
            "traj_type":   tt,
            "direction_deg": round(ang, 1) if ang is not None else None,
            "n_shifts":    n_shifts,
            "start_quad":  start_q,
            "end_quad":    end_q,
            "avg_s":       round(avg_s, 3),
            "avg_h":       round(avg_h, 3),
            "volatility":  round(volatility, 3),
        }
        results.append(entry)
        type_counter[tt] += 1
        era_data[meta.get("era","?")].append(entry)
        author_data[meta.get("author","?")].append(entry)

    # --- Era-level summary ---
    era_summary = {}
    for era, items in era_data.items():
        if len(items) < 3:
            continue
        era_summary[era] = {
            "n":            len(items),
            "pct_prog":     round(100 * sum(1 for x in items if x["traj_type"] == "progressive") / len(items), 1),
            "pct_osc":      round(100 * sum(1 for x in items if x["traj_type"] == "oscillatory") / len(items), 1),
            "pct_circ":     round(100 * sum(1 for x in items if x["traj_type"] == "circular") / len(items), 1),
            "avg_path_len": round(np.mean([x["path_length"] for x in items]), 3),
            "avg_net_disp": round(np.mean([x["net_disp"] for x in items]), 3),
            "avg_volatility": round(np.mean([x["volatility"] for x in items]), 3),
            "avg_n_shifts": round(np.mean([x["n_shifts"] for x in items]), 2),
            "pct_start_Q2": round(100 * sum(1 for x in items if x["start_quad"] == "Q2") / len(items), 1),
            "pct_end_Q2":   round(100 * sum(1 for x in items if x["end_quad"] == "Q2") / len(items), 1),
        }

    # --- Author-level summary ---
    author_summary = {}
    for author, items in author_data.items():
        if len(items) < 3:
            continue
        author_summary[author] = {
            "n":            len(items),
            "era":          items[0]["era"],
            "pct_prog":     round(100 * sum(1 for x in items if x["traj_type"] == "progressive") / len(items), 1),
            "pct_osc":      round(100 * sum(1 for x in items if x["traj_type"] == "oscillatory") / len(items), 1),
            "pct_circ":     round(100 * sum(1 for x in items if x["traj_type"] == "circular") / len(items), 1),
            "avg_path_len": round(np.mean([x["path_length"] for x in items]), 3),
            "avg_net_disp": round(np.mean([x["net_disp"] for x in items]), 3),
            "avg_volatility": round(np.mean([x["volatility"] for x in items]), 3),
        }

    # --- Extreme poems ---
    sorted_by_path = sorted(results, key=lambda x: -x["path_length"])
    sorted_by_disp = sorted(results, key=lambda x: -x["net_disp"])
    sorted_by_vol  = sorted(results, key=lambda x: -x["volatility"])

    out = {
        "meta": {
            "n_poems":          len(results),
            "s_median":         round(float(s_med), 3),
            "h_median":         round(float(h_med), 3),
            "shift_p85":        round(float(global_shift_p85), 3),
            "shift_p95":        round(float(global_shift_p95), 3),
            "trajectory_type_counts": dict(type_counter),
        },
        "poems":           results,
        "era_summary":     era_summary,
        "author_summary":  author_summary,
        "longest_paths":   sorted_by_path[:15],
        "largest_disps":   sorted_by_disp[:15],
        "most_volatile":   sorted_by_vol[:15],
    }

    with open(OUTPUT_PATH, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved to {OUTPUT_PATH}")
    print(f"Trajectory types: {dict(type_counter)}")
    print(f"\nTop 5 longest paths:")
    for x in sorted_by_path[:5]:
        print(f"  {x['author'][:30]:30s} | {x['title'][:35]:35s} | path={x['path_length']:.2f} | type={x['traj_type']}")
    print(f"\nTop 5 most displaced (furthest net travel):")
    for x in sorted_by_disp[:5]:
        print(f"  {x['author'][:30]:30s} | {x['title'][:35]:35s} | disp={x['net_disp']:.2f} | type={x['traj_type']}")

if __name__ == "__main__":
    main()
