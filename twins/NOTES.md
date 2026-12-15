# BB(6) twin potential cryptids: rule checks, a shared reduction, and a probvious estimate

- M1 = 1RB1RD_0LC1RA_0RA1LC_1RA1LE_1RF0LD_---0RE
- M2 = 1RB1RD_0LC1RA_1RA1LC_0RB1LE_1RF0LD_---0RE

Both come from Marco Dos Santos and Gemini (arXiv 2610.22603). The wiki pages give simplified rules in terms of
D(a,b,w) = 0^inf (10)^a 1^b D> 1^{w+1} 0^inf. M1 starts at D(0,1,1) after 13 steps. M2 starts at D(0,2,2) after 16 steps.

## 1. Rule verification

- `verify.py 1|2`: runs the raw TM from every D(a,b,w) with a<25, b<50, w<50 (b must be odd when a≥1), which is 32450 configs per machine. It checks that the TM reaches the next D-config the rule predicts, or halts where the rule says it halts.
  - M1: 0 mismatches. M2: 0 mismatches.
  - In every case the predicted config was the first D-config reached, with no intermediate D-configs in between.
- `blank.py 1|2 3e7`: runs the raw TM from a blank tape for 3·10^7 steps.
  - The first D-configs are (0,1,1) at step 13 and (0,2,2) at step 16, as the wiki says.
  - M1 then matches all 51574 D-configs in sequence, and M2 all 51533.
- The rule functions live in `tm.py` (`rules1`, `rules2`).

## 2. Shared structure (this is the same machine with different "reset" rules)

The three core rules are **identical** in both machines:

    D(0, 2k+1, w+2) -> D(0, 2k+4, w)          (odd b, a=0)
    D(0, 2k+2, w+4) -> D(k+1, 5, w)           (even b, a=0)
    D(a+1, 2k+1, w+2) -> D(a, 2k+5, w)        (countdown)

Call D(0,2k+1,w) a *cycle start*. One full cycle goes
D(0,2k+1,w) -> D(0, 2(2k+6)+1, w-(2k+10)).
So k doubles (k -> 2k+6) and the fuel w is spent in chunks that double each time.

The machines differ only in the small-w "reset" rules, which fire when the fuel runs out.

**Parity lemma (both machines).** Every core rule changes w by an even amount. The only halting config is D(0, even, 0).
So within an *epoch* (the stretch between two resets) the parity of w is fixed, and **an epoch with odd fuel can never halt**.
Going through the reset rules, an epoch with even fuel is entered only from a cycle start with w∈{0,1}:
- M1: D(0,2k+1,w≤1) -> D(0,1,2k+2w+2)
- M2: D(0,2k+1,0/1) -> D(0,2,2k+2 / 2k+4)

Every other reset produces odd w (2w-1, 2k+2w+3, ...).
The trajectory starts in odd parity in both machines, so it first has to land on D(0,2k+1,1) exactly.

**Exact reformulation (both machines).**
The machine halts iff some cycle start D(0, 2k+1, 1) has k ∈ H, where
- M1: H = { 6·2^n − n − 7 } = {4, 15, 38, 85, 180, 371, 754, ...}
- M2: H = { 10·2^n − n − 8 } = {2, 11, 30, 69, 148, 307, 626, ...}

Why: after the reset, the even epoch is deterministic. Its cycle costs are 12·2^j − 2 for M1 and 20·2^j − 2 for M2, measured from the first cycle start. It halts iff the leftover fuel hits exactly w=2 at some cycle start.
`hset.py` brute-forces every k < 30000, including the case where an even epoch chains into another even epoch through w=0. The halting k it finds match the formulas exactly.

So "does it halt" becomes "does the trajectory ever hit an exponentially sparse target set, and only at the rare moments when the fuel runs out at a cycle start with exactly 1 left". The same statement covers both machines.

## 3. Growth: polynomial, not exponential (unlike Antihydra and 1RB0LF)

- Tape length T = 2a+b+w+1 measured at resets satisfies **T ≈ 4n** after n resets. Both machines match this to 0.1% by n = 10^6 (`growth.py`).
- So the tape grows linearly in epochs, and macro-steps grow like n²/2.
- Fuel residuals at the last cycle start follow a Benford-ish distribution, not a uniform one. The deciles of w/cost decrease from 18% down to 5%. Small residuals are hit about 1.8× as often as the uniform model predicts (`resid.py`).

## 4. Probvious estimate

