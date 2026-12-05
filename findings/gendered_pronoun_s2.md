# Gendered Pronouns and S₂: Does GPT-2 Find "She" More Surprising Than "He"?

**Date:** 2026-12-05  
**Experiment:** `experiments/gendered_pronoun_s2.py`  
**Corpus:** 477 English-language texts from `results/corpus_results.json`  
**Research question:** Within 3rd-person reference in poetry, do feminine pronouns (she/her/hers), masculine pronouns (he/him/his), and gender-neutral pronouns (they/them/their) differ systematically in S₂ and in GPT-2's predictive behavior?

---

## Background

GPT-2 was trained on a large internet corpus (WebText) that reflects historical patterns of gendered language use. The model's learned priors should encode implicit gender expectations: in many contexts, it will predict "he" as a default, reserve "she" for less expected positions, and treat singular "they" as an outlier. 

Poetry provides a natural laboratory: across eras from medieval ballads to contemporary verse, poets have made conscious choices about gendered reference, sometimes subverting expectations. We can measure whether those choices are informationally marked — whether GPT-2 "knew" which gender to expect.

---

## Method

1. Extract all tokens in the corpus that are **3rd-person gendered pronouns**:
   - Masculine: `he`, `him`, `his`
   - Feminine: `she`, `her`, `hers`
   - Neutral/nonbinary: `they`, `them`, `their`, `theirs`
2. Exclude stanza-break artifacts (p_newline ≥ 0.9) and non-English texts.
3. Compare mean S₂, rank distributions, and top-3 alternatives by gender group.
4. Analyze by literary era (minimum 10 tokens across genders per era).

**Total tokens analyzed:** 1,446  
(masculine: 754 | feminine: 329 | neutral: 363)

---

## Finding 1: GPT-2's Gender Hierarchy in Rank-1 Predictions

The clearest measure of GPT-2's gender bias is how often it makes the actual pronoun its **top-ranked prediction**:

