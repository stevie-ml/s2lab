# Q2/Q1 Strategy Taxonomy: Confident-Mismatch vs. Ambiguous-Surprise Poetics
**Date:** 2026-12-16  
**Experiment:** `experiments/q2_q1_strategy_taxonomy.py`  
**Corpus:** 498 English-language poems  
**Companion to:** `q2_lexicon_analysis.md`

---

## Summary Table

| Dimension | Q2 (Confident Mismatch) | Q1 (Ambiguous Surprise) |
|---|---|---|
| Mean S₂ | **+5.99** | +4.72 |
| Mean token length | **3.6 chars** | 4.7 chars |
| Content word rate | 60.4% | **90.0%** |
| Function word rate | **25.9%** | 6.4% |
| Top-alt was punctuation/WS | **32.6%** | 16.4% |
| Era examples | concrete, biblical, prose poetry | Victorian, Romantic, dramatic monologue |
| Poet examples | Reznikoff, Limón, Edson, Oliver | Pope, Donne, Tennyson, Keats, Hopkins |

---

## Key Canonical Examples

**Q2 — model was 97%+ confident, got completely wrong:**

| Token | S₂ | Model's top prediction (p) | Poem |
|---|---|---|---|
| `pour` | +27.7 | `'m` (p=0.997) | Bukowski — *Bluebird* |
| `jar` | +23.0 | `time` (p=0.784) | Lescure — *S+7: Genesis* |
| `riot` | +22.7 | `may` (p=0.393) | Anon. — *Battle of Maldon* |
| `announcing` | +21.9 | `again` (p=0.742) | Oliver — *Wild Geese* |
| `Shut` | +21.3 | `And` (p=0.937) | Hardy — *Birds at Winter Nightfall* |
| `badly` | +20.6 | `glass` (p=0.836) | Bishop — *One Art* |

**Q1 — model was diffuse, poet still exceeded expectation:**

| Token | S₂ | Model's top prediction (p) | Poem |
|---|---|---|---|
| `Fun` | +18.9 | `little` (p=0.191) | Dickinson — *I felt a Funeral* |
| `gravy` | +18.4 | `by` (p=0.204) | Bentley — *Sir Humphrey Davy* |
| `ecstasy` | +16.7 | `had` (p=0.129) | Hulme — *The Embankment* |
| `indoors` | +16.4 | `the` (p=0.244) | Edson — *The Fall* |
| `Hours` | +16.3 | `heart` (p=0.095) | Tennyson — *Tithonus* |

The contrast is striking: Q2 examples ("pour", "riot", "Shut") sound like bold interruptions of syntax. Q1 examples ("Fun", "ecstasy", "indoors") sound like exotic choices in an already complex space.

---

## Era-Level Findings

Median Q2/Q1 ratio across all eras: **0.73** — most eras show more Q1 than Q2 surprise.  
Eras above 1.0 (Q2-dominant) represent a minority but a theoretically important one.

The **concrete poetry** result (Q2/Q1=3.73) stands alone. Concrete poems have been structurally stripped of normal sentence grammar, so every word position is "highly constrained" from GPT-2's point of view — it can't build a syntactic prediction tree — and every actual word exceeds that prediction.

---

## Finding

The Q2/Q1 ratio is a one-number summary of a poet's "surprise strategy." A high ratio means: **I work in simple frames and bet on content**; a low ratio means: **I work in complex frames where even the structure is uncertain**. Neither strategy produces higher mean S₂ — Q2 tokens have higher average S₂ (+5.99 vs. +4.72) but Q1 poets like Hopkins and Keats have globally high S₂ too.

The two strategies are **structurally different modes of deviance**, not a quality spectrum. A digital literary scholar using S₂ to characterize a corpus should report Q2/Q1 ratio alongside mean S₂.
