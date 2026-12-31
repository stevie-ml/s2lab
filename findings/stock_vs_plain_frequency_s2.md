# Stock vs plain: in-corpus word frequency and "model-expectedness" predict the matched S2 premium (2026-12-31)

Question (next step from `food_sleep_travel_s2.md`): is the "stock-poetic words are conformist" pattern a general law of word frequency? Method: matched S2 = S2 minus mean S2 of tokens in the same (entropy bin × line-final) cell, computed for every alphabetic token (510 poems), averaged per word type (n>=5; 1,570 types). Two "stockness" scores: (a) word frequency in this corpus; (b) alt-rate = how often the word appears in GPT-2's top-5 alternatives per occurrence (i.e. the model routinely expects it). Script: `experiments/stock_vs_plain_frequency_s2.py`; data: `results/stock_vs_plain_frequency_s2.json`.

| Word-frequency tercile | types | tokens | mean matched S2 | 95% CI |
|---|---|---|---|---|
| rare (5-7 uses) | 523 | 2,925 | +1.70 | [+1.57, +1.84] |
| mid (7-14) | 523 | 5,114 | +1.18 | [+1.07, +1.28] |
| common (14-3044) | 524 | 36,153 | -0.97 | [-1.01, -0.94] |

Spearman across types: frequency vs premium ρ = -0.34; alt-rate vs premium ρ = -0.59 (n=965 types with n>=8).
Alt-rate terciles: words rarely in GPT-2's top-5 average +1.54; words often there average -1.49 (e.g. ground, waves, great, ship, tree, thousand).

## Finding
The stock/plain split is general: the more a word is a conventional, model-expected poetic choice, the lower its matched premium; model-expectedness (ρ=-0.59) is a much better predictor than raw corpus frequency (ρ=-0.34). So the earlier per-field results (wine, path, ship conformist; walk, road, bed premium) are instances of one gradient, not field-specific facts.

## Caveats
Partly mechanical: S2 = surprisal - entropy, and expected words have low surprisal by construction, so alt-rate is not independent of the outcome (circularity risk); the entropy-bin control only partly absorbs it. Frequency is measured in a 510-poem corpus, not a prose reference. Per-type means with n=5-8 are noisy. Word-type-level averages weight each type equally within terciles' types but tokens are pooled in the CI.

## Next steps
Use an external unigram frequency (e.g. GPT-2 unconditional prior, or a prose word list) instead of in-corpus counts to break the circularity; test whether the same words flip sign when used as line-final rhymes; per-poet "stock reliance" score.
