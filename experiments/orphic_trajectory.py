"""
The Orphic Trajectory: Does a Poetic Surprise Pull Subsequent Words Into Its Semantic Field?

Research question:
  After a high-S2 moment (the poet writes something unexpected), do the
  subsequent tokens in the poem lean toward the semantic field of the
  SURPRISE token, or toward the semantic field of GPT-2's suppressed
  TOP-1 PREDICTION (the "shadow word")?

  Two trajectories:
    "Orphic"  — poem follows the surprise into new semantic territory
    "Echo"    — poem gravitates back toward the shadow vocabulary

Method:
  1. Load corpus_results.json (pre-computed S2, alternatives, etc.)
  2. Load GPT-2 input embeddings (wte, shape 50257 × 768)
  3. For each high-S2 token position (S2 ≥ 2.0, p_newline < 0.9):
       - actual_emb   = embedding of the high-S2 token written
       - shadow_emb   = embedding of GPT-2's top-1 prediction
       - For the next W=5 content tokens after this position:
           cos_orphic = cosine_sim(aftermath_emb, actual_emb)
           cos_shadow = cosine_sim(aftermath_emb, shadow_emb)
           delta = cos_orphic − cos_shadow
           delta > 0 → "orphic" (aftermath closer to surprise)
           delta < 0 → "echo"   (aftermath closer to shadow)
  4. Aggregate mean delta across all (high-S2 position, lag) pairs.
  5. Break down by era, S2 magnitude, and lag offset.

Builds on:
  - semantic_priming_persistence.md (GPT-2 prediction shift after surprise)
  - shadow_vocab_fulfillment.md     (whether shadow words appear in poem)
  - semantic_embedding_distance.py  (embedding similarity of actual vs shadow)

This experiment asks: do ACTUAL subsequent tokens track the surprise or the shadow?
"""

import sys, json, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import torch
import numpy as np
from transformers import GPT2LMHeadModel, GPT2TokenizerFast
from collections import defaultdict
import statistics

OUT_PATH = Path(__file__).parent.parent / "results" / "orphic_trajectory.json"

WINDOW = 5     # tokens after the high-S2 position to examine
S2_THRESH = 2.0
PNEWLINE_THRESH = 0.9
SUBWORD_MIN_LEN = 1  # minimum stripped token length to treat as content


def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    na = np.linalg.norm(a)
    nb = np.linalg.norm(b)
    if na < 1e-9 or nb < 1e-9:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def is_content(tok_str: str) -> bool:
    """True if token represents a meaningful word (not purely punct/space/newline)."""
    clean = tok_str.strip()
    if not clean or clean == "\n":
        return False
    if re.match(r"^[\W_]+$", clean):
        return False
    return True


