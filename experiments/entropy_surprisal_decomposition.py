"""
Entropy-Surprisal Decomposition of the S2 Arc

S2 = surprisal - entropy. Both decline across a poem (front-loading effect).
But which one LEADS the decline? Does entropy catch up to surprisal early
(model locks in to register), or do surprisal and entropy decline in lockstep?

This decomposes the S2 arc into its two components, by poem quintile,
to reveal the MECHANISM behind front-loading.

Builds on: s2_arc_within_poem.md, entropy_trajectory_analysis.md
"""

import json
import statistics
from collections import defaultdict

RESULTS_PATH = "results/corpus_results.json"
OUTPUT_PATH = "results/entropy_surprisal_decomposition.json"

MIN_TOKENS = 60


def analyze_poem(tokens):
    """Return per-quintile stats for artifact-free tokens."""
    clean = [t for t in tokens
             if t.get("p_newline", 0) < 0.9
             and t.get("token", "").strip()]

    if len(clean) < MIN_TOKENS:
        return None

    n = len(clean)
    # 5 quintiles
    quintiles = [[] for _ in range(5)]
    for i, tok in enumerate(clean):
        q = min(int(i * 5 / n), 4)
        quintiles[q].append(tok)

    result = []
    for q_idx, q_toks in enumerate(quintiles):
        if not q_toks:
            continue
        s2_vals = [t["s2"] for t in q_toks if t.get("s2") is not None]
        surp_vals = [t["surprisal"] for t in q_toks if t.get("surprisal") is not None]
        ent_vals = [t["entropy"] for t in q_toks if t.get("entropy") is not None]
        if not s2_vals:
            continue
        result.append({
            "quintile": q_idx + 1,  # 1-indexed
            "n": len(s2_vals),
            "mean_s2": statistics.mean(s2_vals),
            "mean_surprisal": statistics.mean(surp_vals) if surp_vals else None,
            "mean_entropy": statistics.mean(ent_vals) if ent_vals else None,
        })
    return result if len(result) == 5 else None


