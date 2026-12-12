# Bifurcation Topology: How Poets Create Surprise
**Date:** 2026-12-12
**Experiment:** `experiments/bifurcation_topology.py`

## Question

When a poet deviates from expectation (high S2), *what is the shape of that deviation?* Three mechanistically distinct strategies exist:

- **Ambush** (entropy ≤ 3.0 bits at the deviation): The model was *confident* about what came next. The poet reversed a strong expectation. These are the most deliberate-feeling surprises.
- **Binary Fork** (entropy > 3.0 AND top-2 prob ≥ 0.50): The model was torn between *exactly two* specific alternatives. The poet chose a third path, stepping between clear options.
- **Semantic Fog** (entropy > 3.0 AND top-2 prob < 0.35): Probability mass spread across many options. The poet operates in genuinely open semantic territory where many words were equally plausible.

Artifact-free definition: positions where `p_newline > 0.30` are excluded to remove stanza-break contamination.

---

## Results: Overall Distribution

| Topology | Count | % of high-S2 | Mean S2 | Mean Entropy |
|---|---|---|---|---|
| **Ambush** | 1,000 | 6.7% | **6.99 bits** | 1.86 bits |
| **Binary Fork** | 1,847 | 12.4% | 5.59 bits | 4.24 bits |
| **Semantic Fog** | 9,655 | 64.8% | 4.36 bits | 8.34 bits |
| Mixed | 2,399 | 16.1% | 5.13 bits | 5.73 bits |

**Core finding:** 65% of all poetic deviations occur in contexts where the model already had *many* options — the poet is not reversing a confident prediction but choosing among genuinely open alternatives. True ambushes (reversals of confident expectations) are rare (7%) but produce the highest surprisal (mean S2 = 7.0, nearly twice the fog mean of 4.4).

---

## Ambush Examples (genuine reversals of confident predictions)

The model was confident — and wrong. These are the most striking deviations.

| Wrote | Model's Top-1 | Model's Top-2 | S2 | Poem |
|---|---|---|---|---|
| `badly` | `glass` | ` of` | 20.6 | Bishop, *One Art* |
| `observing` | `,` | `.` | 20.4 | Whitman, *Song of Myself* |
| `——` | ` to` | `.` | 16.1 | Plath, *Daddy* |
| `looking` | `ly` | `ness` | 11.3 | Ginsberg, *Supermarket in California* |
| `lies` | ` is` | `'s` | 8.0 | Arnold, *Dover Beach* |

**Notable:** In Bishop's *One Art*, the model expected `glass` (the poem's subject is breaking things — lose something, shatter glass) but Bishop wrote `badly` ("Accept the fluster of lost door keys, the hour *badly* spent"). The model's expectation reveals what the poem has primed us for; Bishop's ambush delivers the affective pivot.

---

## Binary Fork Examples (stepping between two clear alternatives)

The model was split between two specific options; the poet chose a third.

| Wrote | Model's Top-1 | Model's Top-2 | S2 | Poem |
|---|---|---|---|---|
| `Tennessee` | ` the` | ` my` | 14.2 | Stevens, *Anecdote of the Jar* |
| `certain` | ` the` | ` all` | 7.5 | Eliot, *Prufrock* |
| `land` | ` shop` | ` store` | 5.5 | Shelley, *Ozymandias* |
| `belongs` | ` as` | ` and` | 5.2 | Whitman, *Song of Myself* |

**Notable:** Stevens places "Tennessee" where the model expected an article ("the") or possessive ("my"). The proper noun names the place that is not the jar — anchoring the poem's tension between made artifact and wild landscape. The model imagined a generic article; Stevens delivered a specific geography. In *Ozymandias*, the model expected "shop" or "store" (commercial context) where Shelley wrote "land" — the word that collapses the empire into geology.

---

## Semantic Fog Examples (choosing in genuinely open space)

The model itself was uncertain; the poet's choice is surprising but not a reversal.

| Wrote | Model's Top-1 | Model's Top-2 | S2 | Poem |
|---|---|---|---|---|
| `Let` | ` the` | ` I` | 11.4 | Keats, *Ode to a Nightingale* |
| `lonely` | ` into` | ` around` | 11.4 | Wordsworth, *I Wandered Lonely* |
| `wandered` | `.` | `,` | 6.1 | Wordsworth, *I Wandered Lonely* |
| `pains` | ` creeps` | ` in` | 5.0 | Keats, *Ode to a Nightingale* |

