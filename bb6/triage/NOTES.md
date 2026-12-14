# BB(6) holdout triage (13 Dec 2026)

Goal: find holdouts that likely need only ordinary techniques (config schemas, induction, counters, closed sets) and no Collatz-type number theory, and that nobody is actively working on.

## Sources

- `holdouts_515.txt`: the latest wiki holdout list, BB6_holdouts_515.txt (29 Nov 2026). Noelle pasted it because the container can't reach wiki.bbchallenge.org.
- `sheet_bb6.csv`: the community-annotated Google Sheet (status, class, notes, who) linked from the wiki's BB(6) page, exported through Drive. All 515 are in it. 18 are labelled CRYPTID.
- `fractal-geometry-explorer/busy-beaver-explorer` (GitHub, last commit 13 Dec 2026): this repo has a folder with `status.json` for every holdout. It covers verdict, halting odds/route, family, Lean claims and a snapshot of active threads (9 Dec). **Basically every holdout has had someone look at it.** "Nobody working on it" therefore means no active thread in that snapshot.
  - 34 of the 515 are marked decided there, mostly via outside Rocq/Lean proofs (DeepMind's `cryptids` repo, busycoq PRs).
  - `FAMILIES.md`, `ONE_LEMMA_AWAY.md` and `HALTING_ODDS.md` in that repo already contain a ranking. Read them before starting anything.

## Scripts

- `sim.c`: fast simulator. It prints width, ones, record breaks and the growth exponent of width vs t. `gcc -O2 -o sim sim.c -lm; ./sim 2e8 < holdouts_515.txt`
- `sim_2e8.tsv`: output for all 515 at 2e8 steps. None halt and none run out of bounds.
- `rec.c` + `rle.py`: dump the tape at record breaks and compress it into run-length/repeat form. `./rec TM 2e8 L 1 | python3 rle.py`
- `blocks.py`, `snap.py`, `show.py`: smaller Python viewers.
- `master.json` / `ranking.csv`: all 515 joined with the bbe status, sheet class, active thread and sim stats. Sorted so that open, route=proof, outlook=unlikely-to-halt, target=regular, not Collatz (R15), no thread comes first.

## Filter

From the 481 that are still open, keep machines with route `proof`, outlook `unlikely` (to halt) and target `regular`. That leaves 57. Drop family R15 (Collatz/cryptid) and machines with an active thread, then read the status of what's left.

Machines I looked at and dropped:
- `1RB0RA_0RC0LE_1LD1RF_1LB1RD_1LD1LE_---1RA` ("Counter Class 3"): the cleanest-looking nested counter in my sims. **Already decided** by DeepMind's Lean proof.
- `1RB1RD_1LC0LE_1RA0LB_1RA1RF_0RA0RC_1RE---` (sheet says "could be solvable"): the phase map is m → 8k + c(Q, m mod 3), with factor ~8/3 and mod-3 branching. That makes it Collatz-like, so skip.
- Monotone list (6): a list of growing numbers that evolves messily. Counter Class 2: shuffling blocks 1^(4k+2), chaotic.

## Shortlist

1. **"Bell eats counter" trio (F07), no thread, least developed.**
   `1RB1RF_1RC0RA_1LD1RE_1LE0LE_0RA0LD_0RB---`, `1RB0RE_1LC1RD_1LD0LD_0RE0LC_1RA1RF_0RA---`, `1RB0RB_0LC0RA_1LE1LD_0LE---_1LF0LC_1RA1LB`
   Mechanism: a sea `0 (10)^x 0 (10)^y` with one marker. Each round trip moves the marker one cell and adds 1 to a base-3 counter in the right tail. When the marker hits the end of the sea, a reset sweep runs and the sea grows by 1. Width grows like t^(1/3) (my exponent: 0.33).
   bbe has only bounded runs plus basic Lean for these, with no macro rules proved. The ground is fresh.
   Angle: write config schemas for (a) one round (marker step + base-3 increment with carries) and (b) the reset sweep. Prove both by induction on block lengths. Then show the reset always lands back in the round schema. Risk: if the reset depends on the counter value in a mod-k way, it turns into an orbit question. Check that first with `rec.c`.
2. **Blocks-of-ones counter, two machines, one lemma left.**
   `1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---` and its renamed twin `1RB0LE_1RC0LD_1RD1RA_1RE0RB_0LA0RF_1LE---`
   Digits are blocks of 3d+2 ones, with one sweep per increment. bbe's Lean already proves every ordinary sweep and the inner sweeps of a nested run. **Missing:** the start of a nested run (a carry into an even-length leftmost block) always ends the way the one observed run does. Sweep rules ran to 1.8e19 steps without a halt.
   Angle: prove the nested-run lemma by induction on the inner counter. That settles both machines at once.
3. **Clock and word (R02).** `1RB0RA_1RC0RC_1LD0LE_1RA1LC_1LC0LF_0LC---`, plus the same table renamed/mirrored: `1RB0RF_1RC0RA_1LD1RB_1LE0LD_1LB0LB_0RB---` and `1RB0RE_1LC1RA_1LD0LC_1LA0LA_1RA0RF_0RA---`.
   The clock and the whole round are already in Lean. The machine never halts if a potential Λ = Σ 2^(-height) over the down-steps of the round word stays < 2. In the run it is 1 + 3·2^(-a). This is a combinatorics-on-words invariant with no number theory. Note: R02 as a family has 2 threads on 9 machines (9 Dec), but not on these.
4. **Base-4 odometer of walls (R04).** `1RB1LE_0RC---_1RD0LA_1RE0RB_0LA0LF_0LD1LF` (same table as `1RB0RD_0LC0LF_1RD1LB_0RE---_1RA0LC_0LA1LF`).
   Rules are proved for every block length and an exact run reaches 10^1520. **Missing:** a closed set of digit configurations, i.e. a proof that the order in which blocks run out never produces a halting wall shape.
   Angle: CTL/regular-language closed set over the digit alphabet. A SAT or automaton search is the natural tool. Siblings `1RB0LF_1LC0RC_...` and `1RB1LA_0LC0RE_...` are similar, but the latter has a mod-4 merger condition, so it's harder.
5. **Manchester-code bouncer counter (F08).** `1RB---_0RC0LA_1LD0RB_1LE0RF_1LF1LC_1LB0LD`
   The sweeps are proved never to halt. Only the counter-overflow "top events" remain, and they sometimes rebuild the block into a wider counter. About 45 were seen, none halting, and the next one comes after ~10^893 steps.
   Angle: classify the top events into finitely many schemas and show the set is closed. This is riskier than 1–4.

Before starting on any of these, check the sheet's Notes/Done By column and the bbchallenge Discord. The bbe thread snapshot is from 9 Dec, and that repo moves fast (it committed today).
