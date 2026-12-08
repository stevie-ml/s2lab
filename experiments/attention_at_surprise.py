"""
Experiment: Attention Patterns at High-S₂ Moments

Research question: When poets generate high surprise (high S₂), does GPT-2
attend more to distant context (long-range) or nearby context (local)?

Hypothesis: High-S₂ tokens may correspond to violations of:
  (a) LOCAL expectations: the model looked closely nearby and was wrong →
      short attention centroid distance
  (b) LONG-RANGE dependencies: the model drew on distant context,
      committed confidently to a prediction, and was wrong →
      long attention centroid distance

We measure: for each token, the "attention centroid" = average position
(in tokens back) weighted by attention weight across all heads and layers.
Then we compare centroid distances at high-S₂ vs low-S₂ vs negative-S₂ moments.

Also: does attention centroid distance correlate with S₂ value?

Method:
  - Load GPT-2 with output_attentions=True
  - For 20 poems from corpus, compute S₂ AND attention patterns
  - For each token: attention centroid = sum_j (j * avg_attn[i,j]) / (i+1)
    where j ranges over past positions
  - Classify tokens: high_S2 (>2), moderate (0 to 2), low (<0)
  - Compare avg centroid distance across classes
"""

import sys
import os
import json
import torch
import torch.nn.functional as F
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from corpus.poems import POEMS
from transformers import AutoModelForCausalLM, AutoTokenizer

RESULTS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                            "results", "attention_at_surprise.json")


def load_model():
    tokenizer = AutoTokenizer.from_pretrained("gpt2")
    model = AutoModelForCausalLM.from_pretrained("gpt2", output_attentions=True)
    model.eval()
    vocab_size = len(tokenizer)
    nl_ids = torch.tensor(
        [i for i in range(vocab_size) if tokenizer.decode([i]).strip("\r\n") == ""],
        dtype=torch.long
    )
    return model, tokenizer, nl_ids


def analyze_with_attention(text, model, tokenizer, nl_ids):
    """
    Returns list of dicts: {token, s2, surprisal, entropy,
                             attn_centroid_norm, attn_centroid_abs,
                             p_newline, is_artifact}
    attn_centroid_norm: fraction of sequence looked back (0=look at self, 1=look at beginning)
    attn_centroid_abs: mean tokens back (absolute distance)
    """
    input_ids = tokenizer.encode(text, return_tensors="pt")
    tokens = [tokenizer.decode([t]) for t in input_ids[0]]
    n = len(tokens)

    with torch.no_grad():
        outputs = model(input_ids, output_attentions=True)

    logits = outputs.logits[0]  # [n, vocab]
    attentions = outputs.attentions  # list of 12 tensors each [1, 12, n, n]

    # Average across all layers and all heads → [n, n]
    # attentions[layer][0, head, query, key]
    avg_attn = torch.stack([a[0].mean(dim=0) for a in attentions]).mean(dim=0)  # [n, n]

    p_newline = torch.zeros(n)
    if nl_ids is not None and len(nl_ids) > 0:
        probs = F.softmax(logits, dim=-1)
        p_newline = probs[:, nl_ids].sum(dim=-1)

    results = []
    for i in range(1, n):
        log_probs = F.log_softmax(logits[i - 1], dim=-1)
        probs = log_probs.exp()

        actual_id = input_ids[0][i].item()
        surprisal = -log_probs[actual_id].item()
        entropy = -(probs * log_probs).sum().item()
        s2 = surprisal - entropy

        is_artifact = p_newline[i - 1].item() > 0.9

        # Attention centroid for position i (how far back does GPT-2 look?)
        # avg_attn[i, :i+1] = attention weights for token i over all prior tokens (causal)
        attn_i = avg_attn[i, :i + 1]  # [i+1] — includes self
        positions = torch.arange(i + 1, dtype=torch.float)
        # distance back: i - position
        distances_back = i - positions
        attn_centroid_abs = (attn_i * distances_back).sum().item() / (attn_i.sum().item() + 1e-9)
        # normalize by sequence length so far
        attn_centroid_norm = attn_centroid_abs / (i + 1e-9)

        results.append({
            "token": tokens[i],
            "position": i,
            "s2": s2,
            "surprisal": surprisal,
            "entropy": entropy,
            "attn_centroid_abs": attn_centroid_abs,
            "attn_centroid_norm": attn_centroid_norm,
            "p_newline": p_newline[i - 1].item(),
            "is_artifact": is_artifact,
        })
    return results


