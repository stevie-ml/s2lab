"""
Orphic Chains: Do Poetic Surprises Trigger or Exhaust Each Other?

Research question (from orphic_seed_catalog.md, suggested next steps #3):
  Within a single poem, when a high-S₂ token is classified as "orphic"
  (mean_delta > 0 — it pulls subsequent vocabulary toward itself), does the
  NEXT high-S₂ token in that poem tend to also be orphic (chain reaction),
  or does it tend to be echo (exhaustion)?

  Formally: build a transition matrix over consecutive high-S₂ events
  within the same poem:
    orphic → orphic
    orphic → echo
    echo   → orphic
    echo   → echo

  Compare against the expected frequencies under independence
  (overall orphic base rate ≈ 29%).

Also examines:
  - Orphic "run" lengths (how often do consecutive orphic events appear?)
  - Whether orphic rate accumulates (early vs late within a chain)
  - Per-era chain tendencies

Builds on:
  - orphic_seed_catalog.py  (the orphic/echo framework and 70/30 split)
  - s2_clustering.py        (burst analysis of high-S₂ events)
"""

import sys, json, re, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import torch
import numpy as np
from transformers import GPT2LMHeadModel, GPT2TokenizerFast
from collections import defaultdict
import statistics

OUT_PATH = Path(__file__).parent.parent / "results" / "orphic_chains.json"

S2_THRESH = 2.0
PNEWLINE_THRESH = 0.9
WINDOW = 5
MIN_EVENTS_IN_POEM = 2  # need at least 2 high-S₂ events to get a transition


def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    na = np.linalg.norm(a)
    nb = np.linalg.norm(b)
    if na < 1e-9 or nb < 1e-9:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def is_content(tok_str: str) -> bool:
    clean = tok_str.strip()
    if not clean or clean == "\n":
        return False
    if re.match(r"^[\W_]+$", clean):
        return False
    return True


def tok_to_id(tok_str: str, tokenizer) -> int | None:
    ids = tokenizer.encode(tok_str, add_special_tokens=False)
    return ids[0] if ids else None


