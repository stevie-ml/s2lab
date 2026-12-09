# Confidence Ambush vs. Field Leap: Two Paths to High S₂

**Date:** 2026-12-09  
**Experiment:** `experiments/confidence_ambush_vs_field_leap.py` → `results/confidence_ambush_vs_field_leap.json`  
**Corpus:** 490 English-language poems, 10,465 high-S₂ events (S₂ ≥ 3.0, artifact-filtered)

---

## Research Question

S₂ = surprisal − entropy. Any high-S₂ event can arise via two mechanically distinct routes:

- **TYPE I — Confidence Ambush (CA):** GPT-2 was *certain* (entropy < 3.0). The poet escaped a near-locked prediction. The model had almost all its probability on one token; the poet wrote something entirely different.
- **TYPE II — Field Leap (FL):** GPT-2 was *uncertain* (entropy ≥ 6.0). The poet not only exceeded a confused model but chose something outside even the broad spread of possibilities. The model was already undecided; the poet still managed to surprise it.
- **TYPE III — Mixed Strike (MS):** Moderate entropy (3.0–6.0). The standard case.

Do these types differ in character, and do poets/eras have systematic preferences for one over the other?

---

## Global Distribution

| Type | Count | % of events | Avg S₂ | Avg Surprisal | Avg Entropy | Avg Rank | Content% | Function% |
|---|---|---|---|---|---|---|---|---|
| **CA** (Confidence Ambush) | 983 | **9.4%** | **8.30** | 10.13 | 1.83 | 427 | 51% | **31%** |
| **MS** (Mixed Strike) | 2,983 | 28.5% | 6.57 | 11.32 | 4.74 | 620 | 66% | 22% |
| **FL** (Field Leap) | 6,499 | **62.1%** | 5.61 | **13.79** | **8.18** | **2,297** | **91%** | 5% |

**Three clear findings fall out immediately:**

### 1. Confidence Ambushes are rare but disproportionately powerful

Only 9.4% of high-S₂ events are CAs, yet they produce the highest average S₂ (8.30 vs 5.61 for FL). The paradox dissolves once you understand the arithmetic: S₂ = surprisal − entropy. When entropy is very low (avg 1.83), even moderate surprisal (avg 10.13) produces high S₂. The poet has "paid" for surprise in the most expensive currency — breaking a near-certainty.

GPT-2's average concentration on its top-1 prediction at CA moments: **84.2%**. The model was putting 84 cents of every probability dollar on one token. The poet spent the other 16 cents and went somewhere else entirely.

### 2. Field Leaps dominate but require the highest raw surprisal

FL events (62.1%) have the highest raw surprisal (avg 13.79 bits) but the *lowest* S₂ (avg 5.61) because entropy absorbs 8.18 bits of that surprisal. The poet is achieving a bigger raw jump, but the model was already uncertain, so the "cost" of the jump is partly pre-paid by entropy.

Average rank at FL: **2,297** — the actual token is ranked 2,297th in GPT-2's distribution. At CA, it's ranked 427th. This seems contradictory (CAs are rare and powerful but the actual rank is *lower*?), but it reflects the structure of the distribution: at a Confidence Ambush, GPT-2 has concentrated all probability at rank 1, so rank 427 is *incredibly far* from where probability lives. At a Field Leap, the probability spreads across thousands of tokens, so rank 2,297 is "merely" in the outer suburbs of a diffuse galaxy.

### 3. Function words are uniquely associated with Confidence Ambushes

At CA events, **31%** of tokens are function words (prepositions, conjunctions, articles, pronouns). At FL events, only **5%** are function words — 91% are content words. This is a striking asymmetry.

Interpretation: GPT-2 is most "confident" (low entropy) at positions that call for a function word — the syntactic glue holding the sentence together. When a poet substitutes a *different* function word, omits one, or inserts a content word at a syntactic junction, the model's certainty is violated. Function-word CAs are essentially **syntactic violations** — the poet has gone off the grammatical rails at the moment the model was most sure of the track.

Content words, by contrast, generate Field Leaps: GPT-2 is typically uncertain about which content word comes next (there are many plausible nouns/verbs/adjectives), so the poet can still surprise it, but only through a large raw jump.

---

## Era Analysis: Which Traditions Prefer Which Strategy?

| Era | CA% | MS% | FL% | CA/FL ratio | n events |
|---|---|---|---|---|---|
| **concrete** | 36.6% | 31.7% | 31.7% | **1.15** | 41 |
| found_poetry | 20.2% | 41.9% | 38.0% | 0.53 | 129 |
| song_lyrics | 22.4% | 34.3% | 43.3% | 0.52 | 67 |
| double_dactyl | 23.3% | 20.0% | 56.7% | 0.41 | 30 |
| objectivist | 18.0% | 33.8% | 48.2% | 0.37 | 139 |
| beat | 16.7% | 27.2% | 56.2% | 0.30 | 162 |
| oulipo | 15.0% | 27.1% | 57.9% | 0.26 | 240 |
| surrealist | 11.8% | 29.2% | 59.0% | 0.20 | 161 |
| fixed_form | 12.7% | 23.9% | 63.4% | 0.20 | 142 |
| contemporary | ~10% | ~30% | ~60% | ~0.17 | — |
| **romantic** | ~9% | — | — | ~0.17 | — |
| modernist | ~10% | — | — | ~0.16 | — |

**Concrete poetry is the only era where CA events outnumber or match FL events (CA/FL = 1.15).** This is counterintuitive but explicable: concrete poetry uses the simplest vocabulary and most conventional grammatical units, then violates specific structural expectations. It plays a game of maximum certainty → precise violation. Found poetry and song lyrics also have elevated CA ratios, for similar reasons: they use "pre-existing" language (legal documents, pop formulas) whose syntactic patterns are highly predictable.

