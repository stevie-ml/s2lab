# Topology Transition Entropy: Measuring Stylistic Coherence

**Date:** 2026-12-16  
**Experiment:** `experiments/topology_transition_entropy.py`  
**Results:** `results/topology_transition_entropy.json`  
**Corpus:** 478 poems, 165 poets with ≥25 high-S₂ events  
**Builds on:** `topology_transitions.md` (Dec 13), `bifurcation_topology.md` (Dec 12)

---

## Research Question

The topology_transitions experiment established that poets differ in their mix of Ambush / Binary Fork / Semantic Fog / Mixed surprise types, and that there is modest Markov structure to surprise sequences. But it did not ask: **how predictable is each poet's topology sequence?**

This experiment computes the **conditional transition entropy H(next\_topo | current\_topo)** for each poet as a measure of **topological coherence** (stylistic predictability in surprise type).

**Low entropy** = poet's surprise sequences are stereotyped. Given the current surprise type, the next one is highly predictable.  
**High entropy** = poet switches topology types unpredictably. Any surprise type can follow any other.

Maximum possible entropy over 4 topologies = **2.00 bits**. The global corpus baseline = **1.48 bits**.

---

## Key Finding 1: Poets Are More Topologically Coherent Than the Pooled Corpus

| Measure | Value |
|---|---|
| Maximum possible entropy (4 types) | 2.00 bits |
| Global corpus conditional entropy (all poets pooled) | 1.48 bits |
| Poet entropy **mean** | 1.29 bits |
| Poet entropy **std** | 0.25 bits |

The global corpus scores 1.48 bits because it pools many poets with different styles. Individual poets average 1.29 bits — **0.19 bits below the pooled baseline** — confirming that stylistic fingerprinting is real: each poet introduces topological regularity that disappears when you mix everyone together.

---

## Key Finding 2: High-Ambush Poets Are *Less* Topologically Coherent (r = +0.56)

**Pearson r (entropy vs. Ambush%) = +0.56**

This is counter-intuitive: you might expect poets who make confident-reversal (Ambush) choices to be more stylistically crisp and predictable. The opposite is true. Poets who use Ambush frequently are topologically *less* predictable — their surprise sequences vary more.

**Interpretation:** The Ambush topology is disruptive. When a poet has 10%+ Ambush events, they are mixing confident reversals (which require low-entropy context) with foggy moments (high-entropy context). This forced mixing of radically different context states produces topology sequences that resist prediction. By contrast, poets who live almost entirely in Fog have an overwhelmingly stable self-reinforcing state: Fog → Fog → Fog. Their topology is "boring" precisely because they never commit to confident territory.

---

## Key Finding 3: Most and Least Coherent Poets

### Most Topologically Coherent (H < 0.95 bits)

| Poet | Era | H(trans) | Ambush% | Fog% | Dominant |
|---|---|---|---|---|---|
| William Dunbar | plague_poetry | **0.52** | 1.6% | 91.8% | Fog→Fog |
| Ernest Dowson | villanelle | **0.58** | 10.7% | 85.7% | Fog→Fog |
| Henry Vaughan | metaphysical | **0.65** | 0.0% | 86.7% | Fog→Fog |
| Phillis Wheatley | 18th_century | **0.68** | 3.6% | 85.7% | Fog→Fog |
| Anonymous (Gilgamesh, trans. Gumme) | ancient | **0.72** | 2.6% | 84.2% | Fog→Fog |

All five most-coherent poets have near-zero Ambush and 84–92% Fog. Their Markov chains converge to stationary distributions that are 65–92% Fog. The surprise sequences are almost entirely fog→fog→fog. This reflects highly regularized syntax and diction: GPT-2 is chronically uncertain about these poets, so surprise never comes from confident expectation reversal.

**William Dunbar** (Scottish medieval, plague poetry) is the single most coherent: H=0.52. His diction is archaic, highly regularized metrically, and GPT-2 almost never builds confidence that gets reversed.

### Least Topologically Coherent (H > 1.75 bits)

| Poet | Era | H(trans) | Ambush% | Fog% | Dominant |
|---|---|---|---|---|---|
| Anonymous (KJV translation) | biblical | **1.83** | 19.0% | 32.8% | Fog→Mixed |
| Anonymous (Hebrew Bible) | biblical | **1.77** | 9.6% | 41.7% | Fog→Fog |
| Terrance Hayes | contemporary | **1.77** | 18.5% | 44.4% | Fog→Fog |
| Anonymous (found text) | found_poetry | **1.78** | 13.9% | 46.8% | Fog→Fog |
| Marianne Moore | modernist | **1.75** | 13.8% | 46.4% | Fog→Fog |

**KJV translation** is the least coherent poet in the corpus (H=1.83, approaching the maximum of 2.0). The KJV's parallelism alternates wildly between confident rhythmic predictions (Ambush zone) and open lexical territory (Fog), and its compound epithets and catalogue structures create genuine Binary Fork moments. No single topology dominates.

