"""
Orphic Seed Catalog: Which Specific High-S2 Tokens Are Genuinely Orphic?

Research question:
  The orphic_trajectory.py experiment found that after a high-S2 token,
  subsequent vocabulary is on average closer to the shadow word than to
  the surprise token (the "echo" pattern dominates overall).

  But the aggregate masks heterogeneity. SOME high-S2 tokens are genuinely
  orphic: they pull subsequent language into their own semantic field.

  This experiment catalogs WHICH tokens are orphic seeds vs. echo surprises,
  then looks for patterns:
  - What POS / semantic category do orphic seeds belong to?
  - Do orphic seeds cluster in certain eras or poets?
  - Is there a frequency/abstractness signature?
  - What are GPT-2's suppressed alternatives at orphic seed positions?

Method:
  For each high-S2 token T at position t (S2 ≥ 2.0, non-artifact):
    - Compute delta(k) = cos(aftermath_k, actual) - cos(aftermath_k, shadow)
      for k = 1..5 content tokens after T
    - mean_delta for this token event = mean of delta(k) values
    - Orphic seed: mean_delta > 0
    - Echo token: mean_delta < 0

  Catalog the top orphic seeds and top echo tokens by mean_delta.
  Analyze patterns in both groups.

Builds on:
  - orphic_trajectory.py     (the aggregate orphic/echo finding)
  - straussian_gap_taxonomy.md (taxonomy of what GPT-2 suppresses)
  - signature_surprise_vocab.md (tokens that appear repeatedly as surprises)
"""

import sys, json, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import torch
import numpy as np
from transformers import GPT2LMHeadModel, GPT2TokenizerFast
from collections import defaultdict
import statistics

OUT_PATH = Path(__file__).parent.parent / "results" / "orphic_seed_catalog.json"

