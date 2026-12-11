# The S₂ 'Uncertainty Principle': Mean vs Variance in Poetic Surprise

**Date:** 2026-12-11  
**Experiment:** `experiments/surprise_uncertainty.py`  
**Data:** `results/surprise_uncertainty.json`  
**Corpus:** 506 poems, 59 eras

---

## Research Question

Is there a tradeoff between *average* surprise and *variance* of surprise in poetry — an "uncertainty principle" where consistent moderate surprise trades against rare explosive surprise? Or do mean and variance of S₂ move together?

We plot each poem as a point in (mean\_s2, std\_s2) space and ask what the shape of that cloud reveals about poetic strategy.

---

## Core Finding: Surprise Begets Surprise (r = 0.667)

The correlation between a poem's mean S₂ and its S₂ standard deviation is **+0.667** across 506 poems. This is the *opposite* of a tradeoff: poems with higher average surprise also have *more volatile* S₂ profiles. High surprise propagates through a poem rather than being rationed.

**Implication:** There is no "budget" for surprise being traded off across the poem. Poets who choose one surprising word tend to choose many. The strategic choice is not *where* to put surprise, but *whether to enter surprise space at all*.

---

## Quadrant Taxonomy

Defined by deviation from corpus medians (global mean = −0.41, global std = 3.61):

| Quadrant | Label | n | % |
|---|---|---|---|
| Q1 (+mean, +std) | **High-tension** | 179 | 35% |
| Q2 (−mean, +std) | **Ambush** | 67 | 13% |
| Q3 (−mean, −std) | **Smooth** | 189 | 37% |
| Q4 (+mean, −std) | **Persistent** | 71 | 14% |

The distribution is **bimodal**: 72% of poems fall into Q1 (high-tension) or Q3 (smooth). The middle-ground strategies — Q2 Ambush and Q4 Persistent — are rare. Poets tend to commit fully to a stylistic mode rather than hedging.

---

## Era Geography in Surprise Space

### High-Tension Eras (Q1-dominant)

| Era | n | mean S₂ | std S₂ | Q1% | Q3% |
|---|---|---|---|---|---|
| beat | 8 | +0.19 | 4.35 | **100%** | 0% |
| clerihew | 10 | +0.55 | 4.38 | 80% | 10% |
| german\_expressionist | 6 | +0.10 | 3.81 | 83% | 0% |
| german\_modernist | 2 | +0.77 | 3.73 | 50% | 0% |
| old\_english | 5 | −0.29 | 3.77 | 60% | 0% |
| ballad | 6 | −0.39 | 3.94 | 67% | 33% |

Beat poetry achieves 100% Q1 — the most committed high-tension era in the corpus. Every single Beat poem scores above corpus median on both mean and variance. Clerihews are the second most committed, suggesting that the humorous biographical form forces unusually non-predictable word choices.

### Smooth Eras (Q3-dominant)

| Era | n | mean S₂ | std S₂ | Q1% | Q3% |
|---|---|---|---|---|---|
| control (prose) | 5 | −1.74 | 2.23 | 0% | **100%** |
| found\_poetry | 9 | −0.61 | 3.07 | 0% | 78% |
| biblical | 8 | −0.51 | 3.19 | 13% | 75% |
| language | 6 | −0.52 | 3.60 | 17% | 67% |
| surrealist | 8 | −0.61 | 3.47 | 25% | 63% |
| prose\_poetry | 12 | −0.47 | 3.23 | 33% | 50% |
| dramatic\_monologue | 12 | −0.44 | 3.54 | 17% | 42% |

**The surrealism paradox**: Surrealist poetry ranks Q3-smooth despite its reputation for unexpected juxtapositions. 62.5% of surrealist poems score *below* median on both mean and variance. The random-seeming imagery of surrealism does not translate into token-level information-theoretic surprise: the vocabulary remains within what GPT-2 predicts.

**Language poetry paradox**: Despite being deliberately anti-syntactic and "unreadable," Language poetry is 66.7% Q3-smooth. Its violations are structural/syntactic rather than lexical — the individual word choices are informationally tame.

### Ambush Eras (Q2-dominant): Low Mean, High Variance

| Era | n | dominant | Q2% |
|---|---|---|---|
| war\_poetry | 3 | Q2\_ambush | dominant |
| ghazal | 8 | Q2\_ambush | dominant |
| postcolonial | 6 | Q2\_ambush | second |
| objectivist | 6 | Q2\_ambush | second |

The Q2 "Ambush" pattern — usually conformist, occasionally explosive — characterizes war poetry, ghazal, and postcolonial writing. These traditions use accessible, familiar language as a baseline and deploy informational ruptures for maximum contrast effect. The ambush structure may be strategic: the conformist baseline makes the spike hit harder.

---

## Most Volatile Poems (highest S₂ std)

| std S₂ | mean S₂ | Quadrant | Poem | Author |
|---|---|---|---|---|
| 6.17 | +1.11 | Q1 | Sir Humphrey Davy | Edmund Clerihew Bentley |
| 5.46 | +2.08 | Q1 | Morning Glory | Chiyo-ni |
| 5.22 | +1.77 | Q1 | Eunoia: Chapter E (excerpt) | Christian Bök |
| 5.18 | +0.52 | Q1 | Tell all the truth but tell it slant | Emily Dickinson |
| 5.15 | −0.31 | Q1 | Diamond Concrete Poem | (synthetic) |

