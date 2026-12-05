# Crisis Vocabulary and S₂: Does Context Make Death Predictable?

**Date:** 2026-12-05  
**Experiment:** `experiments/plague_crisis_vocabulary_s2.py`  
**Corpus:** 477 poems (5 new plague-era additions); 83 crisis-word tokens across 2 era categories  
**New corpus additions:** Nashe (1593), Dunbar (1505), Poe "The Conqueror Worm" (1843), Raleigh "What Is Our Life?" (1612), Anon "A Lyke-Wake Dirge" (1686)

---

## Research Question

Do "crisis vocabulary" tokens — words like *death*, *plague*, *sick*, *grave*, *die*, *corpse* — have
**lower S₂ inside crisis-domain poems** (the semantic field has primed the model to expect them) and
**higher S₂ outside crisis poems** (a Straussian ambush — a death word intruding on a romantic lyric)?

This tests whether GPT-2's contextual priming mirrors the reader's interpretive frame: if you are
already reading a plague poem, "die" is not news. If you are reading a daffodil poem, it shocks.

---

## Core Finding: CONFIRMED (+1.134 bits)

| Context | n tokens | Mean S₂ | % Positive S₂ |
|---|---:|---:|---:|
| Crisis words in **crisis-era** poems | 35 | **−0.676** | 31.4% |
| Crisis words in **non-crisis** poems | 48 | **+0.459** | 52.1% |
| Baseline (all other tokens, crisis eras) | — | −0.468 | — |
| Baseline (all other tokens, non-crisis) | — | −0.455 | — |

**Delta: +1.134 bits.** Crisis words are substantially more surprising when they appear in
non-crisis poems. The baseline for non-crisis words is essentially identical across both
era types (−0.468 vs −0.455), confirming the effect is specifically about crisis vocabulary,
not a general S₂ difference between eras.

This result cannot be explained by word frequency alone: the same words ("death", "grave",
"dead") behave very differently depending on whether the poem has established the crisis
semantic field. GPT-2's internal probability model genuinely tracks thematic context.

---

## Counterintuitive Finding: Elegies Make Death MORE Predictable Than Plague Poems

| Era | n poems | Avg S₂ | Crisis-word S₂ |
|---|---:|---:|---:|
| **elegy** | 8 | −0.455 | **−2.171** |
| **plague_poetry** | 5 | −0.475 | −0.394 |
| metaphysical | 8 | −0.612 | +0.796 |
| romantic | 25 | −0.461 | +0.500 |
| **victorian** | 36 | −0.262 | **+1.553** |

Elegies produce the most negative crisis-word S₂ (−2.171) — *more negative than plague poems
themselves* (−0.394). The elegy form is so completely organized around death and loss that
death-words become the most expected tokens in the whole text. The *plague poem* has death as
subject matter, but the *elegy* has death as its entire formal logic.

Victorian poetry shows the highest crisis-word S₂ (+1.553): "death" in a Victorian poem is
genuinely surprising to GPT-2, perhaps because Victorian verse is so often about beauty,
domestic life, or nature that a death word arrives as an ambush.

---

## Per-Word Breakdown

| Word | Crisis-context S₂ | Non-crisis S₂ | Delta |
|---|---:|---:|---:|
| grave | **−4.195** | **+3.699** | **+7.894** |
| sick | −1.351 | +0.743 | +2.094 |
| dead | −2.504 | −0.029 | +2.475 |
| graves | +2.148 | +4.754 | +2.606 |
| death | −0.151 | +0.627 | +0.778 |
| worm | +14.388 | +5.632 | −8.756 |
| die | −0.925 | −3.578 | −2.653 |

**"Grave"** shows the most dramatic swing (+7.894 bits): in crisis poems it is utterly
expected (S₂ = −4.195); in non-crisis poems it is a major Straussian ambush (+3.699).
This is the strongest evidence that GPT-2's contextual priming mirrors thematic frame.

**"Worm"** is anomalous (+14.388 in crisis context). This comes from Poe's "The Conqueror Worm,"
where "Worm" is used as a capitalized proper noun — the conquering agent of death — making it
extremely unexpected even within a crisis poem. The word "worm" in English verse is almost
never a proper noun; GPT-2 encounters it and fails completely.

**"Die"** reverses the pattern (−2.653 delta, more surprising in crisis poems). This may be
a grammatical position effect: in crisis poems, "die" appears in emphatic terminal positions
("I am sick, I must die") where GPT-2 may not predict a verb; in non-crisis poems, it
appears in more grammatically expected positions.

