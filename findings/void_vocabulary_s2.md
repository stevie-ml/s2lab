# The Poetics of Nothing: Absence Vocabulary and S2 Profiles
**Date:** 2026-12-10
**Corpus:** 498 poems, 875 void/absence tokens, 1,247 presence/fullness tokens (GPT-2)

---

## Question

Do words that evoke absence, silence, and nothingness carry different information-theoretic
signatures than their presence counterparts? Can we detect the "cliché of void" — where
darkness and silence become expected — versus a "surprising void" where absence genuinely
ruptures the model's expectations?

---

## Setup

**Void/Absence vocabulary (875 tokens):**
`nothing`, `silence`, `silent`, `still`, `stillness`, `empty`, `emptiness`, `hollow`,
`dark`, `darkness`, `shadow`, `absent`, `absence`, `nowhere`, `never`, `none`,
`without`, `blank`, `hush`, `quiet`, `lost`, `forgotten`, `gone`, `void`, etc.

**Presence vocabulary (1,247 tokens) for comparison:**
`everything`, `sound`, `bright`, `light`, `here`, `always`, `full`, `visible`, etc.

---

## Finding 1: Void Is Less Surprising Than Presence

| Group | n | Avg S2 | Pos S2 Ratio |
|-------|---|--------|--------------|
| **Presence words** | 1,247 | **+1.05** | 43.1% |
| **Void/Absence words** | 875 | **+0.25** | 41.4% |
| Corpus baseline | all | ~0.00 | ~38% |

**Counterintuitive finding:** absence vocabulary is significantly *less* surprising
(S2 = 0.25) than presence vocabulary (S2 = 1.05). Poetry's tradition of invoking
darkness, silence, and nothingness has become so entrenched that GPT-2 anticipates it.
The void is a cliché.

---

## Finding 2: Sensory Void vs Grammatical Void

A striking split within absence vocabulary:

| Word | n | Avg S2 | Pos Ratio |
|------|---|--------|-----------|
| `none` | 7 | **+3.75** | 100% |
| `quiet` | 10 | **+2.46** | 70% |
| `without` | 34 | **+2.42** | 79% |
| `hollow` | 4 | **+2.40** | 75% |
| `still` | 75 | **+2.38** | 64% |
| `silent` | 18 | **+2.25** | 94% |
| `silence` | 20 | **+1.70** | 60% |
| `nothing` | 46 | **+1.39** | 54% |
| `never` | 55 | **+0.79** | 55% |
| `no` | 159 | **+0.49** | 40% |
| `dark` | 56 | **+0.35** | 34% |
| `shadow` | 16 | **-0.10** | 44% |

**Pattern:** *Sensory/tactile void* words (`quiet`, `still`, `silent`, `hollow`, `without`)
are **high S2** — the poet chooses them against the model's grain. *Grammatical negatives*
(`no`, `not`, `never`, `dark`, `shadow`) are **low S2** — expected and clichéd.

The word "none" (100% positive S2) is never predicted and always surprises. The word
"shadow" (-0.10 avg S2) has become a poetic cliché so pervasive that GPT-2 anticipates it.

---

## Finding 3: The Model Itself Predicts Negation

Top GPT-2 predictions at positions where poets wrote void/absence words:

| Predicted | Count |
|-----------|-------|
| *(newline)* | 274 |
| `the` | 235 |
| `not` | 204 |
| `a` | 143 |
| `and` | 86 |
| `no` | 84 |
| `never` | 39 |

GPT-2 itself predicts `not`, `no`, and `never` at these positions — confirming that
the grammatical negatives are **model-anticipated moves**. When poets write `no` or `not`,
they're doing what the model already expected. The genuinely surprising void is sensory
(`silent`, `still`, `hollow`) — the grammatical void is routine.

---

## Finding 4: Era Effects — Who Uses Void Surprisingly?

| Era | n | Avg S2 at void |
|-----|---|----------------|
| **haiku** | 7 | **+6.78** |
| **imagist** | 7 | **+5.31** |
| **harlem_renaissance** | 8 | **+4.50** |
| beat | 6 | +1.81 |
| contemporary | 43 | +1.72 |
| modernist | 43 | +1.60 |
| romantic | — | — |
| victorian | — | low |

Haiku and imagism achieve their force partly through **void-as-rupture**: silence and
emptiness deployed against the model's confident predictions of continuation. The Harlem
Renaissance's use of darkness and silence carries a **political charge** — it surprises
because it insists on what conventional (white) language would suppress.

---

## Finding 5: Top Void S2 Moments

| Token | S2 | Author | Model predicted |
|-------|-----|--------|----------------|
| `Dark` | +35.14 | Edgar Allan Poe | *(newline)*, `—`, `.` |
| `Still` | +31.18 | Rudyard Kipling | *(newline)*, `.`, `,` |
| `Dark` | +30.33 | James Weldon Johnson | *(newline)*, `.`, `,` |
| `Lost` | +29.12 | Dante Gabriel Rossetti | *(newline)*, `.`, `(` |
| `Still` | +27.92 | Maya Angelou | *(newline)*, `(`, `.` |
| `not` | +26.69 | Ada Limón | *(newline)*, `.`, `—` |

At the **extreme** void moments (S2 > 25), the model predicted only punctuation and line
endings — it expected the poem to stop, or breathe. Instead the poet said `Dark`, `Still`,
`Lost`. The void word **continues** where the model expected termination: a rupture that
enacts incompletion.

---

## Finding 6: Author Signatures

| Author | n | Avg void S2 |
|--------|---|-------------|
| Dante Gabriel Rossetti | 5 | **+6.52** |
| Robert Creeley | 5 | **+2.38** |
| Edgar Allan Poe | 25 | **+2.28** |
| W.B. Yeats | 9 | **+2.01** |
| Thomas Hardy | 9 | **+1.81** |

Rossetti's Pre-Raphaelite darkness and loss ("Lost", "gone", "void") scores highest —
his void vocabulary is maximally **anti-clichéd** in context. Creeley's minimalism
makes "still" and "silent" into precision instruments. Poe, despite being the archetypal
darkness poet, scores high because his void words land at positions the model found
genuinely unexpected.

---

## Key Insight: Two Economies of Void

Poetry's absence vocabulary splits into two economies:

1. **The Cliché of Dark**: `shadow`, `dark`, `no`, `not`, `never` — these have been
   so thoroughly absorbed into poetic diction that GPT-2 predicts them freely. Using
   "darkness" is not surprising; it's expected. S2 is low or negative.

2. **The Sensory Void**: `quiet`, `still`, `silent`, `hollow`, `without`, `none` —
   these enact absence through embodied sensation rather than grammatical negation.
   GPT-2 doesn't predict them because they're not what conventional language does
   with the slot. S2 is high.

The implication: effective use of nothingness in poetry works through the **sensorily
specific** rather than the abstractly negative. "Silence" is more surprising than "no".
"Still" beats "dark". The body's experience of absence is what escapes GPT-2's grammar.

---

## Suggested Next Steps

1. **Track the diachrony**: has "silence" declined in surprise over literary history?
   (The cliché-ification of void vocabulary as an era effect)
2. **Context analysis**: are high-S2 void tokens at line beginnings, endings, or mid-line?
   Do they always follow confident contexts (low entropy)?
3. **Void clusters**: do void words cluster together in certain poems? Is there a
   "saturation of nothingness" that changes S2 patterns when multiple void words appear?
4. **The unsaid at void**: when GPT-2 predicts a newline and the poet writes "Still" —
   what is the semantic relationship between that expected ending and the void word chosen?