def tok_to_id(tok_str: str, tokenizer) -> int | None:
    """Return the token ID for a known token string, or None if ambiguous."""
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
    # input embedding matrix: shape (vocab_size, 768)
    wte = model.transformer.wte.weight.detach().cpu().numpy()
    print(f"  Embedding matrix shape: {wte.shape}")

    # ── Per-lag aggregation ─────────────────────────────────────────────────────
    # lag_stats[lag] = list of delta values (orphic_sim − shadow_sim)
    lag_stats: dict[int, list[float]] = {lag: [] for lag in range(1, WINDOW + 1)}

    # Era-level: era → list of delta values (all lags pooled)
    era_stats: dict[str, list[float]] = defaultdict(list)

    # S2-bucket: bucket_label → list of delta values
    s2_buckets: dict[str, list[float]] = defaultdict(list)

    # Direction counts: orphic (delta>0) vs echo (delta<0) per lag
    direction: dict[int, dict[str, int]] = {
        lag: {"orphic": 0, "echo": 0, "tie": 0} for lag in range(1, WINDOW + 1)
    }

    skipped_no_shadow = 0
    skipped_no_aftermath = 0
    total_events = 0

    for text in corpus:
        era = text["metadata"].get("era", "unknown") or "unknown"
        tokens = text["tokens"]
        n = len(tokens)

        for i, tok in enumerate(tokens):
            # Filter: must be high-S2, non-artifact
            if tok["s2"] < S2_THRESH:
                continue
            if tok.get("p_newline", 0.0) >= PNEWLINE_THRESH:
                continue
            if not is_content(tok["token"]):
                continue

            # Get embedding of the actual (surprise) token
            actual_id = tok_to_id(tok["token"], tokenizer)
            if actual_id is None:
                continue
            actual_emb = wte[actual_id]

            # Get embedding of the top-1 shadow (GPT-2's most likely prediction)
            alts = tok.get("alternatives", [])
            if not alts:
                skipped_no_shadow += 1
                continue
            shadow_tok = alts[0]["token"]
            shadow_id = tok_to_id(shadow_tok, tokenizer)
            if shadow_id is None:
                skipped_no_shadow += 1
                continue
            shadow_emb = wte[shadow_id]

            # S2 bucket for this event
            s2_val = tok["s2"]
            if s2_val < 5:
                bucket = "2–5"
            elif s2_val < 10:
                bucket = "5–10"
            elif s2_val < 20:
                bucket = "10–20"
            else:
                bucket = "20+"

            # Examine next WINDOW content tokens
            lag = 0
            j = i + 1
            aftermath_count = 0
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
                sim_orphic = cosine_sim(nxt_emb, actual_emb)
                sim_shadow = cosine_sim(nxt_emb, shadow_emb)
                delta = sim_orphic - sim_shadow

                lag_stats[lag].append(delta)
                era_stats[era].append(delta)
                s2_buckets[bucket].append(delta)

                if delta > 0.001:
                    direction[lag]["orphic"] += 1
                elif delta < -0.001:
                    direction[lag]["echo"] += 1
                else:
                    direction[lag]["tie"] += 1
                aftermath_count += 1

            if aftermath_count == 0:
                skipped_no_aftermath += 1
            else:
                total_events += 1

    print(f"\nTotal high-S2 events processed: {total_events}")
    print(f"  Skipped (no shadow token): {skipped_no_shadow}")
    print(f"  Skipped (no aftermath):    {skipped_no_aftermath}")

    # ── Summarize results ───────────────────────────────────────────────────────
    lag_summary = {}
    for lag in range(1, WINDOW + 1):
        vals = lag_stats[lag]
        if not vals:
            continue
        d = direction[lag]
        total_d = d["orphic"] + d["echo"] + d["tie"]
        lag_summary[lag] = {
            "n": len(vals),
            "mean_delta": round(statistics.mean(vals), 5),
            "median_delta": round(statistics.median(vals), 5),
            "pct_orphic": round(100 * d["orphic"] / total_d, 1) if total_d else 0,
            "pct_echo":   round(100 * d["echo"]   / total_d, 1) if total_d else 0,
        }

    era_summary = {}
    for era, vals in era_stats.items():
        if len(vals) < 20:
            continue
        era_summary[era] = {
            "n": len(vals),
            "mean_delta": round(statistics.mean(vals), 5),
            "pct_orphic": round(100 * sum(1 for v in vals if v > 0.001) / len(vals), 1),
        }

    bucket_summary = {}
    for bkt, vals in s2_buckets.items():
        if not vals:
            continue
        bucket_summary[bkt] = {
            "n": len(vals),
            "mean_delta": round(statistics.mean(vals), 5),
            "pct_orphic": round(100 * sum(1 for v in vals if v > 0.001) / len(vals), 1),
        }

    results = {
        "meta": {
            "corpus_size": len(corpus),
            "total_events": total_events,
            "s2_threshold": S2_THRESH,
            "window": WINDOW,
        },
        "lag_summary": lag_summary,
        "era_summary": era_summary,
        "s2_bucket_summary": bucket_summary,
    }

    OUT_PATH.parent.mkdir(exist_ok=True)
    with open(OUT_PATH, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {OUT_PATH}")

    # ── Print summary ───────────────────────────────────────────────────────────
    print("\n=== LAG SUMMARY ===")
    print(f"{'Lag':>4}  {'N':>6}  {'Mean Δ':>9}  {'Orphic%':>8}  {'Echo%':>7}")
    for lag, s in sorted(lag_summary.items()):
        print(f"  {lag:>2}  {s['n']:>6}  {s['mean_delta']:>+9.5f}  {s['pct_orphic']:>7.1f}%  {s['pct_echo']:>6.1f}%")

    print("\n=== BY S2 BUCKET ===")
    for bkt in ["2–5", "5–10", "10–20", "20+"]:
        s = bucket_summary.get(bkt, {})
        if s:
            print(f"  S2 {bkt:>6}: mean Δ={s['mean_delta']:+.5f}  orphic={s['pct_orphic']:.1f}%  n={s['n']}")

    print("\n=== TOP ERAS BY ORPHIC TENDENCY ===")
    sorted_eras = sorted(era_summary.items(), key=lambda x: -x[1]["mean_delta"])
    for era, s in sorted_eras[:10]:
        print(f"  {era:<30} mean Δ={s['mean_delta']:+.5f}  orphic={s['pct_orphic']:.1f}%  n={s['n']}")

    print("\n=== BOTTOM ERAS (echo tendency) ===")
    for era, s in sorted_eras[-10:]:
        print(f"  {era:<30} mean Δ={s['mean_delta']:+.5f}  orphic={s['pct_orphic']:.1f}%  n={s['n']}")


if __name__ == "__main__":
    run()