def run():
    model, tokenizer, nl_ids = load_model()

    # Select diverse poems: 25 poems spanning eras, lengths, styles
    target_eras = {
        "romantic", "19th_century", "modernist", "imagist", "objectivist",
        "beat", "confessional", "victorian", "contemporary", "haiku",
        "new_york_school", "language", "surrealist", "metaphysical", "ballad"
    }
    selected = []
    seen_eras = {}
    for p in POEMS:
        era = p.get("era", "")
        lang = p.get("language", "en")
        if lang != "en":
            continue
        if era in target_eras:
            if era not in seen_eras:
                seen_eras[era] = 0
            if seen_eras[era] < 2:
                selected.append(p)
                seen_eras[era] += 1
        if len(selected) >= 30:
            break

    print(f"Analyzing {len(selected)} poems for attention patterns...")

    all_tokens = []
    poem_results = []

    for p in selected:
        print(f"  → {p['author']}: {p['title']}")
        try:
            tokens = analyze_with_attention(p["text"], model, tokenizer, nl_ids)
            for t in tokens:
                t["poem"] = p["title"]
                t["author"] = p["author"]
                t["era"] = p.get("era", "")
            all_tokens.extend(tokens)

            # Per-poem summary
            clean = [t for t in tokens if not t["is_artifact"]]
            if clean:
                avg_s2 = sum(t["s2"] for t in clean) / len(clean)
                avg_centroid = sum(t["attn_centroid_norm"] for t in clean) / len(clean)
                high_s2 = [t for t in clean if t["s2"] > 2.0]
                low_s2 = [t for t in clean if t["s2"] < 0]
                poem_results.append({
                    "title": p["title"],
                    "author": p["author"],
                    "era": p.get("era", ""),
                    "avg_s2": avg_s2,
                    "avg_centroid_norm": avg_centroid,
                    "n_tokens": len(clean),
                    "n_high_s2": len(high_s2),
                    "avg_centroid_at_high_s2": (
                        sum(t["attn_centroid_norm"] for t in high_s2) / len(high_s2)
                        if high_s2 else None
                    ),
                    "avg_centroid_at_low_s2": (
                        sum(t["attn_centroid_norm"] for t in low_s2) / len(low_s2)
                        if low_s2 else None
                    ),
                })
        except Exception as e:
            print(f"    ERROR: {e}")
            continue

    # Aggregate analysis
    clean_all = [t for t in all_tokens if not t["is_artifact"]]

    high_s2_tokens = [t for t in clean_all if t["s2"] > 2.0]
    mod_s2_tokens = [t for t in clean_all if 0 <= t["s2"] <= 2.0]
    neg_s2_tokens = [t for t in clean_all if t["s2"] < 0]

    def avg(lst, key):
        vals = [t[key] for t in lst if t[key] is not None]
        return sum(vals) / len(vals) if vals else None

    aggregate = {
        "n_total_tokens": len(clean_all),
        "high_s2_centroid_norm": avg(high_s2_tokens, "attn_centroid_norm"),
        "mod_s2_centroid_norm": avg(mod_s2_tokens, "attn_centroid_norm"),
        "neg_s2_centroid_norm": avg(neg_s2_tokens, "attn_centroid_norm"),
        "high_s2_centroid_abs": avg(high_s2_tokens, "attn_centroid_abs"),
        "mod_s2_centroid_abs": avg(mod_s2_tokens, "attn_centroid_abs"),
        "neg_s2_centroid_abs": avg(neg_s2_tokens, "attn_centroid_abs"),
        "n_high": len(high_s2_tokens),
        "n_mod": len(mod_s2_tokens),
        "n_neg": len(neg_s2_tokens),
    }

    # Correlation: s2 vs attn_centroid_norm
    s2_vals = [t["s2"] for t in clean_all]
    cent_vals = [t["attn_centroid_norm"] for t in clean_all]
    n = len(s2_vals)
    if n > 1:
        mean_s2 = sum(s2_vals) / n
        mean_c = sum(cent_vals) / n
        cov = sum((s - mean_s2) * (c - mean_c) for s, c in zip(s2_vals, cent_vals)) / n
        std_s2 = (sum((s - mean_s2) ** 2 for s in s2_vals) / n) ** 0.5
        std_c = (sum((c - mean_c) ** 2 for c in cent_vals) / n) ** 0.5
        correlation = cov / (std_s2 * std_c + 1e-9)
        aggregate["s2_centroid_correlation"] = correlation

    output = {
        "date": datetime.now().isoformat(),
        "n_poems": len(poem_results),
        "aggregate": aggregate,
        "poem_results": poem_results,
        # Store top 20 high-S2 tokens with their centroid data
        "exemplary_high_s2": sorted(
            [t for t in high_s2_tokens],
            key=lambda x: x["s2"],
            reverse=True
        )[:20],
    }

    with open(RESULTS_PATH, "w") as f:
        json.dump(output, f, indent=2)

    print(f"\nAggregate results:")
    print(f"  High S₂ (>2.0) centroid_norm: {aggregate['high_s2_centroid_norm']:.4f} (n={aggregate['n_high']})")
    print(f"  Moderate S₂ (0-2) centroid_norm: {aggregate['mod_s2_centroid_norm']:.4f} (n={aggregate['n_mod']})")
    print(f"  Negative S₂ (<0) centroid_norm: {aggregate['neg_s2_centroid_norm']:.4f} (n={aggregate['n_neg']})")
    print(f"  S₂ / centroid correlation: {aggregate.get('s2_centroid_correlation', 'N/A'):.4f}")
    print(f"\nSaved to {RESULTS_PATH}")


if __name__ == "__main__":
    run()
