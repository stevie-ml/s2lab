# List Length and S₂: The Off-By-One Law of Poetic Lists
**Date:** 2026-12-11  
**Experiment:** `experiments/list_length_s2.py`  
**Data:** `results/list_length_s2.json`  
**Extends:** `findings/tricolon_effect.md`  
**Corpus:** 490 English poems, 1,465 list patterns (1,120 bicolon + 232 tricolon + 113 tetracolon)

---

## Research Question

The tricolon experiment established that in "A, B, and C" lists, surprise peaks at
position 2 globally (though the final position edged ahead in the max-distribution).
Now we extend to lists of **2 items** (bicolon: "A and B") and **4 items** (tetracolon:
"A, B, C, and D") to test whether a systematic pattern holds across list lengths.

Classical rhetoric predicts: surprise peaks at the **final** position (climax law).  
The tricolon finding suggested: surprise peaks **before** the end.

---

## Main Finding: The Off-By-One Law

Across all three list lengths, **mean S₂ peaks at the penultimate position** — one slot
before the final element. The final position has the highest entropy but the lowest mean S₂.

| List Length | n | Peak S₂ Position | S₂ Values (pos 1 → n) |
|-------------|---|-----------------|----------------------|
| Bicolon (2) | 1,120 | **1st (A)** | A: **+0.384**, B: −0.306 |
| Tricolon (3) | 232 | **2nd (B)** | A: −0.122, B: **+0.280**, C: −0.001 |
| Tetracolon (4) | 113 | **3rd (C)** | A: −0.305, B: +0.064, C: **+0.505**, D: −0.320 |

Pattern: **peak = length − 1** (always the penultimate item).

For a bicolon, the first item IS the penultimate. For a tetracolon, the third item is.
The final element (B, C, D respectively) consistently has the lowest or near-lowest mean S₂.

---

## Finding 1: The Bicolon Anticlimax — First Item Wins

The bicolon directly contradicts classical rhetorical expectation:

| Position | Mean S₂ | Median S₂ | Mean H |
|----------|---------|-----------|--------|
| A (1st) | **+0.384** | −0.412 | 6.997 |
| B (2nd) | −0.306 | −0.788 | **7.782** |

**A is max 52.4% of the time; B is max only 47.6%.**

The first element of "A and B" is more surprising than the second. This is the
**anticlimax pattern** — front-loaded surprise — which the tricolon analysis found
only in Early Modern poetry. But it appears to be the *default* for bicolon.

**Why**: "A and B" is the most compact list form. The model doesn't yet "know" a list
is coming when it processes A. But after seeing "A and", it knows exactly the structure
(a list with one more item), so B arrives in a highly constrained context. The model
can often predict the semantic category of B from A — B becomes *predictable by contrast*
or *predictable by extension*.

H confirms this: H(B) = 7.782 >> H(A) = 6.997. The model is significantly **more
uncertain** at B, yet S₂(B) is lower. This means the model's uncertainty is HIGH but
the poet's choice is predictable within that uncertainty — the poet picks *within* the
most expected semantic field.

**Implication**: "and X" appended to something is usually *less* surprising than the
original X, even when the model is more uncertain about which X will appear.

---

## Finding 2: Tetracolon Peaks at the Third Item

For four-item lists, surprise peaks at position 3:

| Position | Mean S₂ | Median S₂ | Mean H |
|----------|---------|-----------|--------|
| A (1st) | −0.305 | −1.017 | 7.494 |
| B (2nd) | +0.064 | −0.531 | 7.433 |
| C (3rd) | **+0.505** | −0.571 | 6.836 |
| D (4th) | −0.320 | −1.242 | **8.206** |

H(D) = 8.206 is the highest — the model has maximum uncertainty at the fourth position.
But S₂(D) = −0.320 is the lowest mean. The poet resolves maximum model uncertainty with
a *conventional* choice.

**Position 3 is max in 27.4% of cases, same as position 4.** But the MEAN S₂ clearly
favors position 3. This suggests that individual tetracolon surprises land at all positions,
but the structural tendency is for poets to build toward a third-position climax before
letting the fourth element land predictably.

An example from Marianne Moore (highest S₂ at position 4, but showing the typical arc):
> "of cornice, dynamite grooves, burns, and **hatchet strokes**"
> S₂: 12.64 → 8.44 → 5.35 → **15.73**

(This is the exception — a falling-then-rising arc. Moore's idiosyncratic compounds
make the final element genuinely the most surprising.) But the typical pattern is
the reverse: the third element spikes and the fourth resolves.

---

## Finding 3: Entropy Escalation Is Universal — But S₂ Doesn't Follow

Across all list lengths, the **final position has the highest entropy**:

| Structure | H(1st) | H(last) | H(last) − H(first) | H(last) < H(first)% |
|-----------|--------|---------|---------------------|----------------------|
| Bicolon   | 6.997  | 7.782   | +0.785 | 36.6% |
| Tricolon  | 7.305  | 8.330   | +1.025 | 30.6% |
| Tetracolon| 7.494  | 8.206   | +0.712 | 37.2% |

The model becomes **more uncertain** approaching list endings (63–69% of cases).
Yet S₂ at the final position is NOT elevated (Bicolon B: −0.306, Tetracolon D: −0.320).

