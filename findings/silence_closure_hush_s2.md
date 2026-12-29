# Silence Follow-up: Without "still", Position in Poem, Hush Effect

**Date:** 2026-12-29
**Experiment:** `experiments/silence_closure_hush_s2.py`
**Data:** `results/silence_closure_hush_s2.json`
**Builds on:** `sound_plant_vocabulary_s2.md`

## Question
The earlier silence premium (+2.15) included *still*, mostly an adverb. Does it survive without it? Do silence words cluster at poem endings? Do they lower next-token entropy?

## Results
- **Without *still*:** n=57, matched premium **+2.66**, 95% CI [+1.86, +3.55]. The effect is not a function-word artifact. It is larger once *still* is removed.
- **Position (matched premium, n):** first third +2.99 (25), middle +1.60 (13), last third +2.94 (19), last 10% +4.03 (7).
- **Share at the end:** 33% of silence words sit in the last third (baseline for all tokens 33.6%); 12% sit in the last 10% (baseline 10.4%). There is no clustering at poem endings. The final-10% premium is the largest, but n=7, so it is suggestive only.
- **Hush effect:** the entropy of the next token differs from the entropy-bin baseline by +0.11 bits, CI [−0.60, +0.83]. There is no detectable hush effect.

## Finding
The silence surprise is robust and is not driven by *still*. It is a position-independent lexical effect: silence words are surprising wherever they appear and do not make the following text more predictable. The "closure by silence" hypothesis is not supported by frequency. Only a weak hint remains that the few silence words in final lines are the most surprising.

## Caveats
- n=57 tokens; position bins are small (7–25).
- Hand-built lexicon; *quiet*, *dumb* and *hush* are polysemous, and word-level sense is not disambiguated.
- Hush test uses the integer-entropy bin of the silence token as its control. The control is rough.

## Next steps
1. Test the final-10% effect with more poems (add poems that end on silence).
2. Compare silence words against their antonym fields within the same poem.
3. Check whether silence premium varies by era.