---

## Plague-Era Poem Profiles

| Title | Author | Year | Avg S₂ | Crisis words | Crisis-word S₂ |
|---|---|---:|---:|---:|---:|
| A Litany in Time of Plague | Thomas Nashe | 1593 | −0.321 | **17** | **−1.705** |
| Lament for the Makaris | William Dunbar | 1505 | −0.399 | 4 | +0.119 |
| What Is Our Life? | Walter Raleigh | 1612 | −0.690 | 2 | +1.645 |
| A Lyke-Wake Dirge | Anonymous | 1686 | −0.518 | 0 | n/a |
| The Conqueror Worm | Edgar Allan Poe | 1843 | −0.564 | 2 | **+7.688** |

Nashe's "A Litany in Time of Plague" contains the most crisis words (17) and they have the
lowest S₂ (−1.705): the relentless refrain of "I am sick, I must die" creates a text so
saturated with death that every death-word loses all surprise. This is information-theoretic
evidence for what the poem achieves rhetorically — it *normalizes* death by repetition.

Poe's "The Conqueror Worm" uses only 2 crisis words but they spike (mean +7.688). The word
"Worm" is capitalized as a proper noun, completely outside GPT-2's distribution for that position.

---

## Top S₂ Moments in Plague Poems

| S₂ | Token | Poem | Author |
|---:|---|---|---|
| +14.39 | "Worm" | The Conqueror Worm | Poe |
| +13.47 | "brave" | A Litany in Time of Plague | Nashe |
| +13.15 | "Madness" | The Conqueror Worm | Poe |
| +13.13 | "meat" | A Lyke-Wake Dirge | Anon |
| +12.98 | "Erd" | Lament for the Makaris | Dunbar |
| +12.66 | "himself" | A Litany in Time of Plague | Nashe |
| +12.56 | "Brig" | A Lyke-Wake Dirge | Anon |
| +12.29 | "uncertain" | A Litany in Time of Plague | Nashe |
| +11.59 | "Helen" | A Litany in Time of Plague | Nashe |

The highest S₂ moments in plague poetry are NOT death words — they are the culturally specific
vocabulary each poet deploys. Dunbar's Middle Scots ("Erd" = earth, "avis" = fear, "clos" = close)
causes GPT-2 near-total failure because the tokens are outside its English training distribution.
In "A Lyke-Wake Dirge," "Brig" (bridge) and "meat" (food given to the poor) are the archaic
Yorkshire dialect words that mark the poem's oral/folk origins. In Nashe, "Helen" (the allusion
to Helen of Troy) and "brave" (meaning fine/noble, not courageous) are the most unexpected.

The pattern: **plague poems achieve surprise not through the death words themselves (which are
expected) but through the specific cultural and historical vocabulary that surrounds them.**

---

## Interpretation

This experiment confirms a key mechanism in information-theoretic literary analysis:
**thematic priming reduces the surprisal of semantically central vocabulary.** The more a poem
commits to a semantic field (death, grief, plague), the more its core vocabulary is expected
by the model. Surprise migrates to the margins — to the specific, the culturally particular,
the archaic, the metaphoric.

This has implications for the "Straussian gap" framework: the *unsaid* (GPT-2's predictions)
in a plague poem is not "another death word" — it's the generic, unspecified word the model
expects given the context. What the poet says instead is the **specific**: not just "death"
but "Helen's eye." Not just "dead" but "Hector brave." The crisis vocabulary establishes the
ground; the specific word choice is the figure.

---

## Suggested Next Steps

1. **Extend the crisis vocabulary list** to include more subtle death-adjacent words (breath, still,
   quiet, pale, cold, gone) and test if the same contextual pattern holds for these "soft" death words.
2. **Within-poem tracking**: Does a poem that uses "death" early reduce S₂ for subsequent "death" tokens?
   (A refinement of the `second_occurrence_dip.md` framework, restricted to crisis vocabulary.)
3. **Cross-era "grave" tracking**: Given the 7.9-bit swing for "grave," trace its S₂ trajectory
   across literary history — from medieval/early modern use (literal burial) to romantic/Victorian
   (metaphoric) to contemporary (often ironic).
4. **The Nashe saturation effect**: "A Litany in Time of Plague" uses "die" 6 times (the refrain).
   Does S₂ for "die" drop with each repetition within the poem? This would be a pure within-poem
   version of the `refrain_information_decay.md` finding, restricted to a single crisis word.