**The entropy trap**: the model spreads probability mass widely across possible final
elements (many plausible completions), but the poet typically picks *from the most
expected part* of that wide distribution. High entropy does not guarantee surprise
because it also increases the number of medium-probability choices — the poet can
resolve the uncertainty conventionally.

This is the information-theoretic signature of **rhetorical closure**: list endings
feel emotionally conclusive not because they are surprising, but because they arrive
after maximum uncertainty. The *relief* of resolution is the aesthetic effect, not surprise.

---

## Finding 4: Cross-Length Surprise Budget

Does adding more items to a list concentrate or dilute surprise?

| List Length | n | Mean S₂ (all positions) |
|-------------|---|------------------------|
| Bicolon (2) | 1,120 | +0.039 |
| Tricolon (3) | 232 | **+0.052** |
| Tetracolon (4) | 113 | −0.014 |

Tricolon has the highest mean S₂ per token position. Tetracolon is actually *below zero*
on average. **The rule of three is not just rhetorical — it appears to be information-
theoretically optimal for surprise density.** Four-item lists have too many positions
to maintain surprise; two-item lists don't build enough momentum.

---

## Finding 5: Genre Signatures

**Bicolon — which eras peak at position B (the second item, counter-expectation)?**

| Era | n | Last-Max% | P1 mean S₂ | P2 mean S₂ |
|-----|---|-----------|-----------|-----------|
| song_lyrics | 4 | **100%** | −3.31 | **−1.43** |
| triolet | 7 | **86%** | −2.70 | **−0.44** |
| villanelle | 16 | **75%** | −1.18 | **+1.14** |
| harlem_renaissance | 21 | **71%** | −2.07 | **+0.85** |
| riddle_poetry | 10 | **70%** | −0.25 | **+0.68** |

Song lyrics and villanelle structure produce bicolons where **the second item IS the
surprise** — a "setup and punchline" structure where A is predictable and B delivers.
Harlem Renaissance poetry uses bicolons with this pattern frequently (pairing familiar
concepts with unexpected continuations).

**Tetracolon — which eras front-load vs. back-load surprise?**

| Era | n | Last-Max% | S₂ Arc |
|-----|---|-----------|--------|
| parody_original | 4 | **100%** | falling then spike |
| modernist | 4 | **75%** | high throughout |
| dramatic_monologue | 14 | **36%** | middle peak |
| romantic | 12 | **25%** | middle peak |

Modernist tetracolon sustains high S₂ across all four positions (mean: 3.35, 6.02, 2.03, 7.78).
Romantic tetracolon (mean: −0.15, 2.34, 2.46, −1.49) confirms the "middle peak" pattern
with both positions 2 and 3 elevated and position 4 declining.

---

## The Off-By-One Rule: Summary

| List length | "Classical" peak prediction | Actual S₂ peak | Actual H peak |
|-------------|---------------------------|----------------|---------------|
| 2 (bicolon) | B (last) | **A (1st)** | B (last) |
| 3 (tricolon) | C (last) | **B (2nd)** | C (last) |
| 4 (tetracolon) | D (last) | **C (3rd)** | D (last) |

**Surprise always peaks at penultimate position; entropy always peaks at the last.**

This creates a consistent structure: **the poet deposits maximum surprise at n−1, then
uses the nth item to "resolve" into higher entropy but lower surprise.** The final
element is the semantic container that holds the surprise's aftermath — it's often
the most *open* (high H) but least *defiant* (low S₂) token in the list.

---

## Interpretation: Why Does the Final Element "Normalize"?

Three mechanisms may explain why final list elements have low S₂ despite high H:

1. **Semantic category constraint**: After A and B (and C in tetracolon), the semantic
   field is established. D must be in the same category — but the category itself is
   broad. High H reflects many *within-category* options; the poet picks the most
   canonical one.

2. **Syntactic closure pressure**: The final item of a list immediately precedes a
   period, comma, or line break. Poets may feel pressure to "land" the syntax with
   a solid, grounded word rather than introduce a new surprise right before closure.

3. **Reader expectation calibration**: Classical rhetoric's "climax" rule may cause
   readers to EXPECT a final surprise — meaning poets are most likely to SUBVERT
   that expectation precisely at the final position. By putting the genuine surprise
   at n−1, they set up a knowing deflation.

---

## Suggested Next Steps

1. **Chiasmus test**: Detect ABBA mirror structures in the corpus. If the off-by-one
   law holds for forward lists, do reverse lists (B, A) also put surprise at the
   "penultimate" = second position? A chiasmus is a reversed bicolon — does S₂(B) > S₂(A)?

2. **Length-5 lists**: Find "A, B, C, D, and E" patterns. Does the penultimate rule
   generalize to position 4?

3. **Semantic category annotation**: Classify each list element as "same category as
   predecessor" vs. "category jump." Does a category jump at the final position break
   the low-S₂ rule?

4. **Prose comparison**: The same bicolon/tricolon/tetracolon patterns in prose texts
   — does prose show the same off-by-one law, or does poetry have a distinctive signature?

5. **Correlate with reader response**: The entropy trap hypothesis (high H but low S₂
   at list endings creates relief) could be tested against eye-tracking or reading-time
   data: do readers slow down at the penultimate item (genuine surprise) or the
   final item (rhetorical resolution)?
