"""
POS S₂ Deep Analysis
======================
Extends the basic syntactic-position finding from researcher.py:
  - S₂ by POS category, broken down by era and author
  - The "POS budget" question: do poets who maximize S₂ on nouns spend less on adjectives?
  - Identification of the highest-S₂ adjectives and nouns by era
  - Detection of POS-category surprises: tokens where the CHOSEN pos-category differs
    from the MODEL'S expected pos-category (the most-probable alternative)

Requires: NLTK with averaged_perceptron_tagger_eng and punkt_tab downloaded.
"""

import sys, os, json, statistics
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import nltk
nltk.pathsec.ALLOW_PROXIED_FETCH = True

# ── POS mapping ──────────────────────────────────────────────────────────────
_PENN_TO_CAT = {
    "NN": "NOUN", "NNS": "NOUN", "NNP": "NOUN", "NNPS": "NOUN",
    "VB": "VERB", "VBD": "VERB", "VBG": "VERB", "VBN": "VERB",
    "VBP": "VERB", "VBZ": "VERB",
    "MD": "AUX",
    "JJ": "ADJ", "JJR": "ADJ", "JJS": "ADJ",
    "RB": "ADV", "RBR": "ADV", "RBS": "ADV",
    "DT": "DET",
    "IN": "PREP",
    "CC": "CONJ",
    "PRP": "PRON", "PRP$": "PRON", "WP": "PRON", "WP$": "PRON",
    ".": "PUNCT", ",": "PUNCT", ":": "PUNCT", "``": "PUNCT", "''": "PUNCT",
    "-LRB-": "PUNCT", "-RRB-": "PUNCT",
    "CD": "NUM",
    "EX": "OTHER", "FW": "OTHER", "LS": "OTHER",
    "PDT": "DET", "POS": "OTHER", "RP": "PREP",
    "SYM": "PUNCT", "TO": "PREP",
    "UH": "OTHER", "WDT": "DET", "WRB": "ADV",
}

CONTENT_POS = {"NOUN", "VERB", "ADJ", "ADV"}
FUNCTION_POS = {"DET", "PREP", "CONJ", "AUX", "PRON"}

ERA_ORDER = [
    "ancient", "biblical", "old_english", "medieval",
    "renaissance", "neoclassical", "romantic",
    "victorian", "modernist", "mid_century",
    "harlem_renaissance", "language", "new_york_school",
    "confessional", "deep_image", "postcolonial",
    "contemporary", "oulipo", "surrealist", "prose_poetry",
    "experimental", "haiku",
]


def tag_text(text: str):
    """Return list of (word, broad_cat) pairs via NLTK."""
    try:
        tokens = nltk.word_tokenize(text)
        tagged = nltk.pos_tag(tokens)
        return [(w, _PENN_TO_CAT.get(t, "OTHER")) for w, t in tagged]
    except Exception:
        return []


def align_tokens_to_gpt2(gpt2_tokens: list[str], pos_pairs: list[tuple]) -> list[str]:
    """
    Map GPT-2 BPE tokens to NLTK-derived POS categories.
    Strategy: for each GPT-2 token, find the NLTK word whose span best overlaps.
    Returns a list of pos-cats (len == len(gpt2_tokens)).
    """
    # Reconstruct raw text from GPT-2 tokens (strip leading space marker)
    gpt2_cleaned = [t.lstrip("Ġ").lstrip("▁") for t in gpt2_tokens]
    # Build offsets for the reconstructed text
    # GPT-2 uses a leading-space convention: Ġword means " word"
    text_parts = []
    for t in gpt2_tokens:
        if t.startswith("Ġ") or t.startswith("▁"):
            text_parts.append(" " + t[1:])
        else:
            text_parts.append(t)
    reconstructed = "".join(text_parts)
    # Build character offsets for each GPT-2 token
    offsets = []
    pos_cursor = 0
    for part in text_parts:
        offsets.append((pos_cursor, pos_cursor + len(part)))
        pos_cursor += len(part)
    # Build character offsets for NLTK words in reconstructed text
    word_spans = []
    cursor = 0
    for word, cat in pos_pairs:
        idx = reconstructed.lower().find(word.lower(), cursor)
        if idx == -1:
            # fallback: just use current cursor
            word_spans.append((cat, cursor, cursor + len(word)))
        else:
            word_spans.append((cat, idx, idx + len(word)))
            cursor = idx + len(word)
    # Assign POS to each GPT-2 token by overlap
    result = []
    for ts, te in offsets:
        best = "OTHER"
        best_overlap = 0
        for cat, ws, we in word_spans:
            overlap = min(te, we) - max(ts, ws)
            if overlap > best_overlap:
                best_overlap = overlap
                best = cat
        result.append(best)
    return result