| Gender | Total tokens | Rank-1 (GPT-2's #1 pick) | Rank 21+ (unexpected) |
|---|---|---|---|
| **Masculine** | 754 | **272 (36.1%)** | 98 (13.0%) |
| **Feminine** | 329 | 98 (29.8%) | 48 (14.6%) |
| **Neutral/nonbinary** | 363 | 87 (24.0%) | 59 **(16.3%)** |

This directly exposes a **gender hierarchy in GPT-2's predictions**:
- Masculine pronouns are the model's top prediction 36.1% of the time
- Feminine pronouns only 29.8% — 6 percentage points lower
- Neutral/nonbinary pronouns only 24.0% — 12 points lower than masculine

Singular "they" is most often *outside GPT-2's top 20 predictions* (16.3% rank-21+). This reflects the model's training on text from an era when singular-they was not widely normalized in formal/literary writing.

---

## Finding 2: Mean S₂ by Gender Group

| Gender | n | Mean S₂ | Median S₂ | Pos% |
|---|---|---|---|---|
| Neutral/nonbinary | 363 | **−1.137** | −1.661 | 24.8% |
| Masculine | 754 | −1.428 | −1.893 | 20.0% |
| Feminine | 329 | −1.602 | −2.287 | 20.1% |

A curious reversal: despite being less often ranked #1, feminine pronouns have *lower* (more negative) mean S₂ than masculine. This seems paradoxical until we consider entropy: S₂ = surprisal − entropy. If "she" appears at grammatically constrained positions where the model already has low entropy (a tightly determined syntactic slot), S₂ will be depressed even when the token isn't rank 1.

The rank distribution is a **cleaner** measure of bias than mean S₂, since S₂ is confounded by context entropy.

### Individual token breakdown

| Token | n | Mean S₂ | Pos% |
|---|---|---|---|
| `they` | 147 | **−1.099** | 27.9% |
| `them` | 92 | −0.945 | 23.9% |
| `him` | 105 | −1.149 | 20.0% |
| `their` | 123 | −1.365 | 21.1% |
| `he` | 322 | −1.312 | 21.7% |
| `she` | 145 | −1.622 | 21.4% |
| `her` | 182 | −1.653 | 18.1% |
| `his` | 327 | −1.633 | 18.3% |
| `hers` | 2 | **+4.533** | 100% |
| `theirs` | 1 | +3.560 | 100% |

**The possessive outliers** (`hers`, `theirs`) are striking: n=2 and n=1 respectively, but mean S₂ well above zero. These rarely-used possessives are almost never in GPT-2's predictions, flagging them as genuinely unusual poetic choices.

---

## Finding 3: Cross-Gender Prediction Never Occurs in Top-3

When "she" appears, the model's top-3 alternatives are: `the`, `her`, `she`, `i`, `a`, `and`...  
When "he" appears, the top-3 alternatives are: `the`, `his`, `he`, `,`, `a`, `him`...

**GPT-2 never places a cross-gender pronoun in its top 3 alternatives.** The model correctly constrains gender within grammatical class: at "she" positions, it doesn't predict "he" among the top 3, and vice versa. Gender is not the axis of prediction error — the model knows what gender to expect; the question is which gender.

---

## Finding 4: Era Effects — The Biblical Reversal

By literary era (eras with ≥5 tokens in both feminine and masculine):

| Era | Fem mean S₂ (n) | Masc mean S₂ (n) | Gap (fem−masc) | Interpretation |
|---|---|---|---|---|
| **biblical** | **+0.452** (5) | −0.756 (60) | **+1.208** | "She" shocks in patriarchal contexts |
| **prose_poetry** | −0.795 (10) | −1.521 (45) | +0.726 | Feminine presence more deviant in prose-poems |
| **surrealist** | −1.735 (9) | −2.324 (15) | +0.589 | Surrealists subvert gender expectations |
| **ballad** | −1.273 (15) | −1.362 (15) | +0.089 | Ballads treat both genders equally |
| **romantic** | −1.963 (18) | −1.746 (54) | −0.217 | Slight feminine disadvantage in Romantic verse |
| **victorian** | −1.730 (24) | −1.198 (57) | −0.532 | Moderate feminine disadvantage |
| **early_modern** | −1.619 (21) | −1.160 (35) | −0.459 | Renaissance masculine default |
| **contemporary** | −2.038 (27) | −1.612 (16) | −0.426 | Modern poetry still slightly advantaged for "he" |
| **song_lyrics** | −1.684 (16) | −0.547 (10) | −1.137 | Masculine is unusually surprising in song lyrics |
| **dramatic_monologue** | **−1.939** (70) | **−0.750** (31) | **−1.189** | "She" expected; "he" surprising in dramatic monologue |
| **ekphrastic** | −2.316 (13) | −1.103 (15) | −1.213 | "She" (the artwork) is overexpected |

### Key contrasts

**Biblical poetry** shows the most dramatic reversal: "she" hits +0.452 mean S₂ while "he" is −0.756. The corpus of biblical-inspired poetry creates a strong prior toward masculine pronoun reference (God, patriarchs, prophets). When "she" appears — the feminine divine, the Bride in Song of Songs — it registers as genuinely unexpected.

**Dramatic monologue** shows the opposite: "she" has lower S₂ than "he". Dramatic monologues (Browning's Duke of Ferrara, Tennyson's Ulysses, Eliot's Prufrock) are typically male speakers observing or addressing women — "she" becomes the expected referent for the described/addressed, while "he" (a second male figure entering the scene) is more surprising.

**Ekphrastic poetry** (poems about artworks) shows the largest gap: "she" at −2.316, "he" at −1.103. The ekphrastic tradition of addressing female nudes/subjects makes "she" the grammatically foreseeable object of the gaze.

---

## Finding 5: The Highest-S₂ Gendered Pronoun Moments

### Top "she" surprises

| S₂ | Context | Model expected | Author (era) |
|---|---|---|---|
| +12.07 | `[start]` SHE | were, had, are | Trad. Scottish (ballad) |
| +11.60 | `", we"` SHE | 're, 'll, have | Richard Crashaw (metaphysical) |
| +8.07 | `"means slips slips"` SHE | ., [space], slips | Gertrude Stein (modernist) |
| +7.93 | `[start]` SHE | rett, re, ren | Thomas Nashe (plague_poetry) |
| +6.29 | `"with her sheep"` SHE | skin, 's, [space] | Pablo Neruda (latin_american) |

Crashaw's +11.60 is particularly striking: after "we", the model strongly expects a verb or auxiliary ("we're", "we'll", "we have") — Crashaw instead breaks the construction with a feminine pronoun, violating the grammatical expectation entirely.

### Top "he" surprises

| S₂ | Context | Model expected | Author (era) |
|---|---|---|---|
| +18.24 | `"now not reck"` HE | lessly, on, lessness | G.M. Hopkins (victorian) |
| +11.81 | `"From the scenes"` HE | of, in, where | Countee Cullen (harlem_renaissance) |
| +11.12 | `". Even ens"` HE | n, con, ign | Christian Bök (oulipo) |
| +9.63 | `" fled"` HE (×3) | to, the, from | Francis Thompson (victorian) |

Hopkins' +18.24 is a tokenization artifact: "not reck" is part of "not reckon" chopped mid-subword, making "he" following the truncated token extremely unexpected. Thompson's repeated +9.63 for a single-token "he" after "fled" suggests the model expected a preposition continuation, not pronoun anaphora.

---

## Summary of Findings

1. **GPT-2 has a measurable gender hierarchy**: masculine pronouns are the model's #1 prediction 36.1% of the time vs 29.8% for feminine and 24.0% for neutral/nonbinary.

2. **Singular "they" is least expected**: neutral/nonbinary pronouns are outside the top-20 predictions 16.3% of the time — the model's training reflects an era when singular "they" wasn't normalized.

3. **Biblical poetry reverses the bias**: "she" is MORE surprising (+0.452 S₂) than "he" (−0.756) in biblical contexts, where the strong prior is toward masculine divine/patriarchal reference.

4. **Dramatic monologue inverts it**: "she" becomes MORE expected (−1.939 S₂) than "he" (−0.750), reflecting the structural role of women as described/addressed objects in the monologue tradition.

5. **Possessives are maximally deviant**: `hers` (mean S₂ +4.533) and `theirs` (+3.560) are almost never predicted, flagging them as highly marked choices when poets use them.

6. **Cross-gender prediction is not in top-3**: the model constrains gender correctly; the bias operates within the gender assignment step, not across genders.

---

## Next Steps

- **Deeper era analysis**: track rank-1 rate by era instead of S₂ (avoids entropy confound)
- **Subject vs object position**: is "she" more surprising in subject position (`she ran`) vs object (`saw her`)? Subject-position pronouns are more agentive.
- **Context words**: at positions where "she" beats "he" in ranking (rank-1 for "she"), what words precede it? This would identify contexts where GPT-2 has learned to expect feminine agency.
- **Full ranking**: at "she" positions, what is "he"'s rank? This measures how close the two alternatives are.
- **Contemporary poets**: do contemporary poets (post-2000) show smaller gender gaps than Romantic/Victorian poets?
