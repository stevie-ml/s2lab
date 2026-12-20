# Grammatical person and S2 (2026-12-20)

**Question:** do pronouns of different grammatical person (1st sg, 1st pl, 2nd, 3rd) carry different S2, does the word after them, and are "I-heavy" poems different overall?

Script: `experiments/first_person_s2.py` → `results/first_person_s2.json`. English non-control poems (GPT-2 small, 498 poems). Bootstrap 1000 resamples, 95% CI. Pronoun lists include possessives and archaic forms (thou/thee/thy, ye).

## Results

| person | n | own S2 | own entropy | next-word S2 |
|---|---|---|---|---|
| 1sg (I, me, my…) | 1788 | -0.291 | 5.34 | -0.158 |
| 1pl (we, us, our…) | 451 | +0.202 | 5.67 | +0.174 |
| 2nd (you, thou, thy…) | 736 | -0.536 | 5.53 | +0.112 |
| 3rd (he, she, they, it…) | 2114 | +0.247 | 5.38 | +0.015 |

Contrasts on the pronoun's own S2 (diff, 95% CI):
- 1sg − 3rd: −0.54 [−0.92, −0.15] (excludes 0)
- 2nd − 3rd: −0.78 [−1.19, −0.34] (excludes 0)
- 1pl − 1sg: +0.49 [−0.12, +1.08] (includes 0)
Next-word S2 contrasts (1sg−3rd, 2nd−3rd): both include 0.

Per-word own S2 (n ≥ 40): she **+3.58**, they +1.74, we +0.61, he +0.57, it +0.24, your +0.05, my −0.06, I −0.15, our −0.27, us −0.36, thy −0.38, thee −0.69, their −0.94, her −0.89, you −0.87, his −0.99, thou −1.12, him −1.13, me −1.33.

Poem level: Spearman between 1sg share and poem mean S2 = −0.05 (p=0.27). Poems with ≥5% 1sg tokens (n=138) vs none (n=194): 0.41 vs 0.49 mean S2, diff −0.08 [−0.26, +0.12].

## Findings
1. **Person differences in own S2 are real but are mostly a case effect, not a person effect.** Object/possessive forms (me, him, her, them, his, their) sit at −0.8 to −1.3; subject forms (she, they, he, we) sit at +0.6 to +3.6. The person classes differ largely because of how many subject vs object forms each contains. I did not stratify by case, so "2nd person is less surprising" is not established.
2. **"she" is an outlier (+3.58, n=195)** — six times "he". Plausibly the corpus uses "she" where the model expected "he" or a different subject, but this is a corpus/model-prior hypothesis (existing `gendered_pronoun_s2.md` covers this area); not tested here.
3. **"I-poems" are not detectably different overall.** First-person density does not predict mean poem S2.
4. **No person effect on the following word.**

## Caveats
- "her" is both possessive and object; "it" and "you" are ambiguous — no POS tagging.
- Possessive forms are mixed with subjects within each person class.
- Per-word means for rare forms rest on 60–130 tokens; no multiple-comparison correction on the per-word list.

## Next steps
- Split each person class into subject vs object/possessive and redo the contrasts.
- Condition on position (sentence-initial subject vs mid-line) and on the previous token.
- Check whether "she" excess comes from a few poems (leave-one-poem-out).