def load_results():
    path = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                        "results", "corpus_results.json")
    with open(path) as f:
        return json.load(f)


def run():
    results = load_results()
    # Only English, non-control
    poems = [
        r for r in results
        if r["metadata"].get("language", "en") == "en"
        and r["metadata"].get("era") != "control"
    ]
    control = [
        r for r in results
        if r["metadata"].get("era") == "control"
        and r["metadata"].get("language", "en") == "en"
    ]
    print(f"Loaded {len(poems)} English poems + {len(control)} control texts")

    # ── 1. Build per-token POS labels ───────────────────────────────────────
    # For each poem: tag with NLTK, map to GPT-2 token positions,
    # then collect (pos, s2, surprisal, entropy) per token (artifact-filtered).

    # era → pos → [s2 values]
    era_pos_s2 = defaultdict(lambda: defaultdict(list))
    # poet → pos → [s2 values]
    poet_pos_s2 = defaultdict(lambda: defaultdict(list))
    # (era, pos) → [(token_text, s2)] for top tokens
    era_pos_tokens = defaultdict(list)

    global_poetry = defaultdict(list)   # pos → [s2]
    global_prose  = defaultdict(list)   # pos → [s2]

    # Also track: for each era, avg s2 per content vs function
    era_content_s2 = defaultdict(list)
    era_function_s2 = defaultdict(list)
    poet_content_s2 = defaultdict(list)
    poet_function_s2 = defaultdict(list)

    def process_corpus(corpus, label_dict_pos, label_dict_content,
                       label_dict_function, label_dict_tokens, is_poetry):
        for r in corpus:
            meta = r["metadata"]
            era = meta.get("era", "unknown")
            author = meta.get("author", "unknown")
            tokens = r.get("tokens", [])
            text = meta.get("text", "")
            if not text:
                # reconstruct from token strings
                text = "".join(t["token"] for t in tokens)
            pos_pairs = tag_text(text)
            tok_strings = [t["token"] for t in tokens]
            pos_labels = align_tokens_to_gpt2(tok_strings, pos_pairs)
            for tok, pos in zip(tokens, pos_labels):
                p_nl = tok.get("p_newline", 0.0)
                if p_nl >= 0.9:
                    continue  # artifact filter
                s2 = tok.get("s2", 0.0)
                tok_text = tok.get("token", "").strip()
                if is_poetry:
                    global_poetry[pos].append(s2)
                    label_dict_pos[era][pos].append(s2)
                    poet_pos_s2[author][pos].append(s2)
                    if pos in CONTENT_POS:
                        label_dict_content[era].append(s2)
                        poet_content_s2[author].append(s2)
                    elif pos in FUNCTION_POS:
                        label_dict_function[era].append(s2)
                        poet_function_s2[author].append(s2)
                    if tok_text:
                        label_dict_tokens[(era, pos)].append((tok_text, s2))
                else:
                    global_prose[pos].append(s2)

    process_corpus(poems, era_pos_s2, era_content_s2, era_function_s2,
                   era_pos_tokens, True)
    process_corpus(control, defaultdict(lambda: defaultdict(list)),
                   defaultdict(list), defaultdict(list),
                   defaultdict(list), False)

    # ── 2. Compute summaries ─────────────────────────────────────────────────
    CATS = ["NOUN", "VERB", "ADJ", "ADV", "DET", "PREP", "CONJ", "PRON", "PUNCT"]

    # 2a. Global poetry vs. prose
    print("\n=== Global POS S₂: Poetry vs Prose ===")
    rows = []
    for cat in CATS:
        pv = global_poetry.get(cat, [])
        pr = global_prose.get(cat, [])
        if len(pv) < 10 or len(pr) < 3:
            continue
        pm = statistics.mean(pv)
        prm = statistics.mean(pr)
        rows.append((cat, pm, prm, pm - prm, len(pv)))
        print(f"  {cat:6s}: poetry={pm:+.3f} (n={len(pv):5d})  prose={prm:+.3f}  Δ={pm-prm:+.3f}")

    # 2b. Per-era S₂ for ADJ and NOUN (the two highest-gap categories)
    print("\n=== Per-Era ADJ S₂ ===")
    era_adj = {}
    for era, pos_map in sorted(era_pos_s2.items()):
        adj_vals = pos_map.get("ADJ", [])
        noun_vals = pos_map.get("NOUN", [])
        verb_vals = pos_map.get("VERB", [])
        if len(adj_vals) >= 10:
            era_adj[era] = (statistics.mean(adj_vals), len(adj_vals),
                            statistics.mean(noun_vals) if noun_vals else 0.0,
                            statistics.mean(verb_vals) if verb_vals else 0.0)
    for era, (adj_m, adj_n, noun_m, verb_m) in sorted(
            era_adj.items(), key=lambda x: -x[1][0]):
        print(f"  {era:25s}: ADJ={adj_m:+.3f} (n={adj_n:4d})  NOUN={noun_m:+.3f}  VERB={verb_m:+.3f}")

    # 2c. Top high-S₂ adjectives by era
    print("\n=== Top High-S₂ Adjectives by Era ===")
    for era in ERA_ORDER:
        toks = era_pos_tokens.get((era, "ADJ"), [])
        if not toks:
            continue
        # Aggregate by token_text
        token_vals = defaultdict(list)
        for t, s in toks:
            token_vals[t.lower()].append(s)
        top = sorted(
            [(t, statistics.mean(v), len(v)) for t, v in token_vals.items() if len(v) >= 2],
            key=lambda x: -x[1]
        )[:5]
        if top:
            tops = "  ".join(f"{t}({m:+.1f})" for t, m, n in top)
            print(f"  {era:20s}: {tops}")

    # 2d. POS budget analysis: content vs. function tradeoff
    print("\n=== POS Budget: Content vs Function S₂ per Poet ===")
    poet_budget = {}
    for poet in sorted(poet_content_s2.keys()):
        content_vals = poet_content_s2[poet]
        function_vals = poet_function_s2[poet]
        if len(content_vals) < 20 and len(function_vals) < 20:
            continue
        cm = statistics.mean(content_vals) if content_vals else 0.0
        fm = statistics.mean(function_vals) if function_vals else 0.0
        poet_budget[poet] = (cm, fm, len(content_vals) + len(function_vals))

    # Sort by content - function gap
    for poet, (cm, fm, n) in sorted(
            poet_budget.items(), key=lambda x: -(x[1][0] - x[1][1])):
        if n < 100:
            continue
        gap = cm - fm
        print(f"  {poet:35s}: content={cm:+.3f}  func={fm:+.3f}  gap={gap:+.3f}  n={n}")

    # ── 3. Compile output dict ───────────────────────────────────────────────
    output = {
        "global_poetry_prose": rows,
        "per_era_adj_noun_verb": {
            era: {"adj": adj_m, "adj_n": adj_n, "noun": noun_m, "verb": verb_m}
            for era, (adj_m, adj_n, noun_m, verb_m) in era_adj.items()
        },
        "top_adj_by_era": {
            era: sorted(
                [(t, statistics.mean(v), len(v))
                 for t, v in {
                     tok.lower(): [s for tok2, s in era_pos_tokens.get((era, "ADJ"), [])
                                   if tok2.lower() == tok.lower()]
                     for tok, _ in era_pos_tokens.get((era, "ADJ"), [])
                 }.items() if len(v) >= 2],
                key=lambda x: -x[1]
            )[:8]
            for era in ERA_ORDER
            if era_pos_tokens.get((era, "ADJ"))
        },
        "poet_budget": {
            poet: {"content_s2": cm, "function_s2": fm,
                   "gap": cm - fm, "n_tokens": n}
            for poet, (cm, fm, n) in poet_budget.items()
            if n >= 100
        },
    }
    return output


if __name__ == "__main__":
    out = run()
    outpath = os.path.join(os.path.dirname(os.path.dirname(__file__)),
                           "results", "pos_s2_deep_analysis.json")
    with open(outpath, "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nResults saved to {outpath}")