**Notable:** Wordsworth's title-word "wandered" appears at a fog point — the model expected sentence-ending punctuation, but Wordsworth's syntax extends the clause. "Lonely" appears at another fog point (model: "into", "around" — implying directed movement), where Wordsworth gives us affective drift rather than directional travel.

---

## Topology by Era

| Era | n | Ambush% | Fork% | Fog% |
|---|---|---|---|---|
| song_lyrics | 78 | **17.9%** | 23.1% | 41.0% |
| beat | 194 | **14.9%** | 9.8% | 62.9% |
| triolet | 74 | 13.5% | 12.2% | 55.4% |
| objectivist | 173 | **13.3%** | 13.3% | 58.4% |
| black_arts | 50 | 12.0% | **24.0%** | 42.0% |
| prose_poetry | 301 | 9.0% | **20.3%** | 47.8% |
| double_dactyl | 53 | 7.5% | 7.5% | **77.4%** |
| romantic | 1,006 | 7.8% | 11.6% | **66.1%** |
| german_modernist | 64 | 9.4% | 9.4% | **71.9%** |

**Key pattern — Ambush strategies correlate with compression and oral tradition:** Song lyrics (17.9%) and Beat poetry (14.9%) have the highest ambush rates. These forms work with *rhythmic and sonic constraints* that force the poet toward confident reversals — the meter/rhythm creates a strong expectation, then the semantic choice overthrows it.

**Fog strategies correlate with complex syntax:** Double dactyl (77.4%) and romantic poetry (66.1%) operate most in genuinely open semantic territory. The complex periodic sentence creates syntactic contexts where many words are grammatically available; the poet's choice is surprising but not against a confident expectation.

**Binary forks in Black Arts and prose poetry:** These forms show elevated fork rates (24.0%, 20.3%) — suggesting they tend to operate at genuine binary semantic choice points, where two clear alternatives present themselves and the poet takes neither.

---

## Topology by Poet (top ambush-users)

| Poet | n | Ambush% | Fork% | Fog% |
|---|---|---|---|---|
| Lawrence Ferlinghetti | 52 | **30.8%** | 3.8% | 51.9% |
| Anne Bradstreet | 34 | **17.6%** | 14.7% | 52.9% |
| Charles Baudelaire | 36 | **16.7%** | 27.8% | 47.2% |
| Gertrude Stein | 127 | 15.0% | 17.3% | 49.6% |
| Marianne Moore | 196 | 13.8% | **24.5%** | 46.4% |
| George Oppen | 64 | 12.5% | 9.4% | 65.6% |

**Ferlinghetti** leads real poets in ambush rate (30.8%). His compressed, speech-driven verse creates many positions where GPT-2 is confident — and he consistently swerves away from the expected word. This aligns with his public reading style: the unexpected word lands with the force of a reversal.

**Marianne Moore** leads in binary fork rate (24.5%). This matches her method: extreme metrical/syllabic precision that creates two-option decision points, then highly unusual but controlled word choices.

---

## Hypothesis and Interpretation

The three topologies correspond to three distinct *poetic economies of surprise*:

1. **Ambush** = *maximum surprise per bit* — rare (7%), but each instance is worth ~7 bits of surprise. These are the moments poems turn on. The poet has built a confident expectation and then violates it.

2. **Binary Fork** = *navigating genuine alternatives* — the model already sees two paths; the poet takes a third. These moments feel like choices *between* meanings, like a poem steering between two equally plausible but different futures.

3. **Semantic Fog** = *operating in open space* — the dominant mode (65%). The model is uncertain; the poet's deviation is real but not a reversal. These are the high-entropy moments where language is naturally rich with possibility, and the poet selects from that richness.

**The implication:** Most poetic surprise does not feel "against" expectation — it feels like selection from abundance. Only 7% of high-S2 tokens are true "deliberate reversals." But those 7% produce disproportionate impact (mean S2 = 7.0 vs 4.4 for fog). Poems live in the fog but achieve their effects through ambush.

---

## Next Steps

1. **Semantic distance within fork types**: For binary forks, are the two alternatives semantically related or orthogonal? A "fork" between synonyms is different from a fork between antonyms.
2. **Positional analysis**: Are ambushes concentrated at LINE ENDINGS (metrically emphatic)? This would test whether sonic/rhythmic compression creates the conditions for ambush.
3. **Ambush density as poet fingerprint**: Build a "deliberateness index" = ambush% / (ambush% + fog%) as a measure of how often a poet fights against confident expectations vs. operates in open space. 
4. **Temporal evolution**: Does ambush% change across literary history? Do modernist poets have higher fog rates (deliberately working in open contexts) while Victorian poets favor more ambushes (strict meter creates confident expectations that can be violated)?
