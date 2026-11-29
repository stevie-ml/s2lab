# Rare Vocabulary vs. Contextual Reframing: Two Paths to Poetic Surprise

**Date:** 2026-11-29
**Research question:** When a poem achieves high S₂, is it because the poet chose a rare, unusual word (lexical rarity strategy) or because they used a common word in a position where GPT-2 was confident something else would appear (contextual reframing strategy)?

---

## Why This Matters

The Straussian gap (S₂ = surprisal − entropy) captures how much the poet's choice exceeds what the model's context-conditioned distribution predicted. But this gap can open in two structurally different ways:

1. **Rare vocabulary strategy**: The poet writes `phosphorescent` where GPT-2 almost never predicts it regardless of context. The word's low marginal frequency drives the surprise.
2. **Contextual reframing strategy**: The poet writes `nothing` where GPT-2 was 80% confident a noun phrase would continue. It's a common word in an unexpected slot.

These are distinct poetic operations. The rare-word strategy is about *lexical selection* — the poet reaching into an unusual register. The contextual strategy is about *syntactic/semantic placement* — the poet violating the grammar of expectation with everyday material.

---

## Method

- Corpus: 457 texts, all tokens with p(newline) < 0.9 and content-word filter
- For each unique word (≥ 5 appearances): compute avg_s2, avg_rank (rank in GPT-2's output distribution)
- **avg_rank > 100**: model rarely predicts this word at all → RARE VOCABULARY
- **avg_rank ≤ 100 but avg_s2 > 1.0**: model sometimes predicts it, but poet uses it in high-confidence slots → CONTEXTUAL REFRAME
- Analyze which strategy dominates by era and poet

---

## Results

### Strategy Classification

| Strategy | Words | Description |
|---|---|---|
| RARE_VOCAB | 537 | High avg_s2 AND high avg_rank (model rarely expects it) |
| CONTEXTUAL_REFRAME | 51 | High avg_s2 BUT low avg_rank (common word, surprising position) |
| MODERATE | 466 | Mixed S₂ profile |
| PREDICTABLE | 325 | Consistently low S₂ |

### S₂ Quartile × Token Frequency

As tokens become more surprising (higher S₂ quartile), does avg_rank increase?

| Quartile | Words | Avg S₂ | Avg Rank | Avg Prob | % Rare Vocab (rank > 100) |
|---|---|---|---|---|---|
| Q1 (most predictable) | 344 | -1.288 | 132.4 | 0.1958 | 36.3% |
| Q2 | 344 | 0.109 | 242.5 | 0.1592 | 58.1% |
| Q3 | 344 | 1.300 | 412.8 | 0.0748 | 80.8% |
| Q4 (most surprising) | 347 | 3.661 | 1081.0 | 0.0332 | 96.5% |

### Finding 1: Rare and Common Words Both Contribute to Surprise

96% of Q4 (most surprising) words have avg_rank > 100 (true lexical rarities). The remaining 4% are contextual reframings.

---

### Top RARE-VOCABULARY Surprises

Words that are intrinsically unusual — GPT-2 almost never predicts them regardless of context.

| Word | Count | Avg S₂ | Avg Rank | % Time +S₂ | High-S₂ Poets |
|---|---|---|---|---|---|
| del | 5 | 10.856 | 2554 | 100% | Emily Dickinson, Francis Thompson, Henry Vaughan |
| fearful | 5 | 10.327 | 16614 | 60% | Walt Whitman |
| hum | 6 | 9.023 | 1238 | 100% | Kamau Brathwaite, Sappho, Traditional (English) |
| è | 11 | 8.417 | 1386 | 91% | Claude McKay, Francis Thompson, Frank O'Hara |
| trave | 5 | 8.249 | 7398 | 80% | John Keats, Walter de la Mare |
| gro | 8 | 8.186 | 3227 | 75% | Alexander Pope, Lawrence Ferlinghetti, Marianne Moore |
| par | 5 | 7.970 | 1239 | 100% | Barbara Guest, Cui Hao, Harryette Mullen |
| learn | 5 | 7.787 | 4934 | 80% | Lorine Niedecker, Synthetic (stanza-break α inheritance test), Walt Whitman |
| tonight | 7 | 7.676 | 860 | 100% | Anonymous (found text), Edna St. Vincent Millay, Matthew Arnold |
| pat | 5 | 7.602 | 1741 | 100% | Anne Waldman, John Milton, Marianne Moore |
| owers | 6 | 7.437 | 136 | 67% | Alfred Lord Tennyson, Alfred, Lord Tennyson, Thomas Hardy |
| list | 7 | 7.325 | 1757 | 100% | Alfred Lord Tennyson, Alfred, Lord Tennyson, Louis Zukofsky |
| imm | 5 | 7.057 | 2641 | 100% | Alfred Lord Tennyson, Dante Gabriel Rossetti, Emily Dickinson |
| june | 5 | 7.004 | 4786 | 100% | Anne Sexton, Emily Dickinson, Gwendolyn Brooks |
| bes | 8 | 6.992 | 2539 | 100% | Gertrude Stein, Marianne Moore, Maya Angelou |

### Top CONTEXTUAL-REFRAME Surprises

Common words placed in slots where GPT-2 was confident something else was coming.

| Word | Count | Avg S₂ | Avg Rank | % Time +S₂ | High-S₂ Poets |
|---|---|---|---|---|---|
| along | 6 | 5.061 | 84 | 100% | John Keats, Omar Khayyam (trans. FitzGerald, 1859), Robert Browning |
| oc | 5 | 3.221 | 19 | 80% | Allen Ginsberg, Matthew Arnold, Synthetic (OuLiPo N+7 test case) |
| most | 12 | 3.073 | 85 | 83% | Alfred Lord Tennyson, Anonymous (Hebrew Bible), John Dryden |
| together | 14 | 2.890 | 94 | 79% | Alexander Pope, Charles Bernstein, Christina Rossetti |
| across | 7 | 2.659 | 58 | 100% | C.K. Williams, Control, John Keats |
| bore | 5 | 2.468 | 86 | 80% | Rupert Brooke, Thomas Hardy, William Blake |
| pped | 5 | 2.415 | 10 | 40% | Louis Zukofsky |
| ive | 5 | 2.295 | 89 | 60% | Robert Browning, Thomas Hardy |
| thursday | 9 | 2.287 | 85 | 78% | Anonymous (found text), César Vallejo, César Vallejo (trans. Thomas Merton) |
| between | 17 | 2.144 | 73 | 76% | Anonymous (found text), Emily Dickinson, Gottfried Benn |
| without | 27 | 2.123 | 46 | 78% | Agha Shahid Ali, Anne Sexton, Anonymous (found text) |
| after | 23 | 2.103 | 97 | 74% | Alfred, Lord Tennyson, Anonymous (found text), Austin Dobson |
| until | 13 | 1.939 | 67 | 77% | Charles Baudelaire, John Keats, Pablo Neruda |
| against | 17 | 1.869 | 88 | 71% | Amy Lowell, Robert Creeley, Synthetic (shadow-poem meta-poem) |
| ake | 5 | 1.852 | 66 | 60% | Michael Drayton |

---

### By Era: Which Eras Favor Each Strategy?

Percentage of high-S₂ content tokens (S₂ > 1.0) that are RARE VOCABULARY (rank > 100):

| Era | High-S₂ Tokens | % Rare Vocab | % Contextual | Dominant Strategy |
|---|---|---|---|---|
| clerihew | 67 | 88% | 12% | Rare vocab |
| beat | 188 | 82% | 18% | Rare vocab |
| villanelle | 74 | 81% | 19% | Rare vocab |
| persian | 92 | 78% | 22% | Rare vocab |
| german_expressionist | 205 | 78% | 22% | Rare vocab |
| metaphysical | 186 | 78% | 22% | Rare vocab |
| haiku | 67 | 78% | 22% | Rare vocab |
| victorian | 1411 | 77% | 23% | Rare vocab |
| modernist | 788 | 77% | 23% | Rare vocab |
| 18th_century | 352 | 77% | 23% | Rare vocab |
| elegy | 289 | 76% | 24% | Rare vocab |
| parody | 145 | 76% | 24% | Rare vocab |
| ballad | 173 | 76% | 24% | Rare vocab |
| old_english | 148 | 76% | 24% | Rare vocab |
| protest_political | 53 | 75% | 25% | Rare vocab |
| ekphrastic | 438 | 75% | 25% | Rare vocab |
| war_poetry | 157 | 75% | 25% | Rare vocab |
| fixed_form | 153 | 75% | 25% | Rare vocab |
| nonsense | 90 | 74% | 26% | Rare vocab |
| 19th_century | 736 | 74% | 26% | Rare vocab |

---

### By Poet: Who Uses Which Strategy?

**Most rare-vocabulary poets** (surprise through unusual words):

| Poet | High-S₂ Tokens | % Rare Vocab |
|---|---|---|
| Oscar Wilde | 21 | 95% |
| Austin Dobson | 18 | 94% |
| Lawrence Ferlinghetti | 40 | 92% |
| A.E. Housman | 25 | 92% |
| Gwendolyn Brooks | 22 | 91% |
| Horace (trans. Howes, 1849) | 30 | 90% |
| Gottfried Benn | 49 | 90% |
| Cui Hao | 19 | 89% |

**Most contextual-reframing poets** (surprise through common words in unexpected slots):

| Poet | High-S₂ Tokens | % Contextual |
|---|---|---|
| Killarney Clary | 26 | 65% |
| Rae Armantrout | 20 | 65% |
| Synthetic (shadow-divergence test case) | 30 | 63% |
| Control | 20 | 60% |
| Charles Reznikoff | 25 | 60% |
| Sonia Sanchez | 17 | 59% |
| Anonymous (KJV, found text) | 30 | 57% |
| Russell Edson | 48 | 56% |

---

## Interpretation

### The Two Economies of Poetic Surprise

**Rare-vocabulary surprise** (lexical path) is the strategy of poets who reach into Latin, Greek, archaism, technical registers, or invented forms. The surprise is "vertical" — moving up or down in the register hierarchy. The model's uncertainty is high because the word itself is infrequent in its training distribution.

**Contextual-reframe surprise** (syntactic path) is the strategy of poets who use the same words as prose but redistribute them. The surprise is "horizontal" — moving across the expectation space without leaving the common lexicon. The model is *confident* about what should come next and is then wrong despite — or because of — the word's ordinariness.

### Why This Distinction Matters

- Rare-vocab surprises tend to be *portable* across time — the word "phosphorescent" is rare regardless of era or reader
- Contextual surprises may be *culturally contingent* — what GPT-2 finds surprising in context reflects the statistical regularities of its training corpus (mostly contemporary English)
- A poet who achieves high S₂ through contextual reframing is specifically exploiting the gap between language's learned expectations and what the poem does with ordinary material

### Suggested Next Steps

1. Test whether rare-vocab S₂ is stable across model sizes (GPT-2 small vs medium) while contextual S₂ varies
2. Build a "contextual reframe lexicon" for each major poet — the words they systematically deploy against expectation
3. Check whether formal poetry (sonnets, villanelles) must use the contextual path (can't freely import rare vocabulary without violating meter)
