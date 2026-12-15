# Bell-eats-counter trio (F07), 13 Dec 2026

Machines (all one table, renamed/mirrored, different starts):
`1RB1RF_1RC0RA_1LD1RE_1LE0LE_0RA0LD_0RB---`, `1RB0RE_1LC1RD_1LD0LD_0RE0LC_1RA1RF_0RA---`,
`1RB0RB_0LC0RA_1LE1LD_0LE---_1LF0LC_1RA1LB`

## Status
- bbe: open, last touched 8 Dec. No halt to 1e15 (exact macro sim, unverified program).
- google-deepmind/cryptids (12 Dec): all three have `HasStackReduction` (StackReduction/M_...lean). That is
  only a weak closure (the tape stays blocks of 0s / short 1-blocks); not a non-halting proof.
- bbe tools/busycoq_templates/bec/README.md already decoded the round: the tail is a ternary odometer with
  4-cell digits (IndBEC side_3ary rule fits) that *wraps* (T d2^k -> T d0^(k+1)). BECv1/IndBEC can't express that.

## What I checked
- Round (turns2.c, right turns): marker x goes up 1 per trip; tail = base-3 odometer, LSB next to the sea. Fine.
- Reset (resets.txt, first 3e9 steps, 439 resets): sea length L mostly +1 per round but jumps irregularly
  (+30, +40, +24...) because the reset sweeps part of the tail into the sea, and the new tail is an irregular word
  (e.g. `0101010100001001 10011001`, `00100110100100010001`). It depends on the counter value at reset, i.e. on
  the base-3 expansion of a number tied to L. That is the "mod-k / orbit" risk from the triage, and it's real.
- Generic closed-set searches (my token-window CTL, ctl2.py in ../nested/) hit spurious halts at every size tried;
  bbe's SAT DFA search was UNSAT up to 11 states/side.

## Verdict
Not "fresh easy ground": the round is easy, but non-halting needs an invariant on post-reset tails, which look
chaotic (bbe calls them "chaotic digits"). Would need: a transducer description of the reset + a regular language
of tails closed under "add N in base 3, then reset". Possible, but research-grade, same order as candidate #2.
