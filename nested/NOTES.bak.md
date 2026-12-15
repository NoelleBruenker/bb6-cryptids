# Nested-counter pair (13 Dec 2026)

Machines: `1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---` and twin `1RB0LE_1RC0LD_1RD1RA_1RE0RB_0LA0RF_1LE---`
(same table; `1RB---_0RC0LA_1LD0RB_1LE0RF_1LF1LC_1LB0LD` is the same table mirrored too).

## Status check
- bbe repo (cloned 13 Dec, HEAD e76b68e3): last change to either machine folder is 8 Dec. Still open.
- GitHub code/PR/issue search for all three names: only holdout lists. No busycoq / cryptids proof.
- Twin: its 3rd nested run starts at step 2.66e11 and nobody has simulated through it yet.

## The gap is bigger than "one lemma"
bbe proves: every ordinary sweep, left-end events r=3 / r=6j+9 / merges, nest *start* (first digit 1),
inner sweeps (same digit rule, phases X/Y, eating passed digit 1). Missing, all needed for a closed set:
1. passed digits 3,5,... at the frontier (different phase pattern)
2. a nested run inside a nested run (seen depth 2 from tiny starts), and what happens when a deep level
   runs out of fuel (rest of the level above gets closed into one odd digit 2m+1)
3. the end of the run. Outputs seen (nest_table.txt):
   - `Q` (`0 1^4 B>0`) with last digit 1  -> covered (phase2_sweep)
   - `Q` with last digit 2, 3, 5, ... (e.g. r=6 ds=3 ends `... 1 2 end4`) -> NOT covered
   - a third right-end shape `0 1^7 B>0` ("end7", e.g. r=6 n=7, r=12 n=6) -> NOT covered by any rule
4. nest start when first digit is 3,5,... (r even, all odd) -> no rule

## Mechanism (from sims)
A nested run = the right pass of a sweep, done lazily. The passed region is the left-pass form of the
digits (`0 0 (1 0)^(3k+2)` per digit 2k+1); the inner counter (r=3, 2j+1 zeros) runs with the *same*
rules incl. left-end events, and the passed region is its fuel: 3 cells per inner sweep, so a passed 1
lasts 2 sweeps and appends a digit 1 to the inner counter exactly like blank tape does outside.
Deeper nesting happens when the inner counter hits all-odd with even r: its digits become a new fuel
region, stacked left of the old frontier.

## Proof plan (if continuing)
Closed set of *macro* configs, not cells:
  `1^r` (r ≡ 0 mod 3) · digits (any naturals) · stack of (frontier phase, list of odd passed digits) · outer end
  phase (end1 / end4 / end7 ...).
Prove every macro step (each a parametric rule, like bbe's gen_inner.py + bbtools.symtm) lands back in the
set and never halts. Needs ~10-20 new parametric rules (frontier × fuel kind × phase, fuel-exhausted
transitions per level, extra end phases, nest start with first digit >1). No termination argument needed:
a nested run that never ends is fine.
Generic closed-tape searches failed (bbe SAT DFA ≤11/side; my RLE-window and 2-level-token window CTLs,
ctl.py / ctl2.py, both hit spurious halts or blow up), so a hand-made grammar is the realistic route.

## Files
tm.py/tok.py/view2.py: cell sim + RLE viewer. nest.py: run one nested run from P(raw r)[digits].
nest_table.txt: outcomes of small nested runs. ctl.py, ctl2.py: failed generic CTL attempts.

## Grind log, session 1 (13 Dec, afternoon)

### Exact macro state
Sweep starts are recognized by the head pattern (det.py), with the head moving right:
- `Dp`: `0111 D>0`. This is the ordinary right end; the outer counter shows it every sweep, not P.
- `Q`: `01111 B>0`
- `Y`: `01110 F>0 1 0`
- `X`: `011 E>1 0`
At each sweep start, ms.py reads the tape as (r, digits, phase, prefix, fuel):
- r and digits: as in bbe
- prefix: a partial word right of the head
- fuel: a list of words `w_m = 0 0 (1 0)^m`
**Fuel is flat.** There are no nested "levels" in the data structure. Fuel words are:
- m = 3k+2: a passed odd digit 2k+1
- m = 1: the old right end / a parked frontier (`0010`)
- m = 3k+1: a parked partial word from an X frontier with j = 3k

### Rules found so far (all sims agree)
- Every sweep that turns at an even digit changes the digits exactly by bbe's counter rule (counter.py, a port of
  Lean `next`/`stepD`), in every phase.
