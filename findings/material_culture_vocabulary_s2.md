# Material-Culture Vocabulary (food, clothing, money, thresholds, music) and S₂

**Date:** 2026-12-28
**Experiment:** `experiments/material_culture_vocabulary_s2.py`
**Data:** `results/material_culture_vocabulary_s2.json`

## Question
Do everyday material-culture words carry different S₂ from entropy-matched baseline tokens? Premium = S₂ minus mean S₂ of tokens in the same integer-entropy bin, 95% bootstrap CI. N = 62,432 tokens (newline-predicted excluded); corpus mean S₂ −0.27. Lexicons are hand-built (~15-25 words/category).

## Results
| Category | n | raw S₂ | mean H | matched premium | 95% CI |
|---|---|---|---|---|---|
| clothing | 39 | +2.29 | 8.63 | **+2.62** | [+1.22, +4.12] |
| money | 95 | +1.38 | 7.51 | **+1.70** | [+0.93, +2.54] |
| food | 97 | +1.10 | 7.39 | **+1.34** | [+0.61, +2.15] |
| music | 137 | +0.39 | 7.89 | +0.69 | [+0.02, +1.35] |
| drink | 55 | +0.08 | 7.80 | +0.39 | [−0.42, +1.35] |
| threshold (door, window, room, wall…) | 149 | −0.88 | 7.77 | **−0.60** | [−1.18, −0.04] |
| all | 572 | +0.44 | 7.75 | +0.73 | [+0.40, +1.06] |

Words with n≥15 (matched premium): gold +2.23, fruit +1.02, sing +0.84, song +0.23, bells +0.05, window −0.21, ate −0.39, buy −0.54, room −1.14, **door −2.12**.

## Finding
Consumable and wearable objects (clothing, money, food) are reliably surprising; architectural thresholds are the only category that is conformist, driven by *door* (−2.12) and *room* (−1.14). Doors and rooms are the stock furniture of narrative setting, so the model expects them. Clothing and gold are the opposite: they appear as chosen, particular detail (the poet picks the object), consistent with the earlier "periphery vs core" pattern in the elemental and colour findings.

## Caveats
- Hand-built lexicon, no polysemy resolution (*cost*, *poor*, *spring*-type ambiguity; *room* as space).
- Clothing n=39 with a wide CI; word-level n small. Not controlled for poet or era.

## Next steps
- Control for poet/era (does the clothing premium survive within-poet?).
- Test whether the threshold conformity reflects line position (door/room often line-final in narrative poems).
- Extend to tools/craft objects and vehicles.
