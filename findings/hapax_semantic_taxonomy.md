# The Semantic Field Taxonomy of Hapax Tokens: What Kinds of Words Are Unique?

**Date:** 2026-12-15  
**Experiment:** `experiments/hapax_semantic_taxonomy.py`  
**Results:** `results/hapax_semantic_taxonomy.json`  
**Corpus:** 510 poems, 20,879 hapax tokens analyzed  
**Builds on:** `hapax_legomena_s2.md` (Dec 14, 2026)

---

## Background

Yesterday's hapax analysis established a core fact: tokens used only once in a poem carry significantly higher mean S₂ (+1.74) than repeated tokens. The finding established the *quantity* of the hapax premium — but not its *content*. Today's experiment asks: **what kinds of words are hapaxes?** Do different semantic fields carry different amounts of surprise? And do different literary eras have different characteristic hapax vocabularies?

We classified 20,879 hapax tokens across 510 poems into 10 semantic fields (nature, body, death/loss, love/desire, time/memory, spiritual/transcendent, urban/industrial, mind/thought, sound/music, color/light) plus an "unclassified" category for words that fall outside these fields.

---

## Finding 1: The Semantic S₂ Hierarchy

Not all hapax words are equally surprising. The 10 semantic fields form a clear hierarchy from most to least surprising:

| Semantic Field | n tokens | Mean S₂ | % Positive |
|----------------|----------|---------|-----------|
| **Unclassified** | 16,736 | **+2.25** | 63% |
| Love / Desire | 191 | **+1.56** | 61% |
| Time / Memory | 679 | **+1.53** | 54% |
| Spiritual / Transcendent | 177 | **+1.53** | 58% |
| Color / Light | 380 | **+1.27** | 50% |
| Sound / Music | 248 | **+1.20** | 57% |
| Death / Loss | 361 | **+1.10** | 52% |
| Mind / Thought | 214 | **+1.05** | 52% |
| Nature | 982 | **+0.62** | 49% |
| Urban / Industrial | 314 | **+0.16** | 46% |
| **Body** | 597 | **−0.33** | 40% |

**Two anomalies stand out:**

**Nature hapaxes are least surprising (+0.62).** Despite nature being quintessential poetic vocabulary, GPT-2 anticipates nature words so pervasively in poetry contexts that even uniquely-appearing nature words barely register as deviations. The model is primed: "in poetry, nature is always possible." This confirms that semantic field *expectedness* — not word frequency — drives the nature result. Even a word appearing only once in a poem can be predicted by the model if the whole poem signals its semantic territory.

**Body hapaxes have *negative* mean S₂ (−0.33).** Body vocabulary (hand, eye, blood, bone, face) is so embedded in GPT-2's poetry prediction that the model *almost always* anticipates body words as continuations of poetic contexts. When a poet writes a body word for the first (and only) time in a poem, the model had already been anticipating it. This is the **"body trap"**: body vocabulary is permanently "on standby" in GPT-2's poetry predictions, even when it hasn't appeared yet.

**The "field-defying" premium is largest.** The 80% of hapax tokens that fall outside all 10 fields — proper nouns, technical vocabulary, invented words, rare archaic terms — carry S₂ = +2.25, the highest by far. The most extreme Straussian gaps happen when poets reach entirely outside language's established categories. No semantic field captures what makes poetry most surprising.

---

## Finding 2: Extreme Single-Token Cases

Highest-S₂ hapax examples per field (tokens appearing once in a poem, with extreme deviation):

| Field | Token | S₂ | Era |
|-------|-------|-----|-----|
| Death/Loss | "die" | **+36.38** | mid_century |
| Color/Light | "dark" | **+35.14** | 19th_century |
| Nature | "water" | **+31.17** | modernist |
| Time/Memory | "times" | **+27.33** | victorian |
| Time/Memory | "always" | **+25.91** | surrealist |
| Urban/Ind. | "store" | **+14.44** | metaphysical |
| Body | "arm" | **+14.34** | surrealist |
| Mind/Thought | "absurdity" | **+13.85** | beat |
| Spiritual | "almighty" | **+13.58** | old_english |

**Interpretive note:** The highest single hapax S₂ belongs to the word "die" in a mid-century poem (S₂ = +36.38). The word "die" is *common* in poetry overall, but the specific context in that poem rendered it unpredictable — the model was confident something else was coming. This is the **precise Straussian gap**: not a rare word, but a common word deployed in a context where language would not expect it.

---

## Finding 3: Era Signature Fields

For each era, which semantic fields are overrepresented in the hapax vocabulary (relative to the global distribution)?

Selected signature findings (minimum 20 hapax tokens in era):