Dickinson's "Tell all the truth but tell it slant" — often cited as her most aphoristic poem — appears here as the fourth most volatile poem in the corpus. Its explosive S₂ variance matches the poem's rhetorical structure: short controlled statements punctuated by sudden swerves.

Bök's lipogram *Eunoia* (Chapter E: only uses the vowel 'E') achieves both high mean and high variance — constraint-based writing forces unusual tokens at every position, compounding surprise.

---

## Smoothest Poems (lowest S₂ std)

| std S₂ | mean S₂ | Quadrant | Poem | Author |
|---|---|---|---|---|
| 1.85 | −1.49 | Q3 | News article prose | Control |
| 1.96 | −2.36 | Q3 | Academic prose | Control |
| 2.06 | −0.77 | Q3 | silencio | Eugen Gomringer |
| 2.09 | −0.78 | Q3 | Cooking Instructions (Found Poem) | Anonymous |
| 2.33 | −0.85 | Q3 | The Wanderer's Litany | Arthur Symons |
| 2.49 | −0.24 | Q4 | Psalm 136 (KJV) | Anonymous |
| 2.58 | −1.58 | Q3 | Simple narrative prose | Control |
| 2.49 | −0.24 | Q4 | Psalm 136 (KJV) | Anonymous |

Control prose texts anchor the smoothest end, confirming the classifier is working. But Gomringer's concrete poem "silencio" (a visual arrangement of the word "silencio" around a central blank) is the third smoothest item — smoothest *poem* in the corpus. The concrete poem achieves visual surprise through repetition while remaining informationally flat (the token "silencio" is predictable after context, and there is almost no token variety).

William Carlos Williams' "This Is Just to Say" (std = 2.61, mean = −1.37) also ranks among the smoothest — the poem's famous "surprise" is entirely semantic (the confession) rather than lexical. The tokens themselves are maximally predictable, confirming WCW's dictum "No ideas but in things" correlates with lexical plainness.

---

## Most Volatile Authors (minimum 2 poems)

| Author | n | mean S₂ | std S₂ | Quadrant |
|---|---|---|---|---|
| Christian Bök | 2 | +0.92 | 4.96 | Q1 |
| Allen Ginsberg | 2 | +0.74 | 4.69 | Q1 |
| Lorine Niedecker | 3 | −0.15 | 4.67 | Q1 |
| Robert Creeley | 2 | −0.07 | 4.54 | Q1 |
| Francis Thompson | 3 | +0.45 | 4.47 | Q1 |
| Gerard Manley Hopkins | 7 | −0.13 | 4.27 | Q1 |
| Hart Crane | 2 | +0.65 | 4.21 | Q1 |
| Matsuo Bashō | 4 | +0.03 | 4.17 | Q1 |
| E.E. Cummings | 3 | −0.80 | 4.31 | **Q2** |
| Robert Burns | 2 | −0.52 | 4.27 | **Q2** |

**Hopkins** (7 poems, all consistent) is the most reliable Q1 author by sample size — his sprung rhythm and diacritical coinages systematically push every poem into high-tension territory.

**E.E. Cummings** is Q2 (Ambush): high variance but below-median mean — his typographical innovations produce spikes, but his baseline vocabulary is accessible. This matches the reader experience: Cummings' lower-case poems *look* surprising but use common words.

---

## Key Takeaways

1. **No uncertainty principle**: Mean and std of S₂ are positively correlated (r = 0.667). Surprise propagates through poems rather than being rationed.

2. **Bimodal commitment**: 72% of poems fall into full commitment modes (Q1 or Q3). Mixed strategies are rare — poets are either in surprise space or they're not.

3. **The surrealist paradox**: Surrealism reads as cognitively surprising but is informationally smooth. Aesthetic surprise ≠ information-theoretic surprise.

4. **Language poetry is smooth**: Despite anti-syntactic form, Language poetry's lexical choices are predictable. It disrupts grammar, not vocabulary.

5. **War poetry and postcolonial = Ambush strategy**: Low baseline, high spikes — strategic conformity maximizes impact of deviations.

6. **Beat = 100% Q1**: The highest information-theoretic commitment of any era. Ginsberg et al. are genuinely, consistently surprising at the token level.

---

## Next Steps

- **Diachronic Q mapping**: Track how poets move through surprise space across their careers (do poets start Q3 and move to Q1? Or vice versa?)
- **Within-poem quadrant transitions**: Does a poem that opens Q3 close Q1? Map the intra-poem surprise trajectory as a Markov chain over quadrants.
- **The ambush trigger**: What is the semantic or structural trigger for the Q2 ambush spike? Test whether it correlates with enjambment, volta, or semantic field switch.
- **Extend to prose**: Plot literary fiction, genre fiction, journalism, and academic prose on the same (mean, std) plane to map where poetry sits relative to other registers.
