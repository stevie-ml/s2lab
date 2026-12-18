# Spike burstiness: S2 spikes are temporally Poisson (2026-12-18)

**Question:** Do high-S2 tokens (S2 > 5 bits) cluster in bursts, or do poets space them out (a "refractory period")?

**Method** (`experiments/spike_burstiness.py`, 441 poems with >=40 tokens and >=5 spikes): burstiness B = (sigma-mu)/(sigma+mu) of inter-spike intervals (B>0 bursty, ~0 Poisson, <0 regular), plus the Fano factor of spike counts in 10-token windows. Each poem is compared with a null made by shuffling token order within the poem (20 shuffles).

| Statistic | Observed | Shuffle null |
|---|---|---|
| Mean B | -0.095 | -0.101 |
| Mean Fano (10-token windows) | 0.8087 | 0.8087 |
| Poems with B above their null | 51.0% | 50% |

**Finding (null result):** At the whole-corpus level, spike placement is indistinguishable from random order. Poets neither cluster nor space out surprising tokens beyond what the spike rate already implies. The Fano factor below 1 is a finite-window effect that the null reproduces exactly. B has a weak correlation with poem length (r=0.15) and with spike rate (r=-0.13).

**Era-level hints (small n, treat as hypotheses):** Imagist (n=5, B=+0.03 vs null -0.15), found poetry (n=8, -0.01 vs -0.11) and prose poetry (n=10, -0.05 vs -0.12) are the most bursty relative to null. Metaphysical (-0.15 vs -0.11), plague poetry (-0.20 vs -0.10), postcolonial (-0.17 vs -0.08) and fixed-form (-0.16 vs -0.12) are more regular than null. This fits a story where formal regularity (meter, stanza) spaces out surprises and fragmentary or collage forms let them clump. None of these gaps has been tested for significance.

**Most regular poems:** Raleigh "What Is Our Life?" (-0.61), Whitman "Song of Myself 1" (-0.53), Ashbery "Rivers and Mountains" (-0.46), Kabir (-0.46), Dickinson "I felt a Funeral" (-0.41).
**Most bursty:** Waldman "Makeup on Empty Space" (+0.28), Desnos "I Have Dreamed of You So Much" (+0.27), de la Mare "The Listeners" (+0.23), Ashbery "Wet Casements" (+0.22).

**Caveat:** Poems with few spikes give noisy B estimates. The shuffle null is the right comparator, because raw B depends on spike rate and length.

**Next steps:**
1. Bootstrap or permutation p-values per era, to test whether the form-regularity effect holds up.
2. Repeat at spike thresholds of 3 and 8 bits.
3. Check whether stanza or line boundaries (not token position) are the real unit of spacing.
4. Within the regular poems, test whether spikes fall at a fixed metrical or line-position phase.
