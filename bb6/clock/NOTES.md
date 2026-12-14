# Clock-and-word trio (R02), 13 Dec 2026

Machines: `1RB0RA_1RC0RC_1LD0LE_1RA1LC_1LC0LF_0LC---`, `1RB0RF_1RC0RA_1LD1RB_1LE0LD_1LB0LB_0RB---`,
`1RB0RE_1LC1RA_1LD0LC_1LA0LA_1RA0RF_0RA---`.

## Status
- Open. bbe's last touch was 8 Dec. DeepMind cryptids (12 Dec) has `HasOdometerReduction` for all three: a
  reduction, not a non-halting proof.
- bbe already ran this attack (PRs #771-#803 "T20", 4 Dec, merged, plus CLOSEDSET.md, 5-7 Dec in the
  1RB0RA_1RC0RC_... folder). Their own conclusion:
  - Λ < 2 is **not** closed, even for words with Λ = 1 + 2^-n (one round later it's ~1.38).
  - The head of the word freezes (staircase lemma, finite check, doable). The body is the problem: keeping Λ < 2
    needs the body's weight to shrink like 2^-a, which depends on the parities of the C-counts of earlier rounds,
    i.e. low bits of numbers with hundreds of digits. "A statement about pseudo-random bits, of the kind
    Collatz-like machines need, more than a regular language."
  - No closed set was found, and set descriptions based on path shape alone provably can't work (sawtooth
    counterexamples).
- So the triage line "combinatorics-on-words invariant, no number theory" is wrong: the invariant was refuted,
  and what's left is pseudo-random.

## Verdict
Harder than #2. Skip.