def main():
    with open(RESULTS_PATH) as f:
        data = json.load(f)

    # English only, skip control
    poems = [p for p in data
             if p["metadata"].get("language", "en") in ("en", "english")
             and p["metadata"].get("era", "") != "control"]

    # Per-poem quintile profiles
    poem_profiles = []
    era_data = defaultdict(list)
    poet_data = defaultdict(list)

    for poem in poems:
        meta = poem["metadata"]
        era = meta.get("era", "unknown")
        author = meta.get("author", "unknown")
        profile = analyze_poem(poem.get("tokens", []))
        if profile is None:
            continue
        poem_profiles.append({
            "title": meta.get("title", ""),
            "author": author,
            "era": era,
            "quintiles": profile,
        })
        era_data[era].append(profile)
        poet_data[author].append(profile)

    print(f"Poems analyzed: {len(poem_profiles)}")

    # Aggregate quintile profiles
    def aggregate_quintiles(profiles):
        """Average quintile stats across a list of poem profiles."""
        q_stats = {q: {"s2": [], "surp": [], "ent": []} for q in range(1, 6)}
        for prof in profiles:
            for qd in prof:
                q = qd["quintile"]
                if qd["mean_s2"] is not None:
                    q_stats[q]["s2"].append(qd["mean_s2"])
                if qd["mean_surprisal"] is not None:
                    q_stats[q]["surp"].append(qd["mean_surprisal"])
                if qd["mean_entropy"] is not None:
                    q_stats[q]["ent"].append(qd["mean_entropy"])
        result = []
        for q in range(1, 6):
            d = q_stats[q]
            if not d["s2"]:
                continue
            avg_s2 = statistics.mean(d["s2"])
            avg_surp = statistics.mean(d["surp"]) if d["surp"] else None
            avg_ent = statistics.mean(d["ent"]) if d["ent"] else None
            result.append({
                "quintile": q,
                "n_poems": len(d["s2"]),
                "mean_s2": round(avg_s2, 4),
                "mean_surprisal": round(avg_surp, 4) if avg_surp else None,
                "mean_entropy": round(avg_ent, 4) if avg_ent else None,
            })
        return result

    global_profile = aggregate_quintiles([p["quintiles"] for p in poem_profiles])

    print("\n--- GLOBAL QUINTILE DECOMPOSITION ---")
    print(f"{'Q':>3} {'S2':>8} {'Surp':>8} {'Ent':>8} {'S2 chg':>8} {'Surp chg':>10} {'Ent chg':>8}")
    q1_s2 = global_profile[0]["mean_s2"] if global_profile else 0
    q1_surp = global_profile[0]["mean_surprisal"] if global_profile else 0
    q1_ent = global_profile[0]["mean_entropy"] if global_profile else 0
    for q in global_profile:
        ds2 = q["mean_s2"] - q1_s2
        dsurp = (q["mean_surprisal"] - q1_surp) if q["mean_surprisal"] else None
        dent = (q["mean_entropy"] - q1_ent) if q["mean_entropy"] else None
        print(f"{q['quintile']:>3} {q['mean_s2']:>8.3f} {q['mean_surprisal']:>8.3f} {q['mean_entropy']:>8.3f} "
              f"{ds2:>+8.3f} {dsurp:>+10.3f} {dent:>+8.3f}")

    # Era-level decomposition — compute arc split
    era_results = {}
    for era, profiles in era_data.items():
        if len(profiles) < 3:
            continue
        agg = aggregate_quintiles(profiles)
        if len(agg) < 5:
            continue
        q1 = agg[0]
        q5 = agg[4]
        # Total S2 arc (Q5 - Q1)
        s2_arc = q5["mean_s2"] - q1["mean_s2"]
        # Decompose: S2 arc = (surp_arc) - (ent_arc)
        surp_arc = (q5["mean_surprisal"] - q1["mean_surprisal"]) if q5["mean_surprisal"] and q1["mean_surprisal"] else None
        ent_arc = (q5["mean_entropy"] - q1["mean_entropy"]) if q5["mean_entropy"] and q1["mean_entropy"] else None
        # "Who drives the front-loading?"
        # If surp_arc is more negative than ent_arc: surprisal front-loads MORE than entropy
        # If ent_arc is more negative than surp_arc: entropy front-loads MORE than surprisal
        # Leading component: whichever has the larger decline
        if surp_arc is not None and ent_arc is not None:
            if abs(surp_arc) > abs(ent_arc):
                driver = "surprisal-led"
            elif abs(ent_arc) > abs(surp_arc):
                driver = "entropy-led"
            else:
                driver = "balanced"
        else:
            driver = "unknown"
        era_results[era] = {
            "n": len(profiles),
            "s2_arc": round(s2_arc, 3),
            "surp_arc": round(surp_arc, 3) if surp_arc else None,
            "ent_arc": round(ent_arc, 3) if ent_arc else None,
            "driver": driver,
            "quintiles": agg,
        }

    # Sort by s2_arc (most front-loaded first)
    sorted_eras = sorted(era_results.items(), key=lambda x: x[1]["s2_arc"])
    print("\n--- ERA-LEVEL ARC DECOMPOSITION (most front-loaded first) ---")
    print(f"{'Era':<30} {'n':>4} {'S2 arc':>8} {'Surp arc':>10} {'Ent arc':>8} {'Driver':<18}")
    for era, r in sorted_eras:
        sa = f"{r['surp_arc']:+.3f}" if r["surp_arc"] is not None else "    N/A"
        ea = f"{r['ent_arc']:+.3f}" if r["ent_arc"] is not None else "    N/A"
        print(f"{era:<30} {r['n']:>4} {r['s2_arc']:>+8.3f} {sa:>10} {ea:>8} {r['driver']:<18}")

    # Classify each era's "driver" pattern
    surp_led = [(e, r) for e, r in sorted_eras if r["driver"] == "surprisal-led"]
    ent_led = [(e, r) for e, r in sorted_eras if r["driver"] == "entropy-led"]
    balanced = [(e, r) for e, r in sorted_eras if r["driver"] == "balanced"]
    print(f"\nSurprisal-led eras: {len(surp_led)}")
    print(f"Entropy-led eras:   {len(ent_led)}")
    print(f"Balanced eras:      {len(balanced)}")

    # Interesting cases: eras where the two components diverge strongly
    # surp_arc - ent_arc: if large positive, surp declines much more than ent
    divergence = []
    for era, r in era_results.items():
        if r["surp_arc"] is None or r["ent_arc"] is None:
            continue
        div = r["surp_arc"] - r["ent_arc"]  # positive = surp leads decline
        divergence.append((era, r, div))
    divergence.sort(key=lambda x: x[2])

    print("\n--- MOST DIVERGENT ERAS (surp vs ent arc) ---")
    print("Negative divergence = entropy declines MORE than surprisal")
    print("Positive divergence = surprisal declines MORE than entropy")
    for era, r, div in divergence[:5]:
        print(f"  {era}: surp_arc={r['surp_arc']:+.3f}, ent_arc={r['ent_arc']:+.3f}, divergence={div:+.3f} (entropy-dominant)")
    print("  ...")
    for era, r, div in divergence[-5:]:
        print(f"  {era}: surp_arc={r['surp_arc']:+.3f}, ent_arc={r['ent_arc']:+.3f}, divergence={div:+.3f} (surprisal-dominant)")

    # Save results
    output = {
        "n_poems": len(poem_profiles),
        "global_quintile_profile": global_profile,
        "era_results": {k: {**v, "quintiles": v["quintiles"]}
                        for k, v in era_results.items()},
        "divergence_ranking": [
            {"era": era, "s2_arc": r["s2_arc"],
             "surp_arc": r["surp_arc"], "ent_arc": r["ent_arc"],
             "divergence": round(div, 3)}
            for era, r, div in divergence
        ],
    }
    with open(OUTPUT_PATH, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nSaved to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