- Y_j -> X_j eats no fuel.
- X_j with fuel w_m first -> Y_{m-2}, and appends 2j/3 zero-digits; that word is eaten. So a passed digit 2k+1 is
  eaten in two sweeps and leaves 2k zero-digits behind.
- X_j with w_1 (last) -> Q, appending 0^(2j/3-2) 2 for j ≥ 3. j=0 is a different shape still to pin down.
- Q -> Dp: the last digits change (phase2-like; with last digit 1 this is bbe's phase2_sweep).
- Left-end events in the inner context: carry at r=3 or r=6j+9, nest (r even), and merges. The output depends on the
  phase and fuel. A nest can start with first digit 3, 5, 7 (seen), and a carry at r=9 with X parks the frontier as
  fuel `2, 1` (a new level).

### Next
1. msim.py: macro simulator over (r, digits, phase, fuel), with rules filled in until it matches the cell sim on
   random starts and on both machines' real runs.
2. Then each rule becomes a parametric Lean lemma, and closure = every macro state has a rule.

## Grind log, session 2 (13 Dec, evening)

**The macro rule set is now complete on every sample tried.** `msim.py:rule` explains 73,447 / 73,447 consecutive
sweep-start pairs from 250 random nested-run starts (`val2.py 8 250`), and 3,187 / 3,188 on the real run from blank
over 40M TM steps (`valreal.py`; the one miss is the startup transient P → Dp(3,()) → Dp(3,(0))).

New pieces vs session 1:

* **A 5th sweep-start shape, Y-end**: `01110 F>0` with blank (or a fuel word `0010`) right of the head. The
  detector (`det.py`) now accepts Y when p+1 is 1, or cells p+1..p+4 are `0010`, or everything right is blank.
  With it every X-meets-separator event splits into atomic sweeps.
* **Y prefixes are `0(10)^(m-1)`**: X_j consuming word m gives Y with prefix `0 (10)^(m-1)` (m=1: just `0`;
  m=1 with nothing after = Y-end). Y-end → Q after one counter step.
* **carry-9 is a nest with no inner digits.** At leftmost block 1^(6j+9) and all digits odd (ks), from Dp
  (no fuel) or X_jj: → Dp(3, (), '', [3j+2] + [3k+2 for ks] + [park] + F), park = 1 from Dp, jj+1 from X.
  (bbe's carry9_sweep is this plus the next Dp-with-fuel sweep composed.) Nest (1^(6j+6)) is the same with Y(3,
  0^(2j+1), '010'(10)^(3k1), ...).
* **Dp with fuel = a walk over the words** (`walk`): out = counter(D) + [0]; word 3k+2 → digits 0^(2k) 1
  (same cell length, rewritten in place); word 3t+1 → 0^(2t) then X-style consume of the next word (→ Y), or Dp
  if it was the last word and t=0; word 3t+3 (only via a half word) → 0^(2t) 0 and stop as Dp-half on the next
  word; running out of words → Q (dropping the last digit 1).
* **Dp-half** = Dp with prefix `0(10)^n` (the first word lost one 0): same walk with word n+1 and no lead 0.
* **Y with prefix `0` and fuel**: counter, out += [1], then by the first word m: 3k+2 → 0^(2k), stop as Dp-half
  on the next word; 3t+1 (t≥1) → 0^(2t-1) 1, keep walking; m=1 → last digit +1, keep walking.
* Unexplained-but-unseen corners return None: Y'0' with m=1 and rest [] or [1] (has a new "E at blank, tape
  grows" end, see trace of Y(3,[0,0,1],'0',[1])), X with j≢0 mod 3, walk ending on a 3t+1 word with t≥1.

Lean: Lean 4.34.0 installed via bbe's `scripts/setup-lean.sh`; bbe's existing proofs for this machine all check
(4 min). Their `core_zero` / `core_even` take any tape T right of the left pass, so each new rule only needs its
end pieces (bbe's `gen_inner.py` + `symtm.py` generate those) and a general-word version of `x_right` (bbe's only
eats the word for a passed digit 1).

### Next
1. Lean: end pieces for word m (rep (10)^m), Y-end, Y'0', Dp-walk steps, Dp-half, carry9-from-X, nest-from-X.
2. Find the invariant language (which (pre, F) shapes are reachable) so the None corners are provably unreachable,
   e.g. "X never meets a 3t+1 word with t≥1". Collect with `stats.py`/`mrun.py` over long pure-macro runs.

### Session 2, later: one walk rule for every right end
* **X_j is a walk too**: X with prefix `10(10)^j` = walk(counter(D), [j+1] + F). j=3t gives the old X rule
  (0^(2t), consume next word → Y); j=3t+1 / 3t+2 behave like words 3t+2 / 3t+3. The j≢0 case is reachable
  (X eats a parked word 3t+1, seen 7 times in 8,000 nested runs) and is now covered.
* **Y with prefix `0`** = walk(counter(D), [F0+1] + F[1:]) with the first produced digit +1.
* So all right-end behaviour is: counter step on the digits, then `walk` over a word list whose first word may be
  shifted (Dp '' → lead digit 0; Dp-half n → word n+1; X_j → word j+1; Y'0' → word m+1 bumped).
* Results: `fuzz.py` (random shapes, rule vs TM oracle): 956 ok / 0 bad. `nestrun.py` 4 × 2000 random nested runs
  (up to 30 outer digits ∈ {1,3,...,11}, r ∈ {6..36}): **8,000 / 8,000 run from nest start back to the outer
  counter with no unruled state.** `val2.py 9 150` (TM-checked): 44,126 pairs, 0 bad, 1 none (fixed: trailing-0
  normalisation of a half word).

### What the closure proof still needs
Rule returns None on: Y reaching the left end with all-odd digits (bigend in phase Y), Dp-with-fuel at the left
end, walk ending on a ≡0 word with nothing after or on a 3t+1 (t≥1) last word, Q with fuel. None of these occur in
any run so far. Y-bigend is the important one: on the TM it produces non-word junk (`...0110...`) so it must be
shown unreachable. The plain parities of len/sum/odd-count do not separate X from Y (`feat.py`), so the argument
has to come from the counter's structure: counter(D) is all-odd only for D = Y++[a,0]++1^n (Y all odd, a odd) or the
raw case 0 1^n; the X→Y walk appends 0^(2t), so Y is all-odd only after a j=0 X step on such a D.

## Session 2, end: closure attempt

**Φ invariant (proved by hand, by cases on stepD):** let Φ(D)=1 iff the rightmost digit that is not 1 is a 0.
Every counter step flips Φ (zero case, even case, both raw cases, the r=3 left end; checked against T(D) parity for
all 3,904 digit lists of length ≤5 with digits ≤4, `tpar.py`). All-odd ⇒ Φ=0. Nest start Y(3,0^(2j+1)) has Φ=1, the
walk's appends (0^(2t), 0^(2k)1, lead 0) keep Φ=1 in Y. So in the normal flow **Y always has Φ=1 and can never hit
the left end**; only X, Dp0 and Dp-half can, and all three have rules (park = 1, j+1, n+1).

New rules this round (all TM-checked by `fuzz*.py`):
* Nest with no digits: W = ks + park + rest, Y(3, 0^(2j+1), ypre(W0, W[1:]), W[1:]) (covers D=() too).
* Dp-half at the left end: same as X with park n+1.
* Walk ending on a 3t+1 word → Dp(out + 0^(2t)); on a 3t+3 word → Dp(out + 0^(2t) + [0]).
* Y'0' with F=[1] → X(counter(D), '10'*4, ()) (an X_3 with no fuel; the TM passes through it without the
  detector seeing it, so `fuzz3.py` checks the 2-step composite: 128 ok / 0 bad).

**Abstract interpreter** (`absint2.py`): abstract D as (Φ, last digit class, size 0/1/many), r as 3/>3, fuel as
word classes {1, A=3t+1, B0=2, Bk=3k+2, C=3t+3} with B-runs merged and a widening tail. It does NOT close:
the abstraction lets the inner counter reach its left end at any time, so it finds paths where a nest happens
exactly when X's frame is used up (fuel `1 1 ...`). Then Y'0' bumps a digit to 2, which inverts the X/Y ↔ Φ link,
and later a Y could hit the left end. Concretely the "frame used up at the nest" coincidence does happen
(3 times in 1,500 runs, `adj.py`), but the follow-on Y-at-left-end never showed up.
On the TM, Y at the left end leaves a junk token (`...0010110...`, the Y end marker's `11`) in the fuel, see the
probe in session log; it is not a word.

Two ways forward:
(a) more rules: add the Y-left-end token to the fuel alphabet, fit its walk behaviour, and see if the abstract
    interpreter then closes (no timing needed);
(b) a timing argument: after a nest the inner counter needs ~2^j sweeps to overflow while the frame lasts
    2·|ks| sweeps, which is quantitative and messier.
(a) is the natural next step.

## Session 3 (13 Dec, after Noelle's "continue")

**Is the inverted branch reachable?** 30,000 more random nested runs (`inv_search.py`, up to 60 outer digits, r up
to 42): zero Y states with Φ=0, zero unruled states. But crafted states do reach it: X_0 with fuel
`1 1 2^20 1` (two parks in a row, then a long run of outer 1s) inverts and hits Y-at-left-end within ~30 sweeps
(`craft2.py`). On the real TM those crafted runs survive fine and return to the outer counter (`tmcraft.py`).

**The junk tokens, fitted** (`msim2.py`, structured right ends + fuel tokens; `val3.py` checks against the TM):
* Y at the left end parks its end in the fuel: Yj → token J_j = `0010110(10)^j`, Y'0' → J_{-1} = `00101`,
  YE → plain word 2. Same nest/carry formula, park = that token.
* Walking onto J_j (j≥0) just resumes it: the state becomes X_j with the rest of the fuel. No digits added.
* Consuming J_j (where a word m would give Y prefix 0(10)^(m-1)) gives Y prefix `0110(10)^j` (Yk_j).
* Yk_j = two counter steps, then "merge" (drop the final digit 1, add 1 to the digit before it, or r+=3 if
  there is none), then walk word j+3. TM-checked on 11 digit lists.
* With these, both crafted junk runs match the TM 928/928. Random crafted starts (`val4.py`, 240 starts,
  ~73k macro steps): all ok except (a) J_{-1} being consumed (it acts like word 2 stealing a 0 from the next
  token, i.e. a half word in the middle of the fuel), (b) Yk's hidden middle state hitting the left end, which
  parks yet another token L_j = `00110(10)^j`, and (c) shapes that only arose from unrealistic crafted starts.

So the token zoo keeps growing (J_j, J_{-1}, L_j, mid-fuel half words, ...). Each one is "a parked right end",
which suggests it might close, but it hasn't yet.

### Session 3, big finding: the junk zoo contains HALTING configurations
* Consuming the token L_j = `00110(10)^j` (what Yk's hidden middle state parks when it hits the left end) from
  phase X **halts the machine** (`X 10 + L_j + ...` → HALT after 59 steps, F reading 1).
* End-to-end on the TM: Y(r=6, D=(0,1), prefix `0110`, fuel 5 1) halts at step 160; D=(0,1,1) halts at step 318
  (the Yk middle state is all-odd at r=12 → nest with park L_0 → the inner X eats the frame word, then L_0 → halt).
* So the closure can NOT be finished by adding rules: the reachable set must provably avoid the chain
  frame-exhausted nest → `1 1` parks → Y'0' digit bump (Φ inversion) → Y at the left end (parks J_j) →
  J_j consumed (Yk) → Yk middle state at the left end with r≡0 mod 6 (parks L) → X consumes L → halt.
  Every link is a timing coincidence. In 40k random realistic nested runs the chain never gets past link 1
  (link 1 itself: 3 in 1,500 runs, always a carry with empty digit list).
* Consequence: a non-halting proof for #2 needs a quantitative/timing invariant (at least "no Φ inversion",
  i.e. no Y'0' with next word 1, or equivalently no `1 1` park pair being eaten by X), not just more rules.

### Session 3, the hunt (`hunt.py`, `hunt2.py`)
Link 1 = a nest/carry from X while X's fuel frame is used up (next token is a park).
* Realistic starts (outer Dp, 1-30 digits, r ≤ 42; 16,000 nested runs): link 1 happens **only when the outer
  counter has a single digit** (Dp(6,(d,)) → nest with an empty frame → inner Y(3,[0]) → X(9,()) → carry with
  the park next). With ≥2 outer digits: zero link-1 events, zero Φ inversions.
* Nests from X (depth 2) are themselves rare: 2 per 4,000 realistic runs, always with 2 digits (frame of 1 word).
  Almost all X left-end events are carries with an EMPTY digit list (r jumped by a raw step), which add no depth.
* Crafted X-at-nest starts (`hunt2.py`, 6,000): link 1 is common there (frames of 0-1 words), but inversion
  needs the parks `1 1` followed by more fuel, i.e. a frame-exhausted nest from X_0 at depth ≥ 2 by N
  (r ≡ 0 mod 6), or three parks in a row via carries. With F=(1,1,2^30,1) the crafted runs invert and hit
  Y-at-left-end in 26-58 sweeps; with (1,2,...) or (2,1,...) they never do.
* So the chain to a halt needs: a nest from X whose digit list has ≤1 digit at depth ≥ 2, with its parent's frame
  also exhausted at that moment. A timing invariant only has to forbid that, e.g. "every nest from X has ≥ 2
  digits" or "a depth-2 frame always outlasts the next inner overflow".

### Session 3, timing invariant (`depth.py`, `depth2.py`, `margin.py`, `tfit.py`)
* Depth bookkeeping: realistic runs (outer lists up to 300 digits, mixes from all-1s to mostly ≥3) show
  **no left-end event ever inside a depth-2 run** (0 in ~4,000 runs). Nests from X (depth 1 → 2) happen only when
  the outer digits are mostly 1; with many outer digits ≥3 the inner counter gets zeros appended and only carries
  with an empty digit list occur.
* So the target lemma is: **a depth-2 inner run never overflows before its frame is used up.** Then depth never
  exceeds 2, link 1 can't happen at depth ≥ 2, Φ never inverts, and the halting chain is dead.
* Margins measured at every depth-2 nest (frame f words vs words g the depth-2 counter would eat before
  overflowing if the frame went on forever):
  - pure case (all digits 1): nest at r = 6j+12 with |D| = 3·2^j − 1, f = 3·2^j − 2, g = 3·2^(j+1) − 1
    (r=18: f=4, g=11; r=24: 10 vs 23; r=30: 22 vs 47; r=36: 46 vs 95). Margin = 3·2^j + 1 ≥ 7... (min seen 6).
  - with appends: e.g. r=18, D=(3,1^23): f=23 but g=44 (the leading 3 makes the depth-2 run start with an X_3
    that appends 0^2, which doubles the overflow time). So "|D| < 3·2^j" is FALSE in general; the margin comes
    from appends delaying the overflow in step with the digits that made |D| big.
* Overflow-time formula, first pieces (`tfit.py`, r=3, steps until all digits odd): T(1^a, 0, 1^b) = 1;
  T(1^a, 2e, 1^b) = (2^(b+1) − 1)·2e. Parity of T = Φ (proved). A full closed form for T with arbitrary digits,
  plus "appends only delay overflow" (monotonicity), would give the margin lemma.

### Session 4, lemma attack (timeboxed) (`nests.py`, `d1.py`, `mono.py`, `mono2.py`)
* Depth-1 counters started at Y(3, 0^(2j+1)) with 400-word frames of 2s plus random 5s/8s (append rates up to 0.3),
  seed 2 (`d1b.txt`): every depth-2 nest is one of the structured shapes, margins 6-25:
  r=18 1^5 f4 g11; r=18 1^6 f5 g11; r=24 1^11 f10 g23; r=30 1^23 f22 g47.
* Monotonicity, "inserting one extra 3k+2 word (k ≥ 1, i.e. an append) anywhere in the frame never makes the
  overflow come sooner": 499 random X states (D = mostly 1s with up to 2 other digits in {0,2,3,5}, r ≤ 30), 0 drops
  (`mono2a.txt`, `mono2b.txt`). Fully random D gives astronomically long overflow times (cap hits), so those are irrelevant.
* No clean closed form for T(D) with arbitrary digits came out, so per the plan the lemma attack stops here.

## STATUS SUMMARY (for bbe folks)
1. Complete macro model of 115779's run (msim2.py), TM-validated on 117k+ macro steps and 40M real steps from blank.
2. Φ invariant (parity of the rightmost non-1 digit) flips every counter step; all-odd ⇒ Φ = 0, so Y never hits the
   left end unless Φ is inverted.
3. Explicit halting chain (frame-exhausted depth-≥2 nest → `1 1` parks → Y'0' bump inverts Φ → Y at left end parks J →
   Yk → L token → X eats L → HALT) is real: crafted configurations halt on the TM (steps 160 / 318).
4. Exactly one open lemma kills that chain: **a depth-2 inner run never overflows before its fuel frame is used up.**
   Evidence: pure case closed form (f = 3·2^J − 2 vs g = 3·2^(J+1) − 1), monotonicity under appends (0/499 failures),
   no left-end event in any depth-2 run across ~50k realistic runs.
5. Still to be formalized even with the lemma: Lean proofs of the macro rules (bbe's core_zero/core_even cover the
   counter step) and the closure bookkeeping.

### Session 5, the lemma is false as stated (`pp.py`, `pp2.py`, `pp3.py`, `cx.py`, `realm.py`, `top2.py`, `c/tmrun.c`)
* Reduction: inside any nest, X/Y alternate, so each fuel word = 2 counter steps, then the word from digit 2k+1 appends
  0^(2k) to the right of D. So every depth is the same process P(m, k-sequence): start (3, 0^m), 2 csteps per word,
  append 0^(2k_i), stop at bigend. `pp.py` implements P; it matches msim2 on the pure cases.
* Exhaustive search over top-level lists with 1-2 early 3s/5s/7s (`pp3.py`) finds depth-2 runs that overflow long
  before their frame ends. Example: top-level Dp(12, 1111 3 1^70): depth 1 overflows at r=12 with |D|=69 after 69
  words, depth 2 starts from 0^3 and overflows after 5 words (confirmed on the full msim2 rules, `cx.py`: depth 3).
  A fast C simulator (`c/tmrun.c`, checked against the known 161-step halt) runs that configuration 2·10^10 steps
  without halting, so no halt found, just the lemma broken.
* So "a depth-2 run never overflows before its frame is used up" is NOT a valid lemma for arbitrary top-level lists;
  it has to use what top-level lists are reachable.
* Real run from blank (msim2 from Dp(3,(0,))): top-level nests at macro step 14 (r=18, 1^6) and 5402
  (r=12, |D|=2694, D = 1 3 1^5 3 1^2686). The two early 3s make depth 1 swallow all 2694 words without overflowing
  (ends at r=15). The next top-level counter then has its active zone at the right end of ~2690 ones and chews
  leftwards through them like a binary counter, so the third top-level nest is astronomically far away.
  Simulation can't reach the reachable shapes beyond that point; a proof needs a symbolic shape theory for the
  counter on (stuff)·1^n·(suffix), i.e. a closed form for the right-end counter walking left through a block of ones.

### Session 5b, block laws and the exact real trajectory (`sym.py`, `symmac.py`, `realsym.py`)
Closed-form block laws for the counter (y = the digit left of the block, untouched unless stated; tail = 1^b):
* A: 0^(2e+1) 1^b (e ≥ 1, something to its left) → (2e+1) 1^(2^e − 1 + b), in 2^(e+1) − 1 steps.
* B: y 1^n 0^(2e) 1^b (n ≥ 1) → (y+1) 1^(n−1) (2e+1) 1^(2^(n+e) − 1 + b), in 2^(n+e+1) − 1 steps.
* B0: y 0^(2e) 1^b (y ≠ 1) → (y+2e+1) 1^(2^e − 1 + b), in 2^(e+1) − 1 steps.
* C: y 1^a 2 1^m 3 1^N (a ≥ 1) → y 2 1^(m+a) 3 1^(N + 2^(m+2)(2^a − 1)), in 2^(m+3)(2^a − 1) steps.
  (laws.py: 600/600; law C 200/200; run-length counter with laws vs plain: 388/388 incl. step counts.)
* `symmac.py`: msim2's rules on run-length D and fuel, plus batching (pure top-level count; X/Y over a run of
  2-words = 2 pure steps per word, done as an exact budgeted run; Dp-half over 2-words = last digit +2 per word).
  Checked vs msim2: 89k single macro steps, 2.2k batches (866 X-runs, 18 Dp-half runs, 1330 pure runs), 0 mismatches.
* Real trajectory, exact (macro step counts ~2^2703 by the end):
  1. top-level N at r=18, D=1^6 (depth 1 eats the frame, no overflow)
  2. top-level N at r=12, D=1 3 1^5 3 1^2686 (depth 1 eats all 2694 words, no overflow)
  3. top-level C9 at r=15, D=5 1^5 5 1^2685 3 1^(~2^2696)
  4. top-level N at r=24, D=5 1^5 5 1^2685 3 1^(~2^2702): depth 1 eats all ~2^2702 words, NO overflow, then Q
  5. the next top-level count (approximated) ends at r=24 with D=1 5 1^5 5 1^2685 3 1^(~2^2703): same shape again.
  **No depth-2 nest has happened in the real run so far.** The early 5s/3s in the top-level list append 0^4/0^2 to
  the inner counter right after it has built some 1s, and law B makes each such append cost ~2^(#ones) steps,
  so the inner counter can't overflow before the frame runs out.
* Wall: the next phase produces block lengths and step counts like 2^(2^2702), which Python ints can't hold.
  Going further needs a symbolic "tower number" type (exact parity/ordering of sums of nested powers of 2).
* Revised target lemma (replacing the false one): for reachable top-level lists, the depth-1 run always exhausts its
  frame before its counter overflows. Candidate invariant: the top-level list at every N has the shape
  (1^i) 5 1^5 5 1^2685 3 1^X with X huge; it held for the two events computed exactly plus one approximate.

### Session 6, tower numbers (`tower.py`, `chain.py`, `probe7.py`, `ct3.py`)
* `tower.py`: exact integers of the form sum c_i·2^(E_i) with E_i itself an int or tower number. Terms whose exponents
  differ by a small int get merged, so the top term decides sign/ordering; parity and //2 are exact.
  Plugged into the block laws (`sym.py` now uses pow2). Re-validated: counter 388/388, 44.7k macro steps vs msim2,
  batching 552 X-runs / 25 Dp-half runs / 41 pure runs, all 0 mismatches.
* The real run now gets past the old 2^(2^2702) wall, but the 6th phase (top-level count after the r=24 nest,
  D = 0 5 0 3 0^2 2 1^4 0^4 1^2686 0 2 1^N 2 0 with N ~ 2^2702) runs millions of ops without finishing.
  Mechanism (`probe7.py`): the active zone sits in a short prefix of small digits left of a tail like
  1^N1 3 1^N2. Every single step in the prefix unpacks the tail's 3, which re-runs law B on 1^N1 0^2: that pushes +1
  back into the prefix digit, shrinks N1 by 1, and adds ~2^(N1+1) to N2. So each prefix tick feeds back into the
  prefix, and the prefix itself counts like a binary counter over ~20 digits plus a 1^2666 block.
* Flat laws + naive linear-chain detection (`chain.py`, exact on its tests but finds no chains here) can't close this.
  Going further needs hierarchical/recursive rule induction (a Ligocki-style proof system), or a hand-derived law for
  "prefix counter with a 3-carrying tail".

### Session 7, loop laws (`scyc.py`, `eproc2.py`, `eproc3.py`, `etest.py`, `prof7.py`, `cmp7.py`)
* The stalled phase is "prefix P, then tail 1^B1 3 1^B2". Every counter step inside P unpacks the 3, and law B on
  1^B1 0^2 then re-forms it: P's last digit gets +1, B1 −1, B2 += 2^(B1+1). So P runs an "effective counter"
  E = (counter step, then +1 on the last digit), and E's behaviour does not depend on B1/B2 (once B1 is large).
* Law D (outer loop, checked j=1..5): y 1^a 2 0 1^j 0^4 1^B1 0^2 1^B2 → y 1^(a−1) 2 0 1^(j+1) 0^4 1^B1 0^2 1^(B2 + 2^(B1+j+3))
  in 2^(j+3) ops, B1 unchanged.
* E-laws (tail 1^B1 3 1^B2, B1 ≥ 64; implemented in sym.py, 400/400 exact vs plain incl. step counts):
  - E1: y 0^(2e+1) [y ≠ 1] → (y + 2e+3), ops 2^(e+2) − 2
  - E2: 0^(2e) → (2e+1), ops 2^(e+1) − 2
  - E3: y 1^n 0^(2e+1) → (y+1) 1^(n−1) (2e+3), ops 2^(n+e+2) − 2
  each with B1 −1 and B2 += ops·2^B1 (counter steps = 2·that).
* With these, the real run passes the stall. 6th top-level event: **N at r=12, D = 9 5 1^3 5 1^2685 5 1^(~2^2702) 3 1^(tower)**.
  Its depth-1 run (from 0^3) eats the first ~2^2702 words with no overflow. For the final word run (tower-many 2-words),
  the counter's time to bigend T beats twice the remaining words: T > 2W, with T and 2W of the same order
  (T ≈ 2^(2^2702)·c with c about 1.5x of 2W's). So **depth 1 still exhausts its frame, no depth-2 nest**, but with only
  a constant-factor margin here.
* New wall: the state after exactly 2W steps (to continue the run) needs *partial* versions of every law (state after t
  steps of a law, for a tower-sized sparse t). The laws are binary-counter-like, so partial states should follow from
  t's (sparse) binary expansion, but every law type would need its partial form.

### Session 8, partial laws (`sym.py` partial/_chain, `ptest.py`, `ptest2.py`, `dsc.py`)
* Laws B, C and E3 are doubling chains: a short prelude, then iterations m = 0..n−2 with cost c0·2^m, each iteration
  being "y 1^a 2 1^m X …" → "y 1^(a−1) 2 1^(m+1) X …" (X = 2e+1 for B, 3 for C, 2e+3 for E3). States at the
  iteration marks have closed forms. Partial run for t steps: skip k = floor(log2(T/c0 + 1)) iterations in closed form, then
  recurse into iteration k on a reduced state (the inert 1s on the left collapsed to one 1, re-inserted afterwards).
  The B-chain marks: after the prelude (2^(e+2) − 1 steps), y 1^(n−2) 2 (2e+1) 1^(b + 2^(e+1) − 1); iteration m adds
  2^(m+e+1) ones and costs 2^(m+e+2) steps. E3 marks: prelude 2^(e+3) − 2 ops, iteration m costs 2^(m+e+3) ops,
  B1 − 1 during iterations, B2 += ops·2^B1, steps = ops·2^(B1+1).
* Verified: 450/450 random partial runs vs the single-step reference (budgets up to 2^20); 90/90 split-run
  consistency checks (run(T1+T2) = run(T2)∘run(T1)) with budgets up to 2^400 and tower-sized blocks.
  Also fixed tower×tower multiplication and the k-estimate (start from log2 T − log2 c0).
* Real run: the 2^2702-word stretch of the second r=12 nest's depth-1 run now goes through exactly (descent ~2,700 levels).
* New wall: the final tower-sized stretch has a budget like 2^X − 2^Y (a borrow), i.e. a run of ~2^2702 one-bits.
  Each 1-bit costs one descent level, and the levels are self-similar (`dsc.py`, small case: level d state
  y 2 1^(d−1) 0 1^(m−d) 0^2 1^(N_d), with N_d's increments halving and t losing its top bit each level).
  Next step: detect such linear/geometric descents and jump L levels in closed form ("descent acceleration").

### Session 9, descent and chain acceleration (`sym.py` _mark/_try_jump/_chain_jump, `jtest.py`, `ctest.py`, `dbg11.py`)
* Partial runs are now iterative: on an overshoot, jump to the last complete iteration mark of the chain law, take one
  plain step, continue. No recursion, so a self-similar descent shows up as a loop.
* Descent jumps: if three consecutive partial events have the same shape with counts changing by constant / halving /
  doubling deltas and the step deltas halving, jump L levels. L is bounded by the leading 1-bit run of the budget
  (valid while rem >= U − U/2^L) and by decreasing counts. Checked 200/200 runs with jumps on vs off (≈85 jumps).
* Chain jumps in the normal stepping loop: a shape repeating with constant or doubling count deltas (and constant or
  doubling step deltas) is jumped k periods, bounded by decreasing counts and the budget. 82/82 vs reference.
* Real run with these: the second r=12 nest (5th exactly computed top-level event; earlier thread messages called it the 6th/7th) finishes its depth-1 run, the tower-sized frame included,
  with **no overflow and no depth-2 nest**, then YE → Q back to the top level at r=9:
  D = 2 0^6 1^2 0^4 1^4 0^2 2^2 1^2684 0^4 1^(~2^2702) 0 2 1^(tower).
  The top-level count then clears a ~2^2702-cycle law-D loop in one chain jump, and turns 1^2684 into ~536 copies of
  the block "1^3 2 0" (384 ops per copy).
* New wall: those ~536 copies then get counted like digits of a binary counter, so plain stepping needs ~2^536 ops.
  Going further needs a second level of compression (runs of a repeated *block*, with laws for counting over them),
  basically a recursive block-compressing simulator. The same thing will happen with 1^(~2^2702) blocks, and there it's
  unavoidable.
* Tally of the exact real trajectory so far: 5 top-level events computed exactly (N r=18, N r=12, C9 r=15, N r=24,
  N r=12), plus the full depth-1 run of the last one, reaching ~2^(2^2702) macro steps (tower). Every nest was depth 1 only, with the inner run exhausting its frame each time. The closest margin was a
  constant factor of ~1.5 (the last r=12 nest's final stretch). Still no halting chain in sight.