def run():
    corpus_path = Path(__file__).parent.parent / "results" / "corpus_results.json"
    print(f"Loading corpus from {corpus_path}...")
    with open(corpus_path) as f:
        corpus = json.load(f)
    print(f"  {len(corpus)} texts")

    print("Loading GPT-2 model and tokenizer for embeddings...")
    tokenizer = GPT2TokenizerFast.from_pretrained("gpt2")
    model = GPT2LMHeadModel.from_pretrained("gpt2")
    model.eval()
    wte = model.transformer.wte.weight.detach().cpu().numpy()
    print(f"  Embedding matrix shape: {wte.shape}")

    # Per-poem: list of (token_pos, is_orphic, s2, relative_pos)
    poem_events: list[dict] = []

    # Era-level chain tracking
    era_chains: dict[str, dict] = defaultdict(lambda: {
        "oo": 0, "oe": 0, "eo": 0, "ee": 0, "total": 0
    })

    total_events = 0
    skipped = 0

    for text_idx, text in enumerate(corpus):
        if text_idx % 50 == 0:
            print(f"  Processing text {text_idx}/{len(corpus)}...")
        era = text["metadata"].get("era", "unknown") or "unknown"
        author = text["metadata"].get("author", "Unknown") or "Unknown"
        title = text["metadata"].get("title", "") or ""
        lang = text["metadata"].get("language", "en") or "en"
        if lang != "en":
            continue

        tokens = text["tokens"]
        n = len(tokens)

        # Classify each high-S₂ token in this poem
        poem_high_s2 = []  # list of (token_pos, is_orphic, s2)

        for i, tok in enumerate(tokens):
            if tok["s2"] < S2_THRESH:
                continue
            if tok.get("p_newline", 0.0) >= PNEWLINE_THRESH:
                continue
            if not is_content(tok["token"]):
                continue

            actual_id = tok_to_id(tok["token"], tokenizer)
            if actual_id is None:
                skipped += 1
                continue
            actual_emb = wte[actual_id]

            alts = tok.get("alternatives", [])
            if not alts:
                skipped += 1
                continue
            shadow_tok = alts[0]["token"]
            shadow_id = tok_to_id(shadow_tok, tokenizer)
            if shadow_id is None:
                skipped += 1
                continue
            shadow_emb = wte[shadow_id]

            # Compute delta for each lag
            deltas = []
            lag = 0
            j = i + 1
            while j < n and lag < WINDOW:
                nxt = tokens[j]
                j += 1
                if not is_content(nxt["token"]):
                    continue
                if nxt.get("p_newline", 0.0) >= PNEWLINE_THRESH:
                    continue
                lag += 1
                nxt_id = tok_to_id(nxt["token"], tokenizer)
                if nxt_id is None:
                    continue
                nxt_emb = wte[nxt_id]
                delta = cosine_sim(nxt_emb, actual_emb) - cosine_sim(nxt_emb, shadow_emb)
                deltas.append(delta)

            if not deltas:
                skipped += 1
                continue

            mean_delta = statistics.mean(deltas)
            is_orphic = mean_delta > 0

            poem_high_s2.append({
                "pos": i,
                "is_orphic": is_orphic,
                "s2": tok["s2"],
                "mean_delta": mean_delta,
                "relative_pos": i / max(n - 1, 1),
                "era": era,
                "author": author,
                "title": title,
            })
            total_events += 1

        poem_events.append({
            "title": title,
            "author": author,
            "era": era,
            "events": poem_high_s2,
        })

    print(f"\nTotal events: {total_events}, skipped: {skipped}")

    # ── Compute transition matrix ───────────────────────────────────────────────
    # Transition: for each consecutive pair of high-S₂ events within a poem
    transitions = {"oo": 0, "oe": 0, "eo": 0, "ee": 0}
    # Also track "distance" in token positions between transitions
    transition_distances = []
    # Orphic run lengths: consecutive orphic events
    run_lengths_orphic = []
    run_lengths_echo = []

    poems_with_chains = 0
    total_poems_checked = 0

    # For era chains
    for poem in poem_events:
        evts = poem["events"]
        if len(evts) < MIN_EVENTS_IN_POEM:
            continue
        poems_with_chains += 1
        total_poems_checked += 1
        era = poem["era"]

        # Build transition matrix for this poem
        for k in range(len(evts) - 1):
            prev = evts[k]
            curr = evts[k + 1]
            prev_state = "o" if prev["is_orphic"] else "e"
            curr_state = "o" if curr["is_orphic"] else "e"
            key = prev_state + curr_state
            transitions[key] += 1
            era_chains[era][key] += 1
            era_chains[era]["total"] += 1

            dist = curr["pos"] - prev["pos"]
            transition_distances.append({
                "key": key,
                "distance": dist,
                "prev_s2": prev["s2"],
                "curr_s2": curr["s2"],
            })

        # Compute run lengths
        current_run = 1
        current_type = "o" if evts[0]["is_orphic"] else "e"
        for k in range(1, len(evts)):
            this_type = "o" if evts[k]["is_orphic"] else "e"
            if this_type == current_type:
                current_run += 1
            else:
                if current_type == "o":
                    run_lengths_orphic.append(current_run)
                else:
                    run_lengths_echo.append(current_run)
                current_run = 1
                current_type = this_type
        # close final run
        if current_type == "o":
            run_lengths_orphic.append(current_run)
        else:
            run_lengths_echo.append(current_run)

    total_trans = sum(transitions.values())
    print(f"\nTotal transitions: {total_trans}")
    print(f"Poems with ≥{MIN_EVENTS_IN_POEM} events: {poems_with_chains}")

    # ── Compute expected frequencies under independence ─────────────────────────
    # Overall orphic rate from the data
    all_events = [e for p in poem_events for e in p["events"]]
    p_orphic = sum(1 for e in all_events if e["is_orphic"]) / len(all_events)
    p_echo = 1 - p_orphic

    # Under independence, P(oo) = p_orphic^2, etc.
    expected = {
        "oo": p_orphic ** 2,
        "oe": p_orphic * p_echo,
        "eo": p_echo * p_orphic,
        "ee": p_echo ** 2,
    }
    actual_proportions = {k: v / total_trans for k, v in transitions.items()}

    # Lift = actual / expected
    lifts = {k: actual_proportions[k] / expected[k] for k in transitions}

    # Chi-square test for independence
    chi2 = sum(
        (transitions[k] - total_trans * expected[k]) ** 2 / (total_trans * expected[k])
        for k in transitions
    )
    # df = 1 for 2x2 contingency (after marginalization, one free parameter)

    # ── Distance analysis by transition type ───────────────────────────────────
    dist_by_type = defaultdict(list)
    for d in transition_distances:
        dist_by_type[d["key"]].append(d["distance"])

    dist_summary = {}
    for k in ["oo", "oe", "eo", "ee"]:
        dists = dist_by_type[k]
        if dists:
            dist_summary[k] = {
                "mean_dist": round(statistics.mean(dists), 2),
                "median_dist": round(statistics.median(dists), 2),
                "n": len(dists),
            }

    # ── Run length analysis ─────────────────────────────────────────────────────
    # Compare observed vs expected under geometric distribution
    def geometric_expected(run_len, p_success, total_runs):
        return total_runs * (p_success ** run_len) * (1 - p_success)

    run_summary_orphic = {}
    if run_lengths_orphic:
        run_summary_orphic = {
            "mean": round(statistics.mean(run_lengths_orphic), 3),
            "median": statistics.median(run_lengths_orphic),
            "max": max(run_lengths_orphic),
            "pct_len1": round(100 * sum(1 for r in run_lengths_orphic if r == 1) / len(run_lengths_orphic), 1),
            "pct_len2plus": round(100 * sum(1 for r in run_lengths_orphic if r >= 2) / len(run_lengths_orphic), 1),
            "n_runs": len(run_lengths_orphic),
        }
        # Expected mean run length under geometric = 1/p_echo
        run_summary_orphic["expected_mean"] = round(1 / p_echo, 3) if p_echo > 0 else None

    run_summary_echo = {}
    if run_lengths_echo:
        run_summary_echo = {
            "mean": round(statistics.mean(run_lengths_echo), 3),
            "median": statistics.median(run_lengths_echo),
            "max": max(run_lengths_echo),
            "pct_len1": round(100 * sum(1 for r in run_lengths_echo if r == 1) / len(run_lengths_echo), 1),
            "pct_len2plus": round(100 * sum(1 for r in run_lengths_echo if r >= 2) / len(run_lengths_echo), 1),
            "n_runs": len(run_lengths_echo),
        }
        run_summary_echo["expected_mean"] = round(1 / p_orphic, 3) if p_orphic > 0 else None

    # ── Era-level transition analysis ──────────────────────────────────────────
    era_trans_summary = []
    for era, d in era_chains.items():
        total_e = d["total"]
        if total_e < 10:
            continue
        obs_oo = d["oo"] / total_e if total_e > 0 else 0
        obs_ee = d["ee"] / total_e if total_e > 0 else 0
        obs_oe = d["oe"] / total_e if total_e > 0 else 0
        obs_eo = d["eo"] / total_e if total_e > 0 else 0
        # orphic persistence = P(orphic|prev was orphic) = oo/(oo+oe)
        denom_given_o = d["oo"] + d["oe"]
        orphic_persist = round(100 * d["oo"] / denom_given_o, 1) if denom_given_o > 0 else 0
        # echo persistence = P(echo|prev was echo)
        denom_given_e = d["eo"] + d["ee"]
        echo_persist = round(100 * d["ee"] / denom_given_e, 1) if denom_given_e > 0 else 0

        era_trans_summary.append({
            "era": era,
            "n_trans": total_e,
            "orphic_persist_pct": orphic_persist,
            "echo_persist_pct": echo_persist,
            "pct_oo": round(100 * obs_oo, 1),
            "pct_oe": round(100 * obs_oe, 1),
            "pct_eo": round(100 * obs_eo, 1),
            "pct_ee": round(100 * obs_ee, 1),
        })
    era_trans_summary.sort(key=lambda x: -x["orphic_persist_pct"])

    # ── Save results ────────────────────────────────────────────────────────────
    results = {
        "meta": {
            "corpus_size": len(corpus),
            "total_events": total_events,
            "poems_with_chains": poems_with_chains,
            "total_transitions": total_trans,
            "s2_threshold": S2_THRESH,
            "window": WINDOW,
            "overall_pct_orphic": round(100 * p_orphic, 1),
        },
        "transition_matrix": {
            "observed_counts": transitions,
            "observed_proportions": {k: round(v, 4) for k, v in actual_proportions.items()},
            "expected_proportions": {k: round(v, 4) for k, v in expected.items()},
            "lifts": {k: round(v, 4) for k, v in lifts.items()},
            "chi2": round(chi2, 3),
            "note": "chi2 df=1 (2x2 table); p<0.05 at chi2>3.84"
        },
        "distance_analysis": dist_summary,
        "run_lengths_orphic": run_summary_orphic,
        "run_lengths_echo": run_summary_echo,
        "era_transition_summary": era_trans_summary,
    }

    OUT_PATH.parent.mkdir(exist_ok=True)
    with open(OUT_PATH, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {OUT_PATH}")

    # ── Print summary ───────────────────────────────────────────────────────────
    print(f"\n=== ORPHIC CHAINS: TRANSITION MATRIX ===")
    print(f"Overall orphic rate: {100*p_orphic:.1f}%")
    print(f"Total transitions: {total_trans}")
    print()
    print(f"{'Transition':>12}  {'Observed':>10}  {'Expected':>10}  {'Lift':>8}")
    for k in ["oo", "oe", "eo", "ee"]:
        label = {
            "oo": "O → O (chain)",
            "oe": "O → E (exhaust)",
            "eo": "E → O (uptake)",
            "ee": "E → E (persist)",
        }[k]
        print(f"  {label:<20}  {actual_proportions[k]:>9.3f}   {expected[k]:>9.3f}   {lifts[k]:>7.3f}x")
    print(f"\n  Chi² = {chi2:.2f} (df=1; p<0.05 if >3.84)")

    print(f"\n=== ORPHIC PERSISTENCE ===")
    # P(orphic | previous was orphic)
    denom_o = transitions["oo"] + transitions["oe"]
    orphic_cond = transitions["oo"] / denom_o if denom_o > 0 else 0
    denom_e = transitions["eo"] + transitions["ee"]
    echo_cond_orphic = transitions["eo"] / denom_e if denom_e > 0 else 0
    print(f"  P(orphic | prev orphic) = {100*orphic_cond:.1f}%  (expected {100*p_orphic:.1f}% under independence)")
    print(f"  P(orphic | prev echo)   = {100*echo_cond_orphic:.1f}%  (expected {100*p_orphic:.1f}% under independence)")

    print(f"\n=== RUN LENGTHS ===")
    if run_summary_orphic:
        print(f"  Orphic runs: mean={run_summary_orphic['mean']} (expected {run_summary_orphic.get('expected_mean','?')} under independence), "
              f"max={run_summary_orphic['max']}, pct len>=2: {run_summary_orphic['pct_len2plus']}%")
    if run_summary_echo:
        print(f"  Echo   runs: mean={run_summary_echo['mean']} (expected {run_summary_echo.get('expected_mean','?')} under independence), "
              f"max={run_summary_echo['max']}, pct len>=2: {run_summary_echo['pct_len2plus']}%")

    print(f"\n=== TOP ERAS BY ORPHIC PERSISTENCE (P(O|prev=O)) ===")
    for r in era_trans_summary[:10]:
        print(f"  {r['era']:<30}  persist_O={r['orphic_persist_pct']:>5.1f}%  persist_E={r['echo_persist_pct']:>5.1f}%  n={r['n_trans']}")
    print("  ...")
    for r in era_trans_summary[-5:]:
        print(f"  {r['era']:<30}  persist_O={r['orphic_persist_pct']:>5.1f}%  persist_E={r['echo_persist_pct']:>5.1f}%  n={r['n_trans']}")


if __name__ == "__main__":
    run()