- **Even-epoch entries.** The chance that epoch n ends at D(0,odd,1) is about α/n, with α ≈ 0.3–0.6 measured.
  - Observed entries up to 4·10^7 resets: M1 had 11 (the last at reset 2.53·10^6, k = 5061756). M2 had 5 (the last at reset 49973, k = 99581).
  - None of those k are in H (`hits.py`). M2's closest call was early: k = 12 against H ∋ 11, at reset 8.
- **Halting given an entry.** P(k∈H) ≈ 1/(k ln 2) with k ≈ 2n.
- **Tail.** P(halt after reset N) ≈ Σ_{n>N} (α/n)·(1/(2.8n)) ≈ **0.1–0.6 / N**.
  - The cruder model in `probvious.py` gives a tail of about 0.2/N, and the 1.8² Benford correction raises that to about 0.6/N.
- The a priori halting chance from the start was about 5–7% (`probvious.py`). Nearly all of it was in the first ~100 resets.
- Map sims show **no halt up to 4·10^8 resets** for both machines. Tape length is about 1.6·10^9 cells (`hits*_4e8.out`).
  - Even-epoch entries up to there: 12 for M1 and 7 for M2. None are in H.
  - The latest entries were M1 at reset 3.8·10^8 (k = 753950538, nearest H value 805306334) and M2 at reset 3.5·10^8.
  - At N = 4·10^8 the remaining halt chance is about 10^-9.

**Verdict: probviously non-halting, for both machines and for the same reason.** The expected number of future halts is finite and decays like 1/N.

This is much weaker than Antihydra-style probvious non-halting, where the tail is about 2^-6800. The tail here shrinks only polynomially, because the whole process grows only linearly per epoch.

## 5. Proof prospects

- The reduction above is exact and shared. It turns both holdouts into the question: does a specific chaotic orbit ever visit a cycle start D(0,2k+1,1) with k ∈ {c·2^n − n − d}?
- I found no invariant (mod 2^j, mod 3, ...) that rules this out. The entry points k look arbitrary: 28, 42, 82, 388, 4850, ...
- So a real non-halting proof seems to need Collatz-style control of the orbit. Both machines are honest cryptids.
- Their structure is the same, so any proof technique for one should transfer almost verbatim to the other.
- Possible angle: entries into even epochs need an exact landing at w=1, and that is itself a residue condition. Two exact coincidences in a row are needed. That might allow a "density zero" style statement, but not a proof of non-halting.

## 6. Deeper look: it's a binary shift on a slowly growing circle

Almost every reset (more than 99.99%) is the countdown running out with a≥2 and w=1. That reset lands in
- (a', 1, 2k+5) for M1, or
- (a', 3, 2k+5) for M2.

Between two such resets the next config is a simple function of the current one (`tlin.py`, `ruler.py`):
- If w < ~2a, the countdown runs out first. Then w' = 2w+3 and T' = T+2.
- Otherwise a reaches 0 first. The a=0 core cycles run, and the even-b step refills a from b.

Put x = w/T ∈ [0,1). `circle.py` measures the induced map. It is uniform on [0,1) and matches, to within O(1/T):

    x ∈ [1−2^-j, 1−2^-(j+1))  ->  2^{j+1}·x mod 1

That is the **binary shift**: each step eats the leading run of 1-bits plus one more bit.
For j = 0 it is the ordinary doubling map x -> 2x on [0, 1/2).

T grows by exactly 2 per bit eaten. This explains the measured T-increments, P(ΔT = 2j) = 2^-j, whose mean is 4, and so T ≈ 4n. It holds for both machines.

So both machines are a deterministic integer map on (w,T). It approximates the binary shift, and the +3 and +2 offsets keep supplying "fresh" low-order bits.

The rare resets at a=0 (D(0,odd,w≤1) and the like) are the orbit landing within O(1) of an exact breakpoint. The even-epoch entries D(0,2k+1,1) are one such landing.
- Doubling-map heuristics put the chance per step at about c/T ≈ c/(4n). That matches the α/n entry rate measured above.
- So the probvious model in section 4 is exactly the right heuristic: two O(1/T) coincidences in a row, giving a tail of about 1/N.

This is also where a proof would have to work. The orbit of (w,T) acts like the binary digits of a "generic" number. Showing it never hits the sparse target needs equidistribution-type control, which is Collatz-hard.

## Files
- `tm.py`: TM parsing, rules, and D-config parsing.
- `verify.py`: rule check.
- `blank.py`: run from a blank tape.
- `growth.py`: T ≈ 4n growth.
- `resid.py`: fuel residual distribution.
- `probvious.py`: heuristic sums.
- `hset.py`: halting set H.
- `hits.py`: logs even-epoch entries against H.
