# Ring composition: does a poem that closes on its opening words pay a lower S2? (2027-01-02)

**Question.** Poems that "bookend" (last line re-uses content words of line 1) — is the re-used word a cheap, predictable close, or a spike?
Script: `experiments/ring_composition_s2.py` → `results/ring_composition_s2.json`. English poems ≥6 lines (n=412), content words ≥3 letters (stopwords removed), tokens with p(newline)≥0.9 excluded (stanza-break artifact filter).

| Last-line content word is… | n | mean S2 (bits) |
|---|---|---|
| a re-use of a **first-line** word | 88 | **−1.91** |
| re-use of another earlier word | 261 | −1.36 |
| new to the poem | 986 | +1.41 |
| (baseline) mid-poem re-use of a first-line word | 817 | −1.27 |

- Poems with a ring word in the last line: mean last-line content S2 **−0.83** (n=55) vs **+1.04** (n=357) for those without.
- Within-poem paired (38 poems having both kinds in the last line): re-used − new = **−3.24 ± 0.68 (SE)**.
- Is the bookend special, or just the generic repeat discount? Last-line first-line re-use vs mid-poem first-line re-use: **−0.64 bits (SE 0.31, ~2σ)** — a marginal extra discount at the close.

**Finding.** Nearly all of the ring effect is the generic re-mention discount (consistent with `repeat_lag_s2.md`): closing on an opening word is *cheap*, not a spike. A small extra discount (~0.6 bits, marginal, uncorrected, single run) may mean the ring is read by the model as closure-by-return. Bookending therefore works as the opposite of a Straussian gap: the poet spends S2 in the middle and repays it at the end.

**Caveats.** Exact-lemma match only (no stemming); lag is confounded (last-vs-first is maximal distance, and mid re-uses have mixed lags); 88 ring tokens is small; poem-level ring poems may be a selected genre (refrains, ballads).

**Next steps.** Control for lag and word frequency; lemmatise; test whether ring poems' *penultimate* line has elevated S2 (spend-then-return); compare against refrain-based forms (villanelle) separately.