Surrealist, Oulipo, fixed-form, and modernist poetry are dominated by Field Leaps (~60%), despite their formal constraints. The paradox: even when a formal constraint (rhyme, syllabic count) narrows the prediction space, the vocabulary of these traditions is so literary and rare that GPT-2 is always in "uncertain" territory at deviation points.

---

## Poet Analysis: Characteristic Strategies

### High CA/FL ratio (CA-dominant poets)

| Poet | CA% | MS% | FL% | CA/FL | n |
|---|---|---|---|---|---|
| Lawrence Ferlinghetti | 36.4% | 18.2% | 45.5% | **0.80** | 44 |
| Louis Zukofsky | 24.2% | 36.4% | 39.4% | 0.62 | 33 |
| Joy Harjo | 21.1% | 36.8% | 42.1% | 0.50 | 76 |
| Kamau Brathwaite | 24.2% | 27.3% | 48.5% | 0.50 | 33 |
| Marianne Moore | 20.1% | 35.1% | 44.8% | 0.45 | 154 |
| Gertrude Stein | 18.8% | 31.2% | 50.0% | 0.38 | 96 |

**Ferlinghetti** leads real poets with a CA/FL ratio of 0.80. His conversational, prosaic line — full of common words and direct syntax — sets up the conditions for Confidence Ambushes. GPT-2 "relaxes" into expected syntax, then Ferlinghetti deviates precisely. Joy Harjo, Kamau Brathwaite, and Marianne Moore share this feature: poets whose apparent informality or simplicity conceals strategic syntactic ambushes.

### High FL ratio (FL-dominant poets)

| Poet | CA% | MS% | FL% | CA/FL | n |
|---|---|---|---|---|---|
| William Dunbar | 2.3% | 7.0% | **90.7%** | 0.03 | 43 |
| Alexander Pope | 2.3% | 12.5% | **85.2%** | 0.03 | 128 |
| George Herbert | 1.5% | 15.4% | **83.1%** | 0.02 | 65 |
| Thomas Campion | 0.0% | 26.9% | **73.1%** | 0.00 | 26 |
| Seamus Heaney | 0.0% | 40.0% | **60.0%** | 0.00 | 25 |
| Ted Berrigan | 0.0% | 55.6% | **44.4%** | 0.00 | 27 |

**Pope, Herbert, and Dunbar** show near-total FL dominance. This is the most striking finding: **the most formally constrained poets generate the fewest Confidence Ambushes.** Why? Their heroic couplets and strict verse forms create a kind of "GPT-2 uncertainty by vocabulary richness" — the model is never certain what a Latinate, archaic, or Augustan vocabulary will produce next, so the model is perpetually in "field uncertainty." The formal constraint doesn't create GPT-2 certainty; it only distributes surprise into the FL regime.

Seamus Heaney and Sharon Olds, contemporary poets known for direct speech, also show high FL ratios — suggesting that apparent colloquial simplicity doesn't translate into GPT-2 certainty (the specific imagery and vocabulary choices remain unpredictable).

---

## Poems Most Dominated by Each Type

### Most CA-dominant poems

| Poem | CA% | n events | Era |
|---|---|---|---|
| Constantly Risking Absurdity (Ferlinghetti) | 47% | 19 | beat |
| For Spacious Skies (concrete) | 55% | 11 | concrete |
| Legal Boilerplate (Found Poem) | 40% | 10 | found_poetry |
| Self-Evident Truths (found poem) | 57% | 14 | found_poetry |

### Most FL-dominant poems

| Poem | FL% | n events | Era |
|---|---|---|---|
| I felt a Funeral, in my Brain (Dickinson) | 100% | 6 | 19th_century |
| Ulysses / opening (Tennyson) | 100% | 14 | victorian |
| In a Station of the Metro (Pound) | 100% | 1 | modernist |
| The Sick Rose (Blake) | 100% | 3 | romantic |

---

## The Core Insight

The CA/FL taxonomy reveals two fundamentally different **information-theoretic poetic economies**:

**Confidence Ambush economy**: The poet cultivates predictability — uses ordinary syntax, common words, expected structure — then violates specific "pinch points" where the model is maximally certain. The violation is surgical. This requires the reader/model to have been lulled into comfort. Associated with concrete poetry, found poetry, Ferlinghetti, Zukofsky.

**Field Leap economy**: The poet operates in constant uncertainty — literary vocabulary, complex imagery, rare syntax — so that any deviation exceeds even the model's broad spread. The surprises are "earned" in a field already rich with possibility. Associated with formal/classical poetry (Pope, Herbert), and ironically with Dickinson and Tennyson.

The paradox: **formal poetry generates Field Leaps, not Confidence Ambushes.** The constraint creates *poem-level* predictability (the reader knows a couplet is coming), but GPT-2 at the *token level* is perpetually uncertain about the specific vocabulary. Formal poets exploit this: they achieve surprise through vocabulary richness, not through syntactic violation.

**Informal, prosaic, found, and concrete poetry achieves CA surprises** because it deliberately uses vocabulary and syntax simple enough to make GPT-2 certain — then strikes.

---

## Suggested Next Steps

1. **Microanalysis of function-word CAs**: What specific function words most frequently become CA ambush targets? (prepositions? conjunctions? articles?) This would reveal the specific syntactic joints where poets intervene.
2. **CA position within poem**: Do Confidence Ambushes cluster at specific structural positions (line openings, volta, final lines)?
3. **Cross-poet CA vocabulary**: Do poets who prefer CAs share a specific set of "trigger tokens" — words that reliably create near-certainty in GPT-2?
4. **Training a CA/FL classifier**: Can a simple model predict poem era or poet from the CA/FL ratio alone? The ratios seem to separate traditions well.