| Era | Top Signature Field | Overrep | Mean S₂ | Interpretation |
|-----|--------------------|---------|---------|-|
| Concrete | Urban / Industrial | **10.1×** | +2.22 | Concrete poetry's vocabulary is dominated by urban/material objects even in unique-use words |
| Biblical | Spiritual / Transcendent | 4.8× | −1.16 | As expected; but *low S₂* — these words are entirely predictable in biblical contexts |
| Haiku | Sound / Music | 4.9× | +6.41 | Haiku uniquely emphasize sound/silence; when they deploy these words as hapaxes, it's maximally surprising |
| Old English | Spiritual / Transcendent | 4.0× | +3.97 | Spiritual hapaxes in Old English are *both* expected thematically and surprising informationally |
| Mystical | Spiritual / Transcendent | 3.5× | **+4.10** | Highest S₂ for the spiritual field across any era — mystical poets use spiritual vocabulary in genuinely unexpected ways |
| Ballad | Love / Desire | 3.4× | +2.77 | Ballads are love poems at their structural core |
| Song Lyrics | Urban / Industrial | 3.7× | −0.05 | High frequency of urban hapaxes with *near-zero* S₂ — pop lyric urban vocabulary is predictable |
| Deep Image | Urban / Industrial | 4.6× | +1.72 | Surprising: deep image poetry (Bly, Wright) has an urban hapax signature — the unexpected intrusion of industrial imagery into nature poetry |
| Romantic | Spiritual / Transcendent | 1.7× | +1.43 | Romantic poets overuse spiritual vocabulary as hapaxes — but nature, their supposed signature, appears at only 1.3× |
| Beat | Mind / Thought | 1.4× | +8.88 | Beat poets' mind/thought hapaxes are *extremely* high S₂ — cognitive language appears in genuinely unexpected positions |
| Confessional | Color / Light | 2.0× | +3.34 | Confessional poets uniquely emphasize color as a hapax device, with high S₂ — Plath-era precision |

---

## Finding 4: The Biblical Paradox

Biblical poetry has the highest overrepresentation of spiritual vocabulary (4.8×), but those hapaxes have *negative* mean S₂ (−1.16). This is the inverse of what we'd expect from the Straussian framework. 

**Interpretation:** Biblical spiritual vocabulary (God, holy, prayer, heaven, grace) is so contextually expected in a biblical poem that GPT-2 anticipates it throughout — even when the poet is using it for the first (and only) time. Biblical spiritual hapaxes are lexically unique within the poem but informationally redundant. The semantic field has been so thoroughly established by the poem's overall signal that individual deployments of field vocabulary, even unique ones, carry no surprise premium.

This contrasts with Mystical poetry (3.5×, S₂ = +4.10) — where spiritual vocabulary as hapaxes *is* surprising. Mystical poets use spiritual language in unexpected syntactic and contextual positions, while biblical poets operate within a recognized genre contract that pre-satisfies GPT-2's predictions.

---

## Finding 5: The Deep Image Anomaly

Deep image poetry (Bly, Wright, Merwin) is typically characterized by imagery drawn from the natural world — water, darkness, stone. Yet its **top hapax signature field is Urban/Industrial** (4.6×, S₂ = +1.72), well above its nature signature.

This may reflect a core mechanism of deep image poetry: the *intrusion* of the urban or industrial into natural contexts creates the poem's signature uncanny quality. When Bly writes about a farm implement, or Wright about a factory in a meadow, those urban words appear as hapaxes in an otherwise nature-saturated poem — and their singularity (they appear only once) heightens the contrast. The hapax signature reveals the **intruder vocabulary** that defines a movement, not its dominant vocabulary.

---

## Summary of Key Findings

1. **Semantic fields form a surprise hierarchy**: Unclassified ≫ Love > Time > Spiritual > Color > Sound > Death > Mind > Nature > Urban > Body
2. **Nature hapaxes are surprisingly low-surprise** (+0.62): GPT-2 always anticipates nature in poetry
3. **Body hapaxes have negative S₂** (−0.33): body vocabulary is permanently "on standby" in GPT-2's poetry predictions
4. **The unclassified premium is largest** (+2.25): the most surprising hapaxes are words no field can capture
5. **Concrete poetry**: 10× urban vocabulary — the most extreme era-field signature in the corpus
6. **Haiku sound hapaxes** are extremely high-S₂ (+6.41): sound/silence vocabulary is both thematically central and informationally powerful in haiku
7. **Biblical paradox**: highest spiritual overrepresentation (4.8×) with *negative* S₂ (−1.16) — contextual expectation preempts surprise
8. **Deep image anomaly**: urban vocabulary as the top hapax signature field, revealing the intruder device that defines the movement

---

## Suggested Next Steps

1. **Within the unclassified category**: break down into proper nouns, Latinate vocabulary, compounds, nonce words — to understand what accounts for the highest S₂ premium
2. **The intruder device**: formalize the "field intrusion" mechanism seen in deep image poetry — systematically identify poems where the highest-S₂ hapax is from a field opposite to the dominant field
3. **Diachronic field shifts**: do semantic field signatures of hapax vocabulary shift over literary history? Map the nature → urban transition across centuries
4. **The body trap in prose**: does body vocabulary have negative S₂ in prose too, or is this a poetry-specific effect where the model has learned to expect body language in poetic contexts specifically?
