# Per-poet stock reliance (leave-one-poet-out) vs matched S2 premium (2026-12-31)

Question (next step from `stock_vs_plain_frequency_s2.md`): the stock-vs-plain gradient was partly circular. Break it at the poet level. For each poet (>=400 clean alphabetic tokens, 29 poets), a word counts as "stock" if OTHER poets' mean matched S2 premium on it is negative (needs >=5 uses by others). Stock share = fraction of the poet's own tokens that are stock words; own premium = poet's mean matched S2 (S2 minus the entropy-bin x line-final cell mean). Script: `experiments/poet_stock_reliance_s2.py`; data: `results/poet_stock_reliance_s2.json`.

| Poet | tokens | stock share | own premium |
|---|---|---|---|
| Scottish ballad (trad.) | 600 | 0.563 | -0.02 |
| Hopkins | 912 | 0.593 | +0.88 |
| Swinburne | 581 | 0.607 | +0.04 |
| Keats | 2044 | 0.621 | +0.05 |
| Moore | 488 | 0.669 | +1.32 |
| Dickinson | 759 | 0.720 | +0.60 |
| Whitman | 1911 | 0.704 | -0.01 |
| Blake | 900 | 0.734 | -0.48 |
| Frost | 488 | 0.739 | -0.17 |
| Hebrew Bible | 746 | 0.770 | -0.43 |

(Full 29-poet table in the JSON; the range is 0.56-0.77.)

Spearman across poets: stock share vs own premium rho = -0.39 (n=29; p roughly 0.04, uncorrected, no bootstrap run).

## Finding
The word-level gradient survives out of sample: poets whose vocabulary is made of words that *other* poets use conformistly also tend to have lower own premium. Hopkins and Moore pair low stock share with a high premium. Frost, Blake and the Hebrew Bible pair high stock share with a negative premium. The effect is moderate, and there are clear exceptions: Dickinson (0.72, +0.60) and Pope (0.68, +0.57) sit high on both, so word choice alone does not decide a poet's premium. Syntax and placement matter too.

## Caveats
n=29 poets with uneven token counts (400-2600). "Stock" is a binary sign threshold on noisy per-word means. The corpus has duplicate author labels (Tennyson appears twice as "Alfred Lord Tennyson" and "Alfred, Lord Tennyson"; a poet-label cleanup would merge them). Another "poet" is the lab's own composition. Stock words dominate every poet (>56%), so the dynamic range is narrow.

## Next steps
Merge duplicate author labels; bootstrap over poems for CIs on rho; use a continuous stockness score (mean other-poet premium) instead of a sign threshold; test within-poet, across poems, whether stock share predicts poem-level premium.
