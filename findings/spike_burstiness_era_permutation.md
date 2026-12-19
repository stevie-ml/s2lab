# Spike burstiness by era: permutation test mostly confirms the null (2026-12-19)

**Question:** Last run's burstiness experiment (`spike_burstiness.md`) flagged era-level hints (imagist, found, prose poetry bursty; fixed-form, metaphysical regular) and listed "permutation p-values per era" and "other thresholds" as next steps. This run does both.

**Method** (`experiments/spike_burstiness_era_perm.py`, results in `results/spike_burstiness_era_perm.json`): per poem, excess burstiness = B_observed minus the mean B over 200 within-poem token shuffles (poems >=40 tokens, >=5 inter-spike intervals). Per era with n>=8, the mean excess is compared with the mean excess of 5000 random same-size poem subsets (two-sided). Thresholds: S2 > 3, 5, 8 bits.

| Threshold | Poems | Mean excess B | Mean z vs shuffle |
|---|---|---|---|
| 3 bits | 457 | +0.002 | -0.02 |
| 5 bits | 441 | +0.007 | +0.02 |
| 8 bits | 340 | -0.004 | -0.11 |

**Corpus level:** a null at every threshold. Spike timing within a poem is indistinguishable from random order.

**Era level (uncorrected p; roughly 56 era-threshold tests, so about 3 hits at p<0.05 are expected by chance):**

| Era | n | excess @3 (p) | excess @5 (p) | excess @8 (p) |
|---|---|---|---|---|
| new_york_school | 26/24/12 | +0.040 (.062) | +0.050 (.085) | +0.102 (.014) |
| prose_poetry | 12/10/- | +0.079 (.016) | +0.067 (.112) | - |
| found_poetry | 9/8/- | +0.050 (.186) | +0.090 (.058) | - |
| ghazal | 8/8/8 | +0.074 (.060) | +0.008 (.98) | -0.142 (.011) |
| fixed_form | 8/8/8 | -0.020 | -0.062 (.109) | -0.044 |
| metaphysical | 8/8/- | -0.054 (.142) | -0.056 (.138) | - |
| romantic | 24/24/20 | -0.036 (.086) | -0.022 | -0.055 (.133) |

**Findings:**
1. The earlier "fixed-form and metaphysical are regular" hint does not reach significance at any threshold. Treat it as unsupported.
2. New York School is positive (bursty) at all three thresholds. The p-values are .06, .085 and .014. Direction is consistent, but none survives a multiple-comparison correction. Prose poetry is positive at 3 and 5 bits. A hypothesis worth testing on a larger sample: collage and associative forms let surprises clump.
3. The ghazal flips sign between thresholds (+0.07 to -0.14). That is noise at n=8, not a pattern.
4. Romantic poetry is mildly regular at every threshold (-0.02 to -0.06, p .09-.25). Again, not significant.

**Conclusion:** There is no robust era-level structure in the *timing* of spikes. The Straussian gap is Poisson-like in time, and form differences act on how many spikes there are, not on where they fall.

**Next steps:**
1. Add more NY School, prose-poetry and found-poetry poems (n>=25 each) to test the one consistent hint with enough power.
2. Apply Benjamini-Hochberg across the era tests.
3. Test spacing at line level: do spikes avoid adjacent lines more than shuffling whole lines predicts?
