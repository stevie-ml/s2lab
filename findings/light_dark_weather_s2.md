# Light, dark and weather vocabulary vs S2 (2026-12-20)

**Question:** Do the canonical poetic image-fields (light, dark, weather/season) carry different S2 than other words?

**Method:** `experiments/light_dark_weather_s2.py` → `results/light_dark_weather_s2.json`. English, non-control poems; alphabetic word tokens only; positions with p(newline) ≥ 0.9 excluded (stanza-break artifact). Baseline = all remaining word tokens (n=41,242, mean S2 ≈ 0.00). Bootstrap 95% CIs (1000 resamples).

| Lexicon | n | mean S2 | slot entropy | S2 of next word | Δ vs baseline [95% CI] |
|---|---|---|---|---|---|
| light (sun, star, flame, day…) | 387 | -0.517 | 8.12 | +0.43 | -0.52 [-0.92, -0.18] |
| dark (night, shadow, black…) | 280 | -0.381 | 7.85 | +0.85 | -0.38 [-0.83, +0.06] |
| weather/season (rain, wind, winter…) | 218 | +0.584 | 8.58 | +0.41 | +0.58 [+0.03, +1.11] |

Per word (n≥15): light -1.66, sun -1.52, night -1.45, fire -1.27, day -1.23, rain -0.86, dark -0.96 … but star +1.84, summer +1.16, darkness +0.70.

## Finding
- Light words are *conformist*: the model expects them (S2 significantly below baseline). Dark words trend the same way (CI crosses 0). The core light/dark vocabulary is the most predictable imagery in the corpus, plausibly because "light/night/day/sun" are high-frequency poetic defaults.
- Weather/season words are slightly *positive*, i.e. a poet reaching for rain/wind/summer is less expected than reaching for light.
- The word *after* a dark word has the highest S2 (+0.85): darkness predicts the following word to be less predictable (the poet elaborates after the default image), consistent with prior "post-cliché departure" findings.
- Caveat: small n per word; singular "star" vs plural "stars" diverge strongly (+1.84 vs -0.80), suggesting context/number effects rather than lexical identity.

## Next steps
- Control for word frequency (frequency_confound_audit) to test whether the light < weather gap is just GPT-2 unigram frequency.
- Split by era (does Romantic "light" differ from modernist "light"?).
- Test the next-word-after-dark effect against matched high-frequency nouns.
