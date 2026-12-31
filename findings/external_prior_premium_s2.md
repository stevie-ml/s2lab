# External prior test: the stock-vs-plain gradient is in-corpus frequency, not out-of-context word expectedness (2026-12-31)

Follow-up to `stock_vs_plain_frequency_s2.md`, whose alt-rate predictor (rho -0.59) was circular with S2. Here "stockness" is an independent prior: GPT-2's unconditional probability of the whole word (all subwords, leading space) after `<|endoftext|>`, in bits. Same 1,570 word types (n>=5), same matched S2 premium (entropy-bin x line-final control, p(newline)<0.9 filtered). Script: `experiments/external_prior_premium_s2.py`; data: `results/external_prior_premium_s2.json`.

| Quantity | Spearman rho |
|---|---|
| prior vs matched premium | -0.039 (bootstrap 95% CI -0.107, +0.003) |
| in-corpus frequency vs premium | -0.342 |
| prior vs in-corpus frequency | +0.522 |
| partial: prior vs premium given frequency | **+0.173** (sign flips) |

| Prior tercile | types | tokens | mean premium |
|---|---|---|---|
| low prior | 523 | 4,617 | +0.66 |
| mid | 523 | 6,872 | +0.66 |
| high prior (for, or, the, is, in, to, of, and) | 524 | 32,703 | -0.97 |

Within corpus-frequency terciles (low vs high prior half): rare +1.40 vs +2.00; mid +0.84 vs +1.51; common -0.02 vs -1.21.

## Finding
With an independent prior, the gradient mostly disappears. A word's generic (context-free) commonness explains almost none of its premium; the negative pooled effect is carried by function words (the top tercile is dominated by for/or/the/is/in/to/of/and, 71% of tokens). Controlling for in-corpus frequency, higher-prior words actually carry *more* premium (partial rho +0.17). So the earlier "stock poetic words are conformist" result seems to reflect context-specific expectedness (the model predicting the word in its poem context, as captured by alt-rate) and/or the poetry-specific frequency, not generic word commonness. Part of the earlier rho -0.59 was therefore plausibly the S2 circularity flagged in its caveats.

## Caveats
The lowest-prior tercile is polluted by subword fragments ("oured", "acles", "ilies"), arising from the tokenization of split words, inflating its noise; the prior ignores inflection/capitalization (lowercased). Type-level n=5-8 means are noisy. The BOS-conditioned prior is a weak proxy for unigram frequency (a proper prose corpus count would be better).

## Next steps
Replace the BOS prior with real external unigram counts (e.g. wordfreq or a Gutenberg prose sample); rerun excluding function words and subword fragments; compare "in-poem-context expectedness" to "poetry-specific frequency" with a partial-correlation or regression to separate the two.