WINDOW = 5
S2_THRESH = 2.0
PNEWLINE_THRESH = 0.9
MIN_EVENTS = 3  # minimum events for a token to appear in token-level aggregation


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

    # Per-event records: list of dicts
    event_records = []

    # Per-token-type aggregation: canonical_token -> list of mean_deltas
    token_type_deltas: dict[str, list[float]] = defaultdict(list)
    # Per-token-type: also collect metadata for each event
    token_type_events: dict[str, list[dict]] = defaultdict(list)

    # Era-level orphic/echo tracking
    era_orphic: dict[str, dict] = defaultdict(lambda: {"orphic": 0, "echo": 0, "events": []})

    # Poet-level
    poet_orphic: dict[str, dict] = defaultdict(lambda: {"orphic": 0, "echo": 0})

    total_events = 0
    skipped = 0

    for text in corpus:
        era = text["metadata"].get("era", "unknown") or "unknown"
        author = text["metadata"].get("author", "Unknown") or "Unknown"
        title = text["metadata"].get("title", "") or ""
        tokens = text["tokens"]
        n = len(tokens)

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
            canonical = tok["token"].strip().lower()

            event_records.append({
                "token": tok["token"].strip(),
                "canonical": canonical,
                "s2": round(tok["s2"], 3),
                "shadow": shadow_tok.strip(),
                "shadow_prob": round(alts[0].get("prob", 0), 4),
                "mean_delta": round(mean_delta, 5),
                "is_orphic": is_orphic,
                "era": era,
                "author": author,
                "title": title,
                "token_pos": i,
                "n_tokens": n,
                "relative_pos": round(i / n, 3),
            })

            token_type_deltas[canonical].append(mean_delta)
            token_type_events[canonical].append({
                "s2": tok["s2"],
                "mean_delta": mean_delta,
                "shadow": shadow_tok.strip(),
                "era": era,
                "author": author,
            })

            if is_orphic:
                era_orphic[era]["orphic"] += 1
                poet_orphic[author]["orphic"] += 1
            else:
                era_orphic[era]["echo"] += 1
                poet_orphic[author]["echo"] += 1

            total_events += 1

    print(f"\nTotal events processed: {total_events} ({skipped} skipped)")
    pct_orphic = 100 * sum(1 for e in event_records if e["is_orphic"]) / len(event_records)
    print(f"Overall orphic rate: {pct_orphic:.1f}%")

    # ── Token-type aggregation ──────────────────────────────────────────────────
    token_summary = []
    for token, deltas in token_type_deltas.items():
        if len(deltas) < MIN_EVENTS:
            continue
        mean_d = statistics.mean(deltas)
        pct_orph = 100 * sum(1 for d in deltas if d > 0) / len(deltas)
        events = token_type_events[token]
        mean_s2 = statistics.mean(e["s2"] for e in events)
        # most common shadow word for this token
        shadow_counts: dict[str, int] = defaultdict(int)
        for e in events:
            shadow_counts[e["shadow"]] += 1
        top_shadow = max(shadow_counts, key=shadow_counts.get)
        # era distribution
        era_counts: dict[str, int] = defaultdict(int)
        for e in events:
            era_counts[e["era"]] += 1
        top_era = max(era_counts, key=era_counts.get)

        token_summary.append({
            "token": token,
            "n_events": len(deltas),
            "mean_delta": round(mean_d, 5),
            "pct_orphic": round(pct_orph, 1),
            "mean_s2": round(mean_s2, 2),
            "top_shadow": top_shadow,
            "top_era": top_era,
        })

    token_summary.sort(key=lambda x: -x["mean_delta"])

    # Top 20 orphic seeds (most reliably orphic)
    orphic_seeds = token_summary[:20]
    # Top 20 echo tokens (most reliably echo)
    echo_tokens = sorted(token_summary, key=lambda x: x["mean_delta"])[:20]

    # ── Era-level orphic rates ──────────────────────────────────────────────────
    era_rates = []
    for era, d in era_orphic.items():
        total = d["orphic"] + d["echo"]
        if total < 10:
            continue
        era_rates.append({
            "era": era,
            "pct_orphic": round(100 * d["orphic"] / total, 1),
            "n": total,
        })
    era_rates.sort(key=lambda x: -x["pct_orphic"])

    # ── Poet-level orphic rates ─────────────────────────────────────────────────
    poet_rates = []
    for poet, d in poet_orphic.items():
        total = d["orphic"] + d["echo"]
        if total < 10:
            continue
        poet_rates.append({
            "poet": poet,
            "pct_orphic": round(100 * d["orphic"] / total, 1),
            "n": total,
        })
    poet_rates.sort(key=lambda x: -x["pct_orphic"])

    # ── Position analysis: does orphic rate vary with relative poem position? ───
    position_buckets: dict[str, dict] = defaultdict(lambda: {"orphic": 0, "echo": 0})
    for e in event_records:
        rp = e["relative_pos"]
        if rp < 0.1:
            bucket = "opening (0-10%)"
        elif rp < 0.25:
            bucket = "early (10-25%)"
        elif rp < 0.5:
            bucket = "middle-early (25-50%)"
        elif rp < 0.75:
            bucket = "middle-late (50-75%)"
        elif rp < 0.9:
            bucket = "late (75-90%)"
        else:
            bucket = "closing (90-100%)"
        if e["is_orphic"]:
            position_buckets[bucket]["orphic"] += 1
        else:
            position_buckets[bucket]["echo"] += 1

    position_summary = []
    bucket_order = [
        "opening (0-10%)", "early (10-25%)", "middle-early (25-50%)",
        "middle-late (50-75%)", "late (75-90%)", "closing (90-100%)"
    ]
    for bkt in bucket_order:
        d = position_buckets[bkt]
        total = d["orphic"] + d["echo"]
        if total == 0:
            continue
        position_summary.append({
            "position": bkt,
            "pct_orphic": round(100 * d["orphic"] / total, 1),
            "n": total,
        })

    # ── S2-conditioned orphic rate ──────────────────────────────────────────────
    s2_buckets_summary = []
    for bkt_name, s2_min, s2_max in [("2–5", 2, 5), ("5–10", 5, 10), ("10–20", 10, 20), ("20+", 20, 9999)]:
        sub = [e for e in event_records if s2_min <= e["s2"] < s2_max]
        if not sub:
            continue
        pct_orph = 100 * sum(1 for e in sub if e["is_orphic"]) / len(sub)
        mean_d = statistics.mean(e["mean_delta"] for e in sub)
        s2_buckets_summary.append({
            "s2_range": bkt_name,
            "n": len(sub),
            "pct_orphic": round(pct_orph, 1),
            "mean_delta": round(mean_d, 5),
        })

    # ── Save results ────────────────────────────────────────────────────────────
    results = {
        "meta": {
            "corpus_size": len(corpus),
            "total_events": total_events,
            "s2_threshold": S2_THRESH,
            "window": WINDOW,
            "overall_pct_orphic": round(pct_orphic, 1),
        },
        "orphic_seeds": orphic_seeds,
        "echo_tokens": echo_tokens,
        "era_orphic_rates": era_rates,
        "poet_orphic_rates": poet_rates[:30],
        "position_analysis": position_summary,
        "s2_conditioned": s2_buckets_summary,
    }

    OUT_PATH.parent.mkdir(exist_ok=True)
    with open(OUT_PATH, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {OUT_PATH}")

    # ── Print summary ───────────────────────────────────────────────────────────
    print("\n=== TOP ORPHIC SEED TOKENS (mean_delta > 0 most reliably) ===")
    print(f"{'Token':<20}  {'N':>5}  {'MeanΔ':>8}  {'Orphic%':>8}  {'MeanS2':>8}  {'Top shadow':<15}  Top era")
    for t in orphic_seeds[:15]:
        print(f"  {t['token']:<18}  {t['n_events']:>5}  {t['mean_delta']:>+8.5f}  {t['pct_orphic']:>7.1f}%  {t['mean_s2']:>8.2f}  {t['top_shadow']:<15}  {t['top_era']}")

    print("\n=== TOP ECHO TOKENS (most reliably echo) ===")
    print(f"{'Token':<20}  {'N':>5}  {'MeanΔ':>8}  {'Orphic%':>8}  {'MeanS2':>8}  {'Top shadow':<15}  Top era")
    for t in echo_tokens[:15]:
        print(f"  {t['token']:<18}  {t['n_events']:>5}  {t['mean_delta']:>+8.5f}  {t['pct_orphic']:>7.1f}%  {t['mean_s2']:>8.2f}  {t['top_shadow']:<15}  {t['top_era']}")

    print("\n=== ERA ORPHIC RATES (top/bottom 8) ===")
    for r in era_rates[:8]:
        print(f"  {r['era']:<30}  {r['pct_orphic']:>5.1f}% orphic  (n={r['n']})")
    print("  ...")
    for r in era_rates[-8:]:
        print(f"  {r['era']:<30}  {r['pct_orphic']:>5.1f}% orphic  (n={r['n']})")

    print("\n=== POSITION ANALYSIS ===")
    for r in position_summary:
        print(f"  {r['position']:<35}  {r['pct_orphic']:>5.1f}% orphic  (n={r['n']})")

    print("\n=== S2-CONDITIONED ORPHIC RATE ===")
    for r in s2_buckets_summary:
        print(f"  S2 {r['s2_range']:>6}  {r['pct_orphic']:>5.1f}% orphic  mean_delta={r['mean_delta']:+.5f}  n={r['n']}")


if __name__ == "__main__":
    run()