**Marianne Moore** (H=1.75) is the most topologically chaotic among canonical literary poets — consistent with her encyclopedic range: zoology, engineering, sports, moral philosophy. Her vocabulary creates confident GPT-2 predictions which she systematically reverses, but she also spends time in highly open territory. The alternation is genuinely unpredictable.

---

## Key Finding 4: Era-Level Topology Coherence

| Era (most coherent) | H(trans) | Ambush% | Fog% |
|---|---|---|---|
| **double_dactyl** | 1.05 | 7.5% | 77.4% |
| **metaphysical** | 1.07 | 2.2% | 76.2% |
| **haiku** | 1.08 | 10.0% | 70.0% |
| **clerihew** | 1.08 | 1.5% | 75.4% |
| **classical_chinese** | 1.10 | 5.4% | 71.4% |
| mystical | 1.10 | 3.8% | 72.4% |

| Era (least coherent) | H(trans) | Ambush% | Fog% |
|---|---|---|---|
| **song_lyrics** | 1.85 | 17.9% | 41.0% |
| **biblical** | 1.85 | 11.8% | 39.6% |
| **black_arts** | 1.77 | 12.0% | 42.0% |
| **prose_poetry** | 1.76 | 9.0% | 47.8% |
| **found_poetry** | 1.72 | 11.9% | 53.1% |

**The pattern is striking.** Formal, constrained poetic forms (double dactyl, haiku, clerihew) = most topologically coherent. These forms impose tight metrical and lexical constraints; GPT-2 encounters a regularized environment where surprise types cycle in predictable ways.

Open, parallelistic, oral, or heterogeneous forms (song lyrics, biblical, prose poetry) = most topologically varied. These forms permit wild shifts between confident rhythmic contexts and open lexical territory.

The **metaphysical poets** (Donne, Herbert, Vaughan) are the second most coherent era — counter-intuitive given their intellectual complexity. But their very elaborate syntactic structures keep GPT-2 perpetually in Fog: they're so syntactically unpredictable that GPT-2 never builds confidence, so there is no Ambush zone to disrupt the Fog→Fog chain.

---

## Key Finding 5: Which Topology Is Most "Destabilizing"?

After which source topology is the next transition most unpredictable?

| Source Topology | Avg H(next) | Interpretation |
|---|---|---|
| semantic_fog | **1.38 bits** | Most unpredictable gateway — Fog dissolves to anything |
| ambush | 1.31 bits | Ambush disrupts but moderately |
| binary_fork | 1.29 bits | Fork is relatively stable |
| **mixed** | **1.23 bits** | Most predictable — Mixed tends to self-persist |

**Semantic Fog is the most volatile state**: once in Fog, you can go anywhere. This confirms the finding from topology_transitions that fog is a "self-sustaining" state at the per-poet level but (here) across poets, it's the most unpredictable transition gateway.

**Mixed is the most stable**: after a Mixed topology event, the next event is most predictable. This makes sense — Mixed territory (between Binary Fork and Fog thresholds) is a holding state that the poet can easily return to.

---

## Key Finding 6: Stationary Distributions Reveal Long-Run Style

The stationary distribution of a poet's topology Markov chain shows where their "surprise ecology" converges in the long run.

**Most coherent poets** converge almost entirely to Fog (William Dunbar: 92% Fog at stationarity). Their poetry is an attractor in Fog-space.

**Least coherent poets** (KJV, Hebrew Bible, Terrance Hayes) converge to distributions spread across all four topologies — no single state dominates. The KJV converges to: Amb:0.20, Fork:0.21, Fog:0.32, Mix:0.28 — almost perfectly flat.

**Marianne Moore's** stationary: Amb:0.14, Fork:0.25, Fog:0.47, Mix:0.14. Unusually high Binary Fork at stationarity (25%) — she is more likely than other modernists to operate in the zone where GPT-2 is split between two alternatives, then step between them.

---

## Synthesis: The Topology Coherence Spectrum

The data reveals a **coherence spectrum** governed by two forces:

1. **Syntactic constraint** (High: metaphysical, haiku) → low entropy because GPT-2 stays perpetually uncertain (Fog) → self-reinforcing Fog state
2. **Parallelistic / oral structure** (High: biblical, song lyrics) → high entropy because confident rhythmic contexts (enabling Ambush) alternate with open lexical territory

The surprising result is that **topological coherence correlates negatively with ambush use** (r=+0.56). Poets who surprise us most within-context (Ambush) are also the most stylistically varied across context types. The poets who seem "boldest" (high Ambush%) are, paradoxically, the most topologically chaotic.

---

## Suggested Next Steps

1. **Form-stratified transition entropy**: Compare topology entropy within sonnets vs. free verse vs. ballad stanza — holding era and author constant. Does the form itself constrain topology sequences?
2. **Entropy volatility within career**: For poets with many poems, does transition entropy change across their career (do poets become more or less topologically coherent over time)?
3. **Mutual information between adjacent poems**: For poets with ordered poem sequences, does poem N's dominant topology predict poem N+1's dominant topology? (The "inter-poem topology inheritance" question from Dec 13.)
4. **Entropy as a readability proxy**: Compare topology transition entropy against readability scores and reader response data — do high-entropy poets receive more "difficult" ratings?
