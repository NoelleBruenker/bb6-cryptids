# Nested-counter pair (13 Dec 2026)

> **Notation:** `[d]^n` (and in older sections sometimes `d^n` for d ≥ 2) means the digit d repeated n times, e.g. `[1]^2684` = 2,684 ones. Plain `2^k` is a power of two.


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
   - `Q` (`0 [1]^4 B>0`) with last digit 1  -> covered (phase2_sweep)
   - `Q` with last digit 2, 3, 5, ... (e.g. r=6 ds=3 ends `... 1 2 end4`) -> NOT covered
   - a third right-end shape `0 [1]^7 B>0` ("end7", e.g. r=6 n=7, r=12 n=6) -> NOT covered by any rule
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
  `[1]^r` (r ≡ 0 mod 3) · digits (any naturals) · stack of (frontier phase, list of odd passed digits) · outer end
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
- X_j with w_1 (last) -> Q, appending [0]^(2j/3-2) 2 for j ≥ 3. j=0 is a different shape still to pin down.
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
* **carry-9 is a nest with no inner digits.** At leftmost block [1]^(6j+9) and all digits odd (ks), from Dp
  (no fuel) or X_jj: → Dp(3, (), '', [3j+2] + [3k+2 for ks] + [park] + F), park = 1 from Dp, jj+1 from X.
  (bbe's carry9_sweep is this plus the next Dp-with-fuel sweep composed.) Nest ([1]^(6j+6)) is the same with Y(3,
  [0]^(2j+1), '010'(10)^(3k1), ...).
* **Dp with fuel = a walk over the words** (`walk`): out = counter(D) + [0]; word 3k+2 → digits [0]^(2k) 1
  (same cell length, rewritten in place); word 3t+1 → [0]^(2t) then X-style consume of the next word (→ Y), or Dp
  if it was the last word and t=0; word 3t+3 (only via a half word) → [0]^(2t) 0 and stop as Dp-half on the next
  word; running out of words → Q (dropping the last digit 1).
* **Dp-half** = Dp with prefix `0(10)^n` (the first word lost one 0): same walk with word n+1 and no lead 0.
* **Y with prefix `0` and fuel**: counter, out += [1], then by the first word m: 3k+2 → [0]^(2k), stop as Dp-half
  on the next word; 3t+1 (t≥1) → [0]^(2t-1) 1, keep walking; m=1 → last digit +1, keep walking.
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
  ([0]^(2t), consume next word → Y); j=3t+1 / 3t+2 behave like words 3t+2 / 3t+3. The j≢0 case is reachable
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
has to come from the counter's structure: counter(D) is all-odd only for D = Y++[a,0]++[1]^n (Y all odd, a odd) or the
raw case 0 [1]^n; the X→Y walk appends [0]^(2t), so Y is all-odd only after a j=0 X step on such a D.

## Session 2, end: closure attempt

**Φ invariant (proved by hand, by cases on stepD):** let Φ(D)=1 iff the rightmost digit that is not 1 is a 0.
Every counter step flips Φ (zero case, even case, both raw cases, the r=3 left end; checked against T(D) parity for
all 3,904 digit lists of length ≤5 with digits ≤4, `tpar.py`). All-odd ⇒ Φ=0. Nest start Y(3,[0]^(2j+1)) has Φ=1, the
walk's appends ([0]^(2t), [0]^(2k)1, lead 0) keep Φ=1 in Y. So in the normal flow **Y always has Φ=1 and can never hit
the left end**; only X, Dp0 and Dp-half can, and all three have rules (park = 1, j+1, n+1).

New rules this round (all TM-checked by `fuzz*.py`):
* Nest with no digits: W = ks + park + rest, Y(3, [0]^(2j+1), ypre(W0, W[1:]), W[1:]) (covers D=() too).
* Dp-half at the left end: same as X with park n+1.
* Walk ending on a 3t+1 word → Dp(out + [0]^(2t)); on a 3t+3 word → Dp(out + [0]^(2t) + [0]).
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
  - with appends: e.g. r=18, D=(3,[1]^23): f=23 but g=44 (the leading 3 makes the depth-2 run start with an X_3
    that appends [0]^2, which doubles the overflow time). So "|D| < 3·2^j" is FALSE in general; the margin comes
    from appends delaying the overflow in step with the digits that made |D| big.
* Overflow-time formula, first pieces (`tfit.py`, r=3, steps until all digits odd): T([1]^a, 0, [1]^b) = 1;
  T([1]^a, 2e, [1]^b) = (2^(b+1) − 1)·2e. Parity of T = Φ (proved). A full closed form for T with arbitrary digits,
  plus "appends only delay overflow" (monotonicity), would give the margin lemma.

### Session 4, lemma attack (timeboxed) (`nests.py`, `d1.py`, `mono.py`, `mono2.py`)
* Depth-1 counters started at Y(3, [0]^(2j+1)) with 400-word frames of 2s plus random 5s/8s (append rates up to 0.3),
  seed 2 (`d1b.txt`): every depth-2 nest is one of the structured shapes, margins 6-25:
  r=18 [1]^5 f4 g11; r=18 [1]^6 f5 g11; r=24 [1]^11 f10 g23; r=30 [1]^23 f22 g47.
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
  [0]^(2k) to the right of D. So every depth is the same process P(m, k-sequence): start (3, [0]^m), 2 csteps per word,
  append [0]^(2k_i), stop at bigend. `pp.py` implements P; it matches msim2 on the pure cases.
* Exhaustive search over top-level lists with 1-2 early 3s/5s/7s (`pp3.py`) finds depth-2 runs that overflow long
  before their frame ends. Example: top-level Dp(12, 1111 3 [1]^70): depth 1 overflows at r=12 with |D|=69 after 69
  words, depth 2 starts from [0]^3 and overflows after 5 words (confirmed on the full msim2 rules, `cx.py`: depth 3).
  A fast C simulator (`c/tmrun.c`, checked against the known 161-step halt) runs that configuration 2·10^10 steps
  without halting, so no halt found, just the lemma broken.
* So "a depth-2 run never overflows before its frame is used up" is NOT a valid lemma for arbitrary top-level lists;
  it has to use what top-level lists are reachable.
* Real run from blank (msim2 from Dp(3,(0,))): top-level nests at macro step 14 (r=18, [1]^6) and 5402
  (r=12, |D|=2694, D = 1 3 [1]^5 3 [1]^2686). The two early 3s make depth 1 swallow all 2694 words without overflowing
  (ends at r=15). The next top-level counter then has its active zone at the right end of ~2690 ones and chews
  leftwards through them like a binary counter, so the third top-level nest is astronomically far away.
  Simulation can't reach the reachable shapes beyond that point; a proof needs a symbolic shape theory for the
  counter on (stuff)·[1]^n·(suffix), i.e. a closed form for the right-end counter walking left through a block of ones.

### Session 5b, block laws and the exact real trajectory (`sym.py`, `symmac.py`, `realsym.py`)
Closed-form block laws for the counter (y = the digit left of the block, untouched unless stated; tail = [1]^b):
* A: [0]^(2e+1) [1]^b (e ≥ 1, something to its left) → (2e+1) [1]^(2^e − 1 + b), in 2^(e+1) − 1 steps.
* B: y [1]^n [0]^(2e) [1]^b (n ≥ 1) → (y+1) [1]^(n−1) (2e+1) [1]^(2^(n+e) − 1 + b), in 2^(n+e+1) − 1 steps.
* B0: y [0]^(2e) [1]^b (y ≠ 1) → (y+2e+1) [1]^(2^e − 1 + b), in 2^(e+1) − 1 steps.
* C: y [1]^a 2 [1]^m 3 [1]^N (a ≥ 1) → y 2 [1]^(m+a) 3 [1]^(N + 2^(m+2)(2^a − 1)), in 2^(m+3)(2^a − 1) steps.
  (laws.py: 600/600; law C 200/200; run-length counter with laws vs plain: 388/388 incl. step counts.)
* `symmac.py`: msim2's rules on run-length D and fuel, plus batching (pure top-level count; X/Y over a run of
  2-words = 2 pure steps per word, done as an exact budgeted run; Dp-half over 2-words = last digit +2 per word).
  Checked vs msim2: 89k single macro steps, 2.2k batches (866 X-runs, 18 Dp-half runs, 1330 pure runs), 0 mismatches.
* Real trajectory, exact (macro step counts ~2^2703 by the end):
  1. top-level N at r=18, D=[1]^6 (depth 1 eats the frame, no overflow)
  2. top-level N at r=12, D=1 3 [1]^5 3 [1]^2686 (depth 1 eats all 2694 words, no overflow)
  3. top-level C9 at r=15, D=5 [1]^5 5 [1]^2685 3 [1]^(~2^2696)
  4. top-level N at r=24, D=5 [1]^5 5 [1]^2685 3 [1]^(~2^2702): depth 1 eats all ~2^2702 words, NO overflow, then Q
  5. the next top-level count (approximated) ends at r=24 with D=1 5 [1]^5 5 [1]^2685 3 [1]^(~2^2703): same shape again.
  **No depth-2 nest has happened in the real run so far.** The early 5s/3s in the top-level list append [0]^4/[0]^2 to
  the inner counter right after it has built some 1s, and law B makes each such append cost ~2^(#ones) steps,
  so the inner counter can't overflow before the frame runs out.
* Wall: the next phase produces block lengths and step counts like 2^(2^2702), which Python ints can't hold.
  Going further needs a symbolic "tower number" type (exact parity/ordering of sums of nested powers of 2).
* Revised target lemma (replacing the false one): for reachable top-level lists, the depth-1 run always exhausts its
  frame before its counter overflows. Candidate invariant: the top-level list at every N has the shape
  ([1]^i) 5 [1]^5 5 [1]^2685 3 [1]^X with X huge; it held for the two events computed exactly plus one approximate.

### Session 6, tower numbers (`tower.py`, `chain.py`, `probe7.py`, `ct3.py`)
* `tower.py`: exact integers of the form sum c_i·2^(E_i) with E_i itself an int or tower number. Terms whose exponents
  differ by a small int get merged, so the top term decides sign/ordering; parity and //2 are exact.
  Plugged into the block laws (`sym.py` now uses pow2). Re-validated: counter 388/388, 44.7k macro steps vs msim2,
  batching 552 X-runs / 25 Dp-half runs / 41 pure runs, all 0 mismatches.
* The real run now gets past the old 2^(2^2702) wall, but the 6th phase (top-level count after the r=24 nest,
  D = 0 5 0 3 [0]^2 2 [1]^4 [0]^4 [1]^2686 0 2 [1]^N 2 0 with N ~ 2^2702) runs millions of ops without finishing.
  Mechanism (`probe7.py`): the active zone sits in a short prefix of small digits left of a tail like
  [1]^N1 3 [1]^N2. Every single step in the prefix unpacks the tail's 3, which re-runs law B on [1]^N1 [0]^2: that pushes +1
  back into the prefix digit, shrinks N1 by 1, and adds ~2^(N1+1) to N2. So each prefix tick feeds back into the
  prefix, and the prefix itself counts like a binary counter over ~20 digits plus a [1]^2666 block.
* Flat laws + naive linear-chain detection (`chain.py`, exact on its tests but finds no chains here) can't close this.
  Going further needs hierarchical/recursive rule induction (a Ligocki-style proof system), or a hand-derived law for
  "prefix counter with a 3-carrying tail".

### Session 7, loop laws (`scyc.py`, `eproc2.py`, `eproc3.py`, `etest.py`, `prof7.py`, `cmp7.py`)
* The stalled phase is "prefix P, then tail [1]^B1 3 [1]^B2". Every counter step inside P unpacks the 3, and law B on
  [1]^B1 [0]^2 then re-forms it: P's last digit gets +1, B1 −1, B2 += 2^(B1+1). So P runs an "effective counter"
  E = (counter step, then +1 on the last digit), and E's behaviour does not depend on B1/B2 (once B1 is large).
* Law D (outer loop, checked j=1..5): y [1]^a 2 0 [1]^j [0]^4 [1]^B1 [0]^2 [1]^B2 → y [1]^(a−1) 2 0 [1]^(j+1) [0]^4 [1]^B1 [0]^2 [1]^(B2 + 2^(B1+j+3))
  in 2^(j+3) ops, B1 unchanged.
* E-laws (tail [1]^B1 3 [1]^B2, B1 ≥ 64; implemented in sym.py, 400/400 exact vs plain incl. step counts):
  - E1: y [0]^(2e+1) [y ≠ 1] → (y + 2e+3), ops 2^(e+2) − 2
  - E2: [0]^(2e) → (2e+1), ops 2^(e+1) − 2
  - E3: y [1]^n [0]^(2e+1) → (y+1) [1]^(n−1) (2e+3), ops 2^(n+e+2) − 2
  each with B1 −1 and B2 += ops·2^B1 (counter steps = 2·that).
* With these, the real run passes the stall. 6th top-level event: **N at r=12, D = 9 5 [1]^3 5 [1]^2685 5 [1]^(~2^2702) 3 [1]^(tower)**.
  Its depth-1 run (from [0]^3) eats the first ~2^2702 words with no overflow. For the final word run (tower-many 2-words),
  the counter's time to bigend T beats twice the remaining words: T > 2W, with T and 2W of the same order
  (T ≈ 2^(2^2702)·c with c about 1.5x of 2W's). So **depth 1 still exhausts its frame, no depth-2 nest**, but with only
  a constant-factor margin here.
* New wall: the state after exactly 2W steps (to continue the run) needs *partial* versions of every law (state after t
  steps of a law, for a tower-sized sparse t). The laws are binary-counter-like, so partial states should follow from
  t's (sparse) binary expansion, but every law type would need its partial form.

### Session 8, partial laws (`sym.py` partial/_chain, `ptest.py`, `ptest2.py`, `dsc.py`)
* Laws B, C and E3 are doubling chains: a short prelude, then iterations m = 0..n−2 with cost c0·2^m, each iteration
  being "y [1]^a 2 [1]^m X …" → "y [1]^(a−1) 2 [1]^(m+1) X …" (X = 2e+1 for B, 3 for C, 2e+3 for E3). States at the
  iteration marks have closed forms. Partial run for t steps: skip k = floor(log2(T/c0 + 1)) iterations in closed form, then
  recurse into iteration k on a reduced state (the inert 1s on the left collapsed to one 1, re-inserted afterwards).
  The B-chain marks: after the prelude (2^(e+2) − 1 steps), y [1]^(n−2) 2 (2e+1) [1]^(b + 2^(e+1) − 1); iteration m adds
  2^(m+e+1) ones and costs 2^(m+e+2) steps. E3 marks: prelude 2^(e+3) − 2 ops, iteration m costs 2^(m+e+3) ops,
  B1 − 1 during iterations, B2 += ops·2^B1, steps = ops·2^(B1+1).
* Verified: 450/450 random partial runs vs the single-step reference (budgets up to 2^20); 90/90 split-run
  consistency checks (run(T1+T2) = run(T2)∘run(T1)) with budgets up to 2^400 and tower-sized blocks.
  Also fixed tower×tower multiplication and the k-estimate (start from log2 T − log2 c0).
* Real run: the 2^2702-word stretch of the second r=12 nest's depth-1 run now goes through exactly (descent ~2,700 levels).
* New wall: the final tower-sized stretch has a budget like 2^X − 2^Y (a borrow), i.e. a run of ~2^2702 one-bits.
  Each 1-bit costs one descent level, and the levels are self-similar (`dsc.py`, small case: level d state
  y 2 [1]^(d−1) 0 [1]^(m−d) [0]^2 [1]^(N_d), with N_d's increments halving and t losing its top bit each level).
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
  D = 2 [0]^6 [1]^2 [0]^4 [1]^4 [0]^2 2^2 [1]^2684 [0]^4 [1]^(~2^2702) 0 2 [1]^(tower).
  The top-level count then clears a ~2^2702-cycle law-D loop in one chain jump, and turns [1]^2684 into ~536 copies of
  the block "[1]^3 2 0" (384 ops per copy).
* New wall: those ~536 copies then get counted like digits of a binary counter, so plain stepping needs ~2^536 ops.
  Going further needs a second level of compression (runs of a repeated *block*, with laws for counting over them),
  basically a recursive block-compressing simulator. The same thing will happen with [1]^(~2^2702) blocks, and there it's
  unavoidable.
* Tally of the exact real trajectory so far: 5 top-level events computed exactly (N r=18, N r=12, C9 r=15, N r=24,
  N r=12), plus the full depth-1 run of the last one, reaching ~2^(2^2702) macro steps (tower). Every nest was depth 1 only, with the inner run exhausting its frame each time. The closest margin was a
  constant factor of ~1.5 (the last r=12 nest's final stretch). Still no halting chain in sight.

### Session 10, proof attempt: margin table (`margins.py`, `margins.txt`)
Exact real trajectory from blank, every depth-1 fuel stretch ("XRUN": c words of digit 1, i.e. 2c counter steps). T = the inner
counter's exact time to overflow from the start of the stretch. The stretch is safe iff T > 2c. iN = an N-bit integer,
T(2^x) = a tower number with top term 2^x.

| top-level nest | stretch words c | T | log2(T/2c) |
|---|---|---|---|
| N r=18, [1]^6 | 4 | 22 | ~1 (22 vs 8) |
| N r=12, [1] [3] [1]^5 [3] [1]^2686 | 3 | 62 | ~3 |
| | 2684 | 6654 | **~0 (6654 vs 5368, ratio 1.24)** |
| N r=24, [5] [1]^5 [5] [1]^2685 [3] [1]^i2702 | 3 | 366 | ~6 |
| | 2683 | 91134 | ~4 |
| | i2702 | i2704 | ~1 |
| N r=12, [9] [5] [1]^3 [5] [1]^2685 [5] [1]^i2702 [3] [1]^T(2^i2702) | 1 | 2542 | ~10 |
| | 2683 | 162302 | ~5 |
| | i2702 | i2706 | ~3 |
| | T(2^i2702) | T(2^i2702) | ~1 |

(The C9 at r=15 and the first C9 at r=9 have no fuel stretch.)
* Pattern: the *last* (longest) stretch of each nest always has a margin of only a small constant factor (1.24x to ~4x),
  while earlier stretches have comfortable margins. The last [1]-block of the top-level list was built by a counter
  process whose length matches the inner counter's time to within a constant, because the inner run re-encodes the
  top-level list (each digit 2k+1 appends [0]^(2k) to the inner counter). So the margin is structural, not luck,
  but any proof has to be exact about those constants. Loose exponential bounds won't do.

## Session 11: small-parameter cycles are a dead end

- memo.py (memoized suffix processing on plain digit lists) matches plain counter stepping: 60/60 (seed 1) and 300/300 (seed 2), see memotest.py.
- It doesn't help, because lists blow up in length: proc on the last 12 digits of the stalled post-nest list gives [1] [7]^2 [1] [3] [1]^4246, after ~2^14 steps. In run-length form the output is compact, but getting there isn't.
- probe.py steps the stalled r=3 list with all of sym.py's laws. The middle ~15 run-length tokens behave like a chaotic small-digit counter: digits up to 8, and the left part [1] [0] [1] [0]^5 only loses one 0 after ~150k law-ops. Meanwhile the tail [1]^N grows by 4 per op. None of the block laws fire, because the 3 next to the tail has [1]^1 in front of it rather than a long run.
- Conclusion: even "small" versions of the real top-level shapes take non-elementary time to finish one top-level cycle. So fitting a cycle map by simulation isn't feasible, and the shape grammar can't be read off from runs.

## Session 12: invariant hunt, overflow time is affine in 2^n per block (`tfit3.py`, `tfit4.py`, `tfit5.py`)
T(S) = the counter's steps from list S (r=3, left side absorbing, i.e. memo.proc) until all digits are odd, which is the time until the next left-end event.
* Where the last-stretch margin comes from (margins.txt): at the start of each nest's last stretch, the inner counter ends in `[1]^m [2]`, where m is the
  length of the top-level's second-to-last block. The stretch itself has ~2^m words, because the top level built its last block from that [1]^m.
  So the margin compares two doublings of the same block.
* **Doubling law for T:** T(P [1]^n [2e]) = (T(P [2e]) + 2^e)·2^n − 2^e for e ≥ 1, and T(P [1]^n [0]) = (T(P [0]) − 1)·2^n + 1 (2840/2840 random P, n ≤ 5).
* **General form:** for any suffix Q that isn't all odd, T(P [1]^n Q) = (T(P Q) + c_Q)·2^n − c_Q, where c_Q depends only on Q, not on P
  (tfit4.py: 68/68 affine; tfit5.py: c constant across 10 prefixes for 16 suffixes, e.g. c_(2)=2, c_(4)=4, c_(6)=8, c_(0)=−1, c_(0,0)=1, c_(2,2)=−2, c_(0,3)=4).
  So T of a run-length list with giant [1]-blocks is a composition of affine maps in 2^(block length), which can be evaluated exactly in tower numbers.
* Next: a formula for c_Q (or a recursion over Q's run-length tokens), a mechanistic proof of the affine law (induction via proc's right-to-left recursion),
  then the same kind of formula for how the top level builds its last block, then compare them.
* **Run-length counter with extrapolation (`rlproc.py`, `rltop.py`):** proc on run-length lists. Any run longer than K=7 is
  evaluated at n=3..7, fitted as a + b·n + c·2^n (T, and every output run count; digits and inc have to agree), checked
  on the extra points, then evaluated at the real length.
  Checks: 144k random lists vs plain memo proc, 0 bad (`rltest.py`). top_pure vs cstep: 300/300. Budgeted top_budget/partial
  vs cstep: 219/219 + 276/276 (`rlbt.py`).
* The "chaotic" stalled list from session 11 finishes instantly: [1][0][1][0]^5... at r=3 reaches the next bigend at
  r=6 with [3] [5]^2 [3] [7] [1] [7]^2 [1] [3] [1]^58265750 after ~2^26.8 steps (`rlstall.py`).
* So a full small top-level cycle completes: N r=12 [9][5][1][5][1]^2[5][1]^2[3][1]^2 → (depth 1 eats its frame) → next top N at r=6.
  cyc.py fix: an inner C9 (a carry from X with an empty list) is normal and doesn't end the cycle; only an inner N (depth 2) does.
* **Budgeted runs (`rlproc.partial`, `rltop.top_budget`):** the state after exactly b steps. Binary-style descent: a leading [1]^c block jumps
  straight to the right sub-block. Long self-similar descent chains are extrapolated too (`_pextrap`): the run length n is varied with b
  held fixed, or with T−b held fixed, or with b = K·2^(n+s) + rest (s and rest may be tower numbers). Checked: rlbt.py vs cstep 656/656,
  pextest.py (extrapolated vs non-extrapolated partial) 480/480.
* tower numbers now go through rlproc (fit uses a, b, C with v(n) = a + b·n + C·2^(n−3), so no division is needed).
* Gotcha: functools.lru_cache recursion counts against Python 3.13's C stack (~3k frames). Replaced it with dict memos.
* **Small-start cycles (`cyc3.py 1 2 2 2 6`, `cyc3_1_2_2_2.txt`):** 5 full top-level cycles, no depth-2 nest (inner C9s with an empty list only).
  Shape after each cycle: (a few small digits) [odd] [1]^n1 [odd] [1]^n2 ... [3] [1]^(c·2^(n_last)), so each cycle appends a block ~2^(previous block).
* **REAL run from blank (`cycreal.py`, `cycreal.txt`), now past the old event-5 wall:**
  - c0 C9 r=9 [] → N r=18 [1]^6
  - c1 → N r=12 [1] [3] [1]^5 [3] [1]^2686
  - c2 → C9 r=15 [5] [1]^5 [5] [1]^2685 [3] [1]^i2696
  - c3 → N r=24 [5] [1]^5 [5] [1]^2685 [3] [1]^i2702
  - c4 → N r=12 [9] [5] [1]^3 [5] [1]^2685 [5] [1]^i2702 [3] [1]^T
  - c5 (NEW) → C9 r=9 [9] [1] [5] [1]^3 [3] [1] [3] [1]^2683 [5] [1]^i2702 ...
  - c6 (NEW) → N r=18 ...
  No depth-2 nest anywhere so far. Caveat: the extrapolation is an empirically validated law (affine in 2^n), not yet proved.
* **Real run, cycles 0-9 (`cycreal.txt`, compact notation: iN = N-bit integer, Tk(2702) = tower of height k on a 2702-bit number):**
  - c4 N r=12 [9] [5] [1]^3 [5] [1]^2685 [5] [1]^i2702 [3] [1]^T1
  - c5 C9 r=9 [9] [1] [5] [1]^3 [3] [1] [3] [1]^2683 [5] [1]^i2702 [5] [1]^T1 [3] [1]^T2
  - c6 N r=18 (same list)
  - c7 C9 r=9 [3]^2 [1] [5] [7] [1]^5 [3] [1]^2683 [3] [1] [3] [1]^i2702 [5] [1]^T1 [5] [1]^T2 [3] [1]^T3
  - c8 N r=18 (same list)
  - c9 C9 r=9 [7] [5] [1]^2 [3] [5] [1]^4 [7] [1]^2685 [3] [1]^i2702 [3] [1] [3] [1]^T1 [5] [1]^T2 [5] [1]^T3 [3] [1]^T4
  So the run settles into rounds of "C9 at r=9 → count → N at r=18 with the same list → nest + count → C9 at r=9". Each round adds one tower
  level at the right end (the old last separator 3 becomes 5, and a new [3] [1]^T(k+1) is appended). A `[3] [1] [3]` marker walks one block to the right
  per round, and the head (first ~6 tokens) churns but stays small. **Zero depth-2 nests in all of it.**
* **Margins (`cycmargin.txt`):** for each depth-1 fuel stretch, log2(T_overflow / budget): the earlier stretches have growing margins
  (9, 5, 4, ... bits), while the last stretch of every nest is ~1 bit (≈ factor 2; 0.3 bits for the r=12 nest in c1).
  So the binding constraint is always the last stretch, whose margin stays ≈ constant.
* Proof shape this suggests: a grammar "small head · ladder of [odd] [1]^(tower_k)" + one round = one tower level + last-stretch margin ≥ const.
  Missing: (1) a proof of the affine law, (2) a proof that the head stays in a finite/structured set (it's churning; needs its own analysis),
  (3) the exact constant in the last-stretch margin.

## Session 13: T is PROVED to be a 3-state weighted automaton (`proof_T.md`, `tform*.py`)
* Interface classes (`iface2.py`, `automaton.py`): T(P X) = a_X·T(P Y) + b_X, where Y ∈ {(1), (0), (2)} by X's class.
  The class transitions per digit give a right-to-left weighted automaton for T.
* Proved by hand with a potential-function argument: Φ = 0 on all-odd lists, Φ ≥ 1 otherwise, and Φ drops by exactly 1 per step.
  Full case table is in proof_T.md. Numeric checks: 3k lists and 157k steps, 0 bad.
* So the affine law for T (the overflow time) is now a theorem. Still empirical: the affine extrapolation of output states and incs.
* **Validation of the extrapolation at real (tower) scale (`phirl.py`, `cyccheck.py`):** `phirl.Phi` evaluates the proved closed form
  on run-length lists with tower counts. Every rlproc extrapolation with a block > 10^6 in the real run was checked against it:
  cycles 0-6, 63,434 extrapolations, **all T values exact** (0 mismatches). So the T half of the big-number simulation is now backed by a theorem.

## Session 13b: the whole proc is proved (`proof_proc.md`, `fastproc.py`, `rlexact.py`)
* One-pass recursion for proc = (T, inc, final list) with five cases (lemmas O / R / U = re-entry into an already-odd tail). Proof by induction.
  fastproc vs brute force: 5,943 lists, 0 bad.
* `rlexact.rproc`: the same recursion on run-length lists with tower counts. Long [1]-runs are summed in closed form
  (after at most 4 explicit digits the carry is 1 and the multiplier a doubles per 1). vs fastproc: 9,323 lists, 0 bad.
* Cross-check in the real run (`cyccheck2.py`): all 203,845 extrapolated proc results through cycle 6 equal rproc exactly (T, inc, list).
* rlproc now uses rproc (USE_EXACT=True), falling back to extrapolation only if a long non-1 run appears (none so far).
  Real-run log with it (`cycreal_exact.txt`) is identical through cycle 9.
* Still empirical: `partial` (the state after exactly b steps) uses descent + `_pextrap` chain extrapolation.
  The macro rules (msim2/symmac) are TM-validated, not proved.
* proof_T.md was tidied: Φ-values are defined syntactically, so positivity no longer looks circular (review nit).

## Session 13c: tower speedup
- tower.py normalisation rewritten (terms grouped by non-constant exponent part, offsets merged, factors of 2 pulled out). towertest.py: 3000 random exprs old vs new, sign/desc/parity, 0 bad.
- cycreal with exact proc + caps + new tower: trajectory identical to cycreal_exact.txt through cycle 9; cycle 9 381 s -> 78 s, cycle 8 56 s -> 19 s.
- Updated bundle in timingbox_job/ (rlproc, rlexact, tower, cycreal tl=10**9, fastproc). Handed to the box for one solo run of cycreal.py 40, replacing the old job.

## Session 13d: partial made exact; tower bug
- Lemma Tail (trailing 1s inert) and Lemma Level (binary readout for 1^j Q) proved, see proof_partial.md.
  Implemented in rlproc.py (USE_TAIL, USE_LEVEL) + pexactH.py. USE_PEX now False by default: the simulator
  uses no extrapolation at all (proc via rproc, extrap count 0; partial via recursion + the two lemmas).
- Found a bug in the session-13c tower speedup: terms whose exponents are equal in value but written
  differently landed in different groups and were never merged, so sign() could be wrong. Fixed by
  _crossmerge (merge any two terms whose exponents differ by a small int, checked by exact subtraction).
  Costs speed (cycle 9: 78 s -> ~200 s). Old trajectory reproduced through cycle 9 both with and without
  extrapolation. The box job d7bf used the buggy version; replaced by a run with the fixed one (bb6job3).

## Session 13e: left part is load-bearing (`indep.py`, ind_*.txt)
- Box exact run (fixed tower, zero extrapolation) verified cycles 0-12 identical to earlier runs; cancelled 4h45m into cycle 13.
- Took the cycle-6 state and replaced everything left of `[5][1]^i2702 [5][1]^T1 [3][1]^T2` with 5 other left parts
  ([3][1]^2683, [7][1][3][1]^2683, [5][1]^4[9][1]^2600, [3][1][3][1]^2683, [1]^3[11][1]^2683). Real left part: 2 rounds in 111 s.
  All 5 variants finish round 0 (the C9->N count) but in round 1 the inner counter overflows during the fuel stretch
  (state X with a tiny inner list and fuel [2]^2639.. [8] [2]^huge), i.e. a deeper nest, and grind past 10^6 macro ops.
- So right-end-only invariants can't work: the left region's capacity is exactly what supplies the ~1-bit last-stretch margin.

## Session 13f: exact last-stretch margins (`margin4.py`)
- At the start of each round's last fuel stretch the inner list ends `[2] [0]^2 [1]^(prev top block) [2]`.
- Exact overflow/fuel ratio T/t of that last stretch: 1.5625 (round from cycle 4), 1.5811 (cycle 6), 1.5381 (cycle 8).
  Earlier stretches: 16.4 (c6), 65.8 and 13.3 (c8). So the binding margin sits in a narrow band ~1.54-1.58, wobbling with
  the left region, no visible recurrence from 3 points; each further point costs ~40 min+ (cycle 10->11 nest).
- Proof would need: ratio > 1 forever, i.e. control of T(P·[2]) for the churning left encoding P vs the top level's fuel constant.

## Session 13g: Lean, macro rules (lean2/, in bbe holdouts/<M>/lean as InnerRules2.lean + Inner2.lean, local only)
- Existing bbe Lean for 115779 rebuilt here: ALL CHECKED. It covers outer sweeps, X/Y inner sweeps eating a passed 1 (tok), nest start.
- End pieces are local: the head only touches ~10 cells at the frontier, so each piece holds for ANY tape right of it.
  New (symtm, kernel): x_word (A> 0 0 1 0 0 0 1 0 R -> 11111 0 111 0 F> 0 R), x_inword (A> 0 0 1 0 1 R -> 11111 0 11 E> R), y_left_gen.
- Inner2.lean (kernel): inner_X_zero_w / inner_X_even_w (X meets the start of any fuel word -> Yw, Y with prefix 0 and
  the rest of the word), inner_X_zero_in / inner_X_even_in (X inside a word -> Xw, two cells further in).
- Next families: Yw with R = 0... (Y'0'), Xw with R = 0... (E> 0), Dp-walk/Dp-half, Q, carry/nest from X/Y/Dp-with-fuel.
- Family 2 (Y'0' / walk) exploration, raw TM (`lean2/cross*.py`, `y0.py`, `trace.py`): Y with bare prefix 0 starts with
  F 0 -> 1 L D (1 step), then the left pass treats the `111` as an odd block (passed); on return the right pass walks the fuel.
  Crossing a word 0 0 (1 0)^m from `111 A>`: behaviour is period 3 in m (m=3k+1 -> phase Y end, 3k+2 -> X 'E> 0' end at the
  next word, 3k -> E inside the next word), matching symmac's walk (3t+1 / 3t+2 / 3t+3). Each (1 0)^3 becomes (0 1 1)^2,
  so shift rules over (101010)^k should give symtm proofs. Not yet pinned to exact end patterns.
- bbe tools have a generic rleaccel_lean.py/MacroRules.lean pipeline (rules proved by induction on k) that may do much of this.
- **WalkRules.lean (kernel, all k, any R):** the right pass at a word boundary `111 A> 0 0 (1 0)^m`:
  m=3k+1 -> `11111 (011011)^k 0 111 0 F>` (phase Y, eats `0 0 1` of the next word); m=3k+2 -> `11111 (011011)^k 0 111 A>`
  (digits [0]^(2k) 1, walk continues); m=3k+3 -> `... 0 11 0 111 D>` (phase Dp, eats the next word's first 0).
  Dp half words `0 (1 0)^n` after the Dp left piece: half_0 / half_1 / half_2 likewise. This is symmac's walk, proved.
- Left-start pieces per phase (concrete, all local): Dp `0 111 D> 0 R -> D> 0 0 0 1 0 R` (6), Y = y_left (7),
  Y'0' `0 111 0 F> 0 0 R -> D> 0 0 0 1 0 1 0 0 R` (7), X = x_left (5).
- Transition census from 40 random nested runs (lean2/collect.py): Y->X, X->Y, X->Dp, Dp->Y, Dp->Dp, Y->Y, Y->Q.
- Still to do: prove the Dp and Y'0' left pieces, compose sweeps with a Lean `walk` over fuel lists, left-end
  events from inner phases (carry/nest from X/Y/Dp-with-fuel), Q -> Dp, then the closure/reduction theorem.

## Session 13h: Lean, left pieces + fuel walk algebra (all kernel-checked)
- LeftRules.lean (gen4.py, symtm): dp_left `0111 D>0 R -> D> 00010 R` (6), y0_left `0 111 0 F>0 0 R -> D> 0001010 R` (7). Note: earlier recorded Y'0' end pattern had one 0 too many.
- Walk.lean: fuel ks R (= modR ks R, theorem fuel_modR), walk_fuel over any list, walkL_enc: crossing fuel appends walkD ks, where passed digit 2k+1 -> digits 1, 0^(2k) (same shape as stepD's continuation).
- DpSweep.lean: configs Aw (right pass at word boundary), Dpw, Yg (Yw = Yg L ds (0 R)).
  aw_fuel / aw_w1 / aw_w3; post-core lemmas pc_w1/w2/w3 and half0/1/2_enc (hyp: 1^5 L' = [S]);
  dp_core_zero/even, y0_core_zero/even, close_zero/even;
  whole sweeps dp_sweep_fuel_w3 and y0_sweep_fuel_w1 as examples.
- Shape of every sweep: left-start piece (x_left / y_left / dp_left / y0_left) -> core_zero/even -> post-core walk over words
  (n = 2 mod 3 continue, 1 -> phase Y, 0 -> phase Dp; Dp's own half word via half_0/1/2).

## Session 13i: Lean, left-end events + phase Q (all kernel-checked; full check.sh build ALL CHECKED)
- LeftEnd.lean: PostCore predicate (`111 L' A> T` with `1^5 L' = [S]`). For ANY tape T right of the inner counter:
  lend_raw_zero (block +6), lend_raw_even (block +3), lend_carry3, lend_carry9 (block -> 1^3 + zeros),
  lend_nest (all odd, first digit 1, block 1^(6j+6): a new nest in phase Y with modR ks T to the right).
  Raw/zero/even hc derived from the outer sweep theorems by determinism (l_of_F_P).
- QRules.lean (gen5.py): q_local `L 11 0 1111 B> 0^inf -> L 11111 0 11 0 1 B> 0^inf` (25).
- QEnd.lean: aw_blank (Aw L E blank -> Q L E in 1 step: passed region used up), q_sweep: Q (ds++[d]) -> P (ds++[d+1,0]) for every d.
- Observation: after x_left + core, the X remainder `0 0 1 0 (10)^m` is itself a word of size m+1, so pc_w1/2/3 cover it too.
- Left for closure: a macro-state language (digits | phase | list of words/halves | blank) and a step function whose every case is one of these lemmas, then show the simulator's states are in it.

## Session 13j: closure, first fuzzing (scripts in /home/claude/w/clos: fz.py, canon.py, d11.py)
- Raw TM from small nests P(raw r, [1,odd..]) (r=6,12), 200k-3M steps, phase detection at local patterns.
- Y -> Dp -> X are one-step aliases (F0 then D0): Yg L ds (0 R) -1-> Dpw L ds (0 1 R); Dpw L ds (0 R) -1-> Xw L ds (1 0 R); y0_left = 1 + dp_left = 2 + x_left.
  So the canonical sweep starts are the FIRST of such a chain.
- Right-region grammar at canonical starts (W = 0 0 (10)^n, n>=1):
  X: (10)^m W* ; Dp: 0 (10)^n W* ; Y: 0 0 (10)^n W* or 0 1 0 W* ; P/Q: blank.
  ~97% of canonical Y states fit; the rest carry a defect word `0 0 1 0 1 1 0 (10)^k` (a word with one 0 missing,
  written by the y_left turnaround's "0 1 1 0") which is absorbed again a sweep or two later.
- Gaps to handle for a total macro step: defect words; word n=1 mod 3 directly before blank (w1 needs `0 0 1` after);
  leftmost block 1^(6j+6) with first digit odd but != 1 (need invariant that it doesn't occur).
- Alternative route noted: TM/CTL.lean accepts arbitrary NFAs (not just windows); window CTL can't see 1^(3d+2) mod 3,
  but a hand-built NFA pair from this grammar might give a decide-checkable closed language.

## Session 13k: closure, macro step + invariant hunt (closure/ dir holds the scripts)
- closure/macro.py: macro step on states (kind, r, ds, T) with kind in C (core start: D on 0 left of T), PC (post-core),
  Aw, Dp, Yg, Xw, P, Q; every branch is one of the proved lemmas. val.py/fuzz2.py check each step against raw TM.
  180k macro steps from random P starts, 9k TM-checked: 0 mismatches.
- NEW Lean (kernel): nest_start_any (NestRules2.lean, symtm): `(111111)^j 111111 D> 0 0 0 1 R -> 111 (011011)^j 0110111 0 F> R`,
  the head never reads R. lend_nest_any (LeftEnd2.lean): all-odd (or no) digits + block 1^(6j+6) -> nest, any first digit,
  needs only modR ks T = 0 0 1 R. Also nest_start_k / lend_nest_k (subsumed).
- Reachable right-region grammar from random starts (tokpat.py): with Wm = 00(10)^(3k+2), F = 00(10)^(3k+1),
  X = 0010110(10)^(3k): C/PC T in ((X|F) Wm*)* (F|Wm+); Yg R in 0 t1 Wm* TC | 0; Xw R in t1 Wm* TC; Dp/Aw/Q/P blank.
- But hunt.py from P(3,[1,1,1,1,1]) reaches `F F`-type tails and then Aw with T = "010" (outer right-end debris),
  where the TM does other things (Y/P/Q via different short paths). Unknown whether reachable from blank.
  Next: either add right-end rules for these tails, or restrict to an invariant proven from blank (outer T always "0010").

## Session 13l: a concrete halting mechanism, IF reachable (important)
- Over-approx right-region system (otsys.py: nests allowed at any C, turnarounds by raw TM) finds a HALT:
  C(raw 6, [1], T = "0011" + "0101010001") halts after 161 TM steps (checked by direct simulation).
- Chain that produces a T starting "0011": nest at a C whose T starts with X = 0010110.. AND whose digits are a single
  odd digit (ks = [k], so no Wm between) with block 1^(6j+6):
  nest -> Yg R = 010 t0 X.. -> y_left -> T = X X.. -> x_inword -> Xw R = 10 t0 X.. -> C T = F X.. -> pc_w1 consumes
  F and `001` of X -> Yg R = 0110.. -> y_left_gen -> T = 0010111 0.. -> x_inword -> Xw R = 110.. -> C T = 00110..
  Then a nest (or other paths) from such a C can reach F reading 1.
- Second debris family: `F F F` tails (end of a nested run's passed region, C T = F F at a nest) -> Aw T = "010" (gap).
- From 1.8M macro steps of random P starts, Y-with-011 never occurred; Aw-010 gaps 9 times (from small P(3,[1,1,1,1,1])).
- Real trajectory from step 2340 (real.py): first nest at ~20k macro steps, no gap through 40k macro steps.
- So the proof hinges on: never a nest from (single odd digit, T starts with X) nor C T = F F with a nest, at ANY depth.
  These are counter-level coincidence conditions -> check with the tower-level simulator (rlproc) at every nest start.

## Session 13m: halting family pinned down; first regular-invariant (CTL) attempt
- README already notes: the machine halts iff a right-moving head meets `0 0 1 1`. Our chain is exactly how `0011` can form.
- Halting family (chain3.py, TM): Yg(r=6 or 12, ds=[0,1] or [0,1,1], R = "0110"+anything) halts in 161..319 steps.
  Yg(…, ds=[2,1], same R) does not. So: Y phase with R starting 011 AND digits [0,1^m] at block r = 0 mod 6
  (raw_zero turns [0,1..] into all-1s at r+6, which nests with the 0011 front).
- R = 011.. needs a stop at an F word directly followed by the defect X (F X adjacency), which needs a nest at a
  single-odd-digit counter whose T starts with X (right after a Y turnaround).
- Searches, all no halt: enumc.py (single-digit nests with X front, j<5,k<4, 3M TM steps each); natural.py
  (364 realistic all-odd starts x 3000 macro steps, full-fidelity with TM fallback); hsearch.py (random grammar states).
  Debris in realistic runs (fbcat.py): only Aw with a half-word front ("0(10)^n ...", "010") and PC T="101" near the
  outer right end; all resolve.
- Passed region at C states in realistic runs is always in (0 | 10 | 0010110)* (tokcheck.py, 600k states; trailing 0
  stripping aside). `0011` can't occur inside that language; it only appears when a stop cuts an X word.
- sctl/: CTL explorer with exact K-windows + structured tail automata (left: digits (1^(3d+2) 0)* (111)+ blank;
  right: (0|10|0010110)* blank), pushes by language inclusion. K=8: closed except tail-push failures, 0 halts;
  K=12 blows past 2M abstract configs; K=16 finds an (over-approximate) halt. Window approach explodes; tails need
  to carry more structure (phase/turnaround context) instead of bigger windows.

## Session 13n: CTL parked; the halting family reduces to one parity-type conjecture
- sctl run4/run5: tail grammars with push-suffix states (left: blocks in progress mod 3; right: token suffixes).
  K=8: 192k abstract configs, 0 halts, but some pushes still fail (over-approximation; real tapes never do it,
  datacheck.py: 1.5M sampled real configs all fit the residual-aware tail grammars). Widening failed pushes to a
  universal tail gives spurious halts. Parked.
- neststat.py: 375 nests in natural runs (all-odd starts, r=6..30): front of T at the nest is always F ("0010..")
  or a Wm word, never the defect X. xfront.py: 11k C states with X front, digits never all odd.
- The only halting route found needs a nest with X in front, i.e. a left-end wrap (all digits odd) right after a
  Y turnaround. CONJECTURE W: wraps never happen on a Y-phase sweep start.
  Mechanism to look at: inner phases alternate Y,X,Y,X while eating tok words; the wrap time is a counter-value
  event, so W should be a parity statement about the number of sweeps to a wrap (Phi / proof_T.md territory),
  corrected for words of size 3k+2 with k>0 (they change the phase pattern).

## Session 13o: toward W
- parity.py: no simple feature (len, sum, r, cell count mod 2/3) separates post-Y (X-front) from post-X (F-front) states.
- wrapT.py: 1,585 wraps in natural runs; ALL have T starting with F="0010" (post-X turnaround); 196 of them have more
  passed region left (r%6=0 ones nest with F-front).
- prewrap.py: the pre-wrap digit pattern odd* [odd,0] 1* appears at X-front states (411) and at F-front states only
  when T is exhausted ("0010" alone, 245). So wraps land right after X turnarounds.
- dist.py: X-front states have an odd number of sweeps to the next wrap 2583 times, even 112 times -> strong but not
  exact; exceptions must come from non-alternating stretches (Dp turnarounds, words 3k+2 with k>0, outer phases).
  Next: split by what lies between the state and the wrap; find the exact phase/parity invariant.

## Session 13p: W reduces to alternation + the 2^m - 1 law
- dist2.py: inside a nested run the turnaround fronts strictly alternate x,(f|w),x,(f|w),... (x = post-Y, defect in
  front; f/w = post-X or post-Dp/y0). Exceptions only across the end of the passed region.
- dist3.py (inside nests, passed region remaining): nest start -> first wrap: ALWAYS an odd number of sweeps (372/372);
  wrap -> next wrap: ALWAYS even (372/372). Mismatches only for wraps at the exhausted end ('end'), harmless.
  Since the nest start is an x state, wraps land on odd offsets = non-x states => W (no wrap right after a Y turn).
- pure.py: pure counter (no fuel): sweeps from 0^(2j+1) to all-odd = 2^(j+1) - 1; from any post-carry state
  (carry3/carry9) = 2^m - 1. Odd always => wrap->next wrap = 1 + (2^m - 1) = even. Same law as precondition (P1)
  of Lemma Level (T(Q)+1 = 2^alpha) in proof_partial.md.
- To prove W: (A) phase alternation inside a nest from the word structure of the passed region
  (010 t0 Wm* T_parent), (B) the 2^m - 1 law with fuel appends (walkD adds [1] 0^(2k) per passed 2k+1) -- data says
  parity survives the appends; T closed form / Phi should give it.

## Session 13q: the parity invariant (empirical, exact)
- phi.py: Phi from proof_T.md (Phi = exact number of pure-counter sweeps to all-odd; drops by 1 per sweep).
- phase_phi.py: at every C state inside a nest (passed region left), defect-in-front (post-Y) => Phi(digits) odd:
  2133/2133. Non-defect fronts: Phi even 2160, odd 207 (all W2 = post-y0 fronts).
  Since Phi = 0 exactly at a wrap, a wrap can never sit after a Y turnaround => W => the 0011 route is unreachable.
- trans_phi.py: transitions between consecutive sweep starts (front, Phi mod 2, path):
    X1 -PC>Xw-> F0 (2417), X1 -PC>Xw-> W2 0 (132)     [x_inword: no fuel appended, Phi-1]
    F0 -PC>Yg-> X1 (2265), W2 0 -PC>Yg-> X1 (60)      [pc_w1: Phi-1, appends 0^(2j) only if word size 3j+1>1]
    F0/W2 0 -Yg(nest)-> X1 (54)                        [Phi(0^(2j+1)) = 2^(j+1)-1, odd]
    W2/F with Phi odd only ever go to F/W2 (via Aw/Dp/Q-P paths), never to X.
  Every entry into X has Phi odd. What's left to PROVE: a sweep from a state with Phi odd never ends in a Y
  turnaround (y_left), i.e. the word structure of the passed region is phase-locked to the counter's Phi parity.

## session 13r: phase lock reduced to two T-structure facts
- Lemma P (proved): Phi odd <=> last non-1 digit is 0. Sub-lemma Phi_Z odd, Phi_W even.
- Every Y turnaround appends a 0 except the bare route (walker faces 0010001); 5518/5518 tails 0 1^t.
- S1: X only at index 0 of T, consumed by the next sweep via Xw (0 of ~2.2M states violate).
- S2: bare route only as PC right after the post-Xw C (13082/13082).
- With L5 (core = Phi-1, 558256/558256) this gives W by induction. See closure/proof_W.md.
- Remaining: prove S1/S2 from a T grammar (same as the closure step), then Lean.

## session 13s: S1 proved
- Invariant: T has no "11" except a front X at C/PC (from Yg). All junction prefixes end in 0; Xw needs "11" at index 4 so only from X-front. Gives S1. (t11.py: 0 violations.)
- S2: W1-followed-by-full-word exists deep in T (behind W2 runs), but the walker always stops at the front F_0. Needs T token grammar = closure step.

## session 13t: S2 reduced to G1/G2
- gram.py: C-state token shapes; walker only crosses a front W_{3q+2}.
- G1: Aw faces blank or half-word only (540/540). G2: Dp T blank or starts 010 (345838/345838).
- G1+G2 => S2 => (with S1, Lemma P, L5) W. Fallback debris = Aw facing half-words (106 raw fallbacks).

## session 13u: token-level abstract closure (tok/absT.py, absT2.py)
- Real bigrams (bigram.py): interior tokens only W1,W2,Wc1,Wc2; H only right after a front W2; Wc0 only at front.
- absT: token abstraction (sizes 0,1,2,c0,c1,c2), nondeterministic nest anywhere -> every bigram, useless.
- absT2: + digit flag o/e/z (Phi odd / even nonzero / even maybe zero), nest only at z. Still spurious:
  trace.py finds nest -> X0 W2 W1, then nests every other sweep (z after every o), which reaches Aw z facing W1 and an X-front nest.
  Real runs can't do that: after a nest Phi = 2^(j+1)-1 and r=3, so the next nest needs many sweeps and r = 0 mod 6.
- Next: add r mod 6 and a coarse Phi size (1 / >1) or the Phi-countdown, so that nest spacing is respected.

## session 13v: grammar facts F1-F5 (proof_W.md)
- Interior words are frozen; wraps only at F-fronts (Dp/Y-with-zeros/nest fronts have Phi odd); interior tokens never size 0 mod 3.
- S2 needs only G1; G1 reduces to: size-0 front, then W_{=1}, then full word never happens (data: always W1 END, 128/128).
- Conjectured interior grammar I = ((W2|Wc2)* (W1|Wc1))* END.

## session 13w: half-word debris rule
- Rule D: Aw(ds) facing 0 (10)^(3q+2) 0 0 (10)^m R  ->  C(ds++[1]++0^(2q), 0 0 (10)^(m+1) R).
  TM-checked 1000/1000 (dcheck.py); Lean: HalfRules.lean (aw_half2, symtm, 8q+14 steps) + HalfEnd.lean (aw_half2_enc on Aw/enc). ALL CHECKED.
- Added to macro.py. Fallbacks: 106 -> 4 per 1.32M macro steps.
- Remaining 4: Aw facing 0(10)^h then blank with h = 1 mod 3 (H1 END), which lands in a non-standard
  "C" with T=101 (tm_to_C picks a D-on-0 inside the digits); then PC T=101. Tape-end edge case, needs its own rule.
- Aw facing H_{0|1 mod 3} followed by a full word never happens in data; behaves like a longer walk (probe in session log).

## session 13x: zero fallbacks
- aw_h1_end: Aw(ds) facing 0 1 0 + blank -> C(ds, 00(10)^4) in 24 steps (EdgeRules.lean, HalfEnd.aw_h1_end_enc).
- pc_f_end: walker (PC, or Aw with S=ds++[1]) facing 00(10)^(3q+1) + blank -> C(S++0^(2q), 0010) in 8q+12 (EdgeRules2.lean, HalfEnd.pc_f_end_enc).
- All kernel ALL CHECKED. macro.py now has 0 raw-TM fallbacks over 1.32M macro steps; val2.py TM-checks 24,192 macro steps (all Aw and PC->C ones) with 0 mismatches.

## session 13y: tape grammar G pinned down; abstract closure not yet
- gI2.py (complete rules, 0 fallbacks): every C state's T is one of
    X_j . I  |  W_{=1} . I  |  W_{=2} . E  |  W_{=2} . H_p . I  |  W_{=0} . (W1 E | W_{=2} I)
  with I = ((W_{=2})* W_{=1})* E (class letters). 427k/427k C states.
- gcheck2/3.py: abstract closure with tails A/B and digits as o/e/z, then exact Phi up to 9.
  Still spurious: the tail after a nest gets folded into "any I", allowing W_{c1} W_{c1} W_{c1}... right
  after a nest, and with Phi only bounded below (>=3 after zero-appends) the countdown reaches 0 at a
  size-0 front -> nest at a non-F front. Real tail after a nest is X_j (W_{=2})* oldF oldI (a stack).
- Next: keep the nest stack structure in the abstraction ((W_{=2})* as a starred token, old front kept), and
  tie Phi lower bounds to the stack (Phi after a nest = 2^(j+1)-1 with j = number of digits ...).

## session 13z: stack abstraction (gcheck4) still spurious; Phi lower bounds are the missing piece
- gcheck4: nest pushes X_j R oldfront...; 10,668 abstract states, still violations: all from Phi being allowed small
  right after zero-appending Y's (abstraction only knows Phi >= 3 odd).
- phimin.py (real runs): min Phi at C by front: W0 fronts >= 10, X_2/X_5 fronts >= 11, W2 >= 1, X_0 >= 1, F fronts 0.
  So the real reason size-0 fronts never wrap is that Phi is large there. Need a lemma: the Y that creates X_{=2}
  (Y onto a buried old front W_{=1, >=4}) always leaves Phi >= 2 (data: >= 11).

## session 14a: Phi lower bound hunt, first data
- X_{=2} fronts only arise from a bare Y at front W1 whose 2nd token is a buried old front W_{>=4, =1}
  (xjump.py: 13 cases; Phi 12..26 before).
- popd.py: dangerous config (C, front W1, 2nd token W_{=1,>=4}) hit only 24 times in 720 runs x 4000 macro steps,
  Phi in {12,14,26}, all r=3. Inner nest levels rarely finish, so data is thin.
- Plan: "frame theory": one nest level = push (X_j R F_old), inner counter on [0]^(2j+1), sub-frames recursively;
  compute digits/Phi at the pop (when the front reaches F_old) as a function of (j, ks). Then Phi >= 2 at pop.

## session 14b: frames; grammar + parity is not inductive
- frame.py: one nest level from C(6j+6, odds(ks), F_old...) run until the front reaches F_old. Pop digits depend only on (j, ks),
  not on F_old; Phi at pop takes values like 0, 2, 6, 12, 14, 30, 54, ... (Phi=2 occurs, e.g. j=0 ks=(0,0) -> [0,2,1]).
- Phi=2 at a pop with front W1 and a big F_old gives a size-0 front with Phi=0, but r=3 there, so the wrap is the r==3
  left-end case (no nest, tape unchanged): harmless. So the needed fact is about r mod 6 at size-0 fronts, not Phi alone.
- frame3/crafted2: 270 crafted grammar-valid wrap states (F front, I tail, any j<3, ks in {0,1,2}^<=3) -> 239 leave the
  grammar and 117 hit new raw-TM fallbacks (Aw facing H_{=0}), none halt within 5000 macro steps.
  => the invariant must tie (r, digits) to the tape; the real machine never produces most of these crafted wraps.
- Next: tabulate real wraps (r, digits, tape tail) to find the correlation (e.g. r and len(digits) vs nest depth / tail).

## session 14c: real wraps tabulated (wraps.py)
- Outer wraps (T = W1 E only): r = 6..30, arbitrary-looking digits, many digits (up to 450+).
- Inner wraps (T has >1 token):
  * nests: ONLY r in {18, 24} with all digits = 1 (ks all 0), fronts W1/W4/W7, tails like W5 W1, W1, W2.. — very rigid.
  * r=3 wraps (left-end bump, harmless): ks start with small values then all zeros.
  * r=9+ wraps: empty digit list (ks = ()), various fronts incl. W10/W4/W7.
- So inner nests are a tiny rigid family; the invariant should say: inner wrap with r = 0 mod 6 => digits = 1^n and
  r in {18,24} (or a formula), at F-fronts. Next: derive where r grows from 3 to 18/24 inside a frame.

## session 14d: how r moves (rtrace.py, run from P(18,[1]*5))
- r only changes at left-end events: single-element pre (leftmost digit is the rightmost non-odd): r+3 (even>=2) / r+6 (0);
  and at wraps: r=3 -> stays 3 (bump), r odd multiple of 3 >=9 -> 3, r = 0 mod 6 >= 6 -> nest, r := 3.
- Typical outer life: nest (r:=3) -> inner level runs (its wraps are r=3 bumps) -> tape back to base -> outer counter
  carries into the leftmost digit occasionally: r 3 -> 9 -> 15 -> 18 -> wrap at 18 = nest. Nest digits can be huge
  (1476 digits at it=8861), giving a passed region of ~1000+ tokens.
- So "nest" needs r = 0 mod 6, which needs several leftmost-carry events since the last reset; inside a level the
  leftmost carries are rare, which is why inner nests only show up as r in {18,24} with digits 1^n.
- Invariant candidate: (r, leftmost structure of digits) as a small automaton, coupled with the frame stack.

## session 14e: all-ones frames (frame1s.py)
- Frame C(18, 1^n, F_old W1|W4 then base): pop at macro step 6n (+3 for W4), Phi at pop counts down 5,4,3,2,1,0 for n=1..3,
  then 15,14,...,0 for n=4..11 (pairs per n alternate F_old W1 / W4). r at pop climbs 3,3,..,9,15,18,24 for large n.
- n=11, F_old=W4: at the pop Phi=0 and r=24 -> nest at front W3 (size 0 mod 3) => grammar G violated (bad2.py: 23 violating
  C states in 30k macro steps, no raw fallbacks, no halt). Real runs only showed inner nests (18,1^5),(18,1^6),(24,1^11) at
  fronts W1/W4/W7, so (18,1^11,W4) may be unreachable -- or G is too narrow.
- Open fork: prove (18,1^11 at W4 front) unreachable, or widen G to include post-Z-nest shapes (and recheck W there).

## session 14f: where inner nests come from (innerorigin.py, gmap.py)
- Every observed inner nest comes a fixed number of macro steps after an outer nest: r=12 nest -> (18, 1^5) 34 steps later;
  r=6 -> (18, 1^6) 40 later; r=18 (12 digits, values 1/3) -> (24, 1^11) 70 later. Needs a long enough tail R behind the X
  (with only the base W1 the level pops first and no inner nest happens).
- gmap: from C(6j+6, 1^n, base): j=0 -> (18,1^6) at step 39, j=1 -> (18,1^5) at step 33, for n=8,20,40 (independent of n).
  j=2 with all-ones outer digits did not nest within the time budget (>~100k macro steps?) -- differs from the real r=18 case
  whose outer digits had 3s. So the map depends on the outer digits beyond j; needs a finer parameterization.
- The bad frame (18,1^11 at W4) would need an inner nest with r=18 and 11 ones; the only r=18 inner nests seen have 5 or 6 ones.

## session 14g: inner nest law for j=0,1 (gmap3.py)
- After a nest with j (r=6j+6) and outer ks = [k0] + 0^L + [k] + ...  (i.e. X then a run of L words W2, then W_{3k+2}):
  j=0: inner nest (r=18, digits 1^6) at macro step 39 iff L >= 5; front = W1 if L > 5, F_{3k+1} (W4 for k=1) if L = 5.
  j=1: inner nest (18, 1^5) at step 33 iff L >= 4; front W1 if L > 4, F_{3k+1} if L = 4.
  j>=2: no inner nest within 3000 macro steps for these prefixes (real data had one (24,1^11) from an r=18 nest with 3s in ks).
  Any nonzero in ks[1..3] kills the quick inner nest for j=0 (gmap2.out).
- So the inner nests (18,1^5|1^6) are nests with j=2 whose own tail is X_0 W2^4|W2^5 F_{3k+1}...: their sub-levels are j=2 frames
  with short runs; need the j=2 law next (incl. the (24,1^11) case).

## session 14h: the quick inner-nest law (gmap4.py)
After a nest with parameter j (r = 6j+6), with X followed by a run of L words W2 then W_{3k+2}:
  quick inner nest fires iff L >= n_j - 1, at macro step 6 n_j + 3, with r' and digits 1^{n_j}:
     j=0: n=6,  r'=18      j=1: n=5,  r'=18      j=2: n=11, r'=24      j=3: n=23, r'=30
  i.e. n_j = 3*2^j - 1 for j>=1 (n_0 = 6), r' = 6j+12 for j>=1. Front = W1 if L > n-1, F_{3k+1} if L = n-1.
Consequence: the inner nest is itself a nest with j' = r'/6 - 1 and a run of exactly n_j - 1 W2's, which is below its own
threshold n_{j'} - 1 (e.g. j=1 -> j'=2: run 4 < 10; j=2 -> j'=3: run 10 < 22; j=0 -> j'=2: run 5 < 10). So quick nests never chain.
Open: levels below threshold run long (gmap5: no answer within 150k macro steps in 10 min); need to know whether they can
nest before popping (and with which (r, digits, front)). This is where the bad frame (18, 1^11, W4) would have to come from.

## session 14i: levels end without nesting, except the quick nest
- popnest.py: level with run L below threshold ends ("pops" back to the base) at macro step 6L+9, no nest; at/above
  threshold the quick nest fires at 6n_j+3. 6 macro steps per W2 word.
- popnest2/3: 400 + 300 random levels (j<4, up to 30 words with values 0..3), run to the end of the level: every level ends;
  the ONLY nests inside a level are the quick ones ((18,1^5) for j=1, (18,1^6) for j=0), at F-fronts W1.
  No nest after an inner level returns, none at non-F fronts.
- Empirical theorem: inside a level the only nest is the quick nest at the start. => nests only at F-fronts => grammar G
  holds => S2 => W. To prove: the level dynamics (run consumption 6 steps/word, digits from 0^(2j+1)) as a closed form.

## session 14j: the level = pure counter during the run; quick-nest law verified j<=7
- Trace (j=1): while the front walks the W2 run, each W2 word costs exactly 2 sweeps (X-front sweep -> Xw, F_0-front sweep
  -> bare Y), with NO digit appends: the digits just follow the pure counter with left end, from (r=3, 0^(2j+1)).
  Wraps on the way are r=3 bumps or odd-r resets; r climbs via leftmost carries.
- Quick-nest law holds for j=0..7: nest at macro step 6n_j+3 with r=6j+12, digits 1^{n_j}, n_j=3*2^j-1 (n_0=6).
- So the law is a statement about the pure counter with left end from (3, 0^(2j+1)): its first r=0 mod 6 wrap is at
  sweep ~2n_j+1 with digits 1^{n_j}. Likely the same as the earlier "affine law"/closed form (check older notes).
- Remaining: (a) prove that pure-counter law for all j; (b) show that once the run ends (a W_{3k+2}, k>=1, or the old front),
  the level never nests before it ends (zero-append makes Phi big / r resets) -- empirically true in 700 levels.

## session 14k: CORRECTION
- "Only the quick nest inside a level" (14i) is NOT true in general: session 5's counterexample (top-level nest at r=12 on
  1111 3 [1]^70 -> depth-1 overflows with |D|=69, depth-2 overflows after 5 words -> depth 3; cx.py) is exactly a
  non-quick nest inside a level. The 700 random levels just never had long runs after an early 3.
- So the grammar/W chain (W <= S2 <= G1 <= "nests only at F-fronts") cannot be closed by a local invariant; it needs the
  session-5 "revised target lemma": for REACHABLE top-level lists, each depth-1 run exhausts its frame before overflowing.
  Reachable lists are tower-scale (session 5b/6/7), so this needs the symbolic shape theory.
- What this round added on top: complete macro rule set (0 fallbacks, Lean), Lemma P (parity), S1 proof, the exact
  quick-nest law n_j = 3*2^j-1 (verified j<=7, = session 4's pure-case law), and the 5-shape tape grammar.

## session 14l: back to the global picture (re-read sessions 5-13)
- The proof shape from session 12 stands: ladder grammar "small head . [odd][1]^(tower_k) ..." ; one round (C9 r=9 -> count ->
  N r=18 -> nest+count -> C9 r=9) adds one tower level; only the LAST fuel stretch of each nest is tight (margin ~1 bit).
- With proof_T (Phi automaton, proved) the inner overflow time T is affine in 2^n per [1]^n block. Plan for the margin lemma:
  at the last stretch the inner counter is P [1]^m [2] (session 12) so T = (T(P[2]) + 2)*2^m - 2; the budget is c*2^m + d where
  the top level built that block from [1]^m. Both sides are affine in 2^m with coefficients depending only on the head
  => the margin becomes a finite comparison per head shape.
- Remaining non-local assumption: the head (first ~6 tokens) stays in a finite set across rounds (it churns; session 11/12).
- The local results of sessions 13x-14k (complete Lean rule set, Lemma P, S1, grammar, quick-nest law) are the "inside a level" part.

## session 14m: margin lemma setup
- Proved (proof_T.md corollary): T(P 1^m 2) = (T(P 2)+2) 2^m - 2 directly from the automaton (each 1 in state W is v->2v+2).
- Budget side: the last block was built by the top counter via law B-type steps: y 1^n 0^(2e) 1^b -> ... 1^(2^(n+e) - 1 + b),
  so W = 2^(n+e) - 1 + b. Margin T > 2W reduces to T(P 2) + 2 > 2^(n+e-m+1) (+ lower-order terms), where m (inner block)
  and n (top block) both come from the same top-level block (m = n - delta). Need exact delta, e, and T(P2) as functions of the head.
- Next experiment: small-start cycles (cyc3) give exact (P, m, n, e, b, T(P2), W) samples; look for an exact identity for T - 2W.

## session 14n: shape of the margin comparison
- cyc3 small-start data shows block growth N_{k+1} = c_k * 2^(N_k + delta) - small, e.g. 148259359*2^(58265751) - 2,
  then 397919841*2^(148259359*2^58265751 + 58265753) - ... . c_k is a head-dependent constant.
- By the same doubling law applied to the TOP counter, c_k should be T_top(H.2)+2 for the top list's head H (to check).
- Inner side: T_inner = (T(P.2)+2) 2^m - 2, where P is the inner counter's state = re-encoding of the same head
  (2 steps per 1-word, [0]^(2k) appended per digit 2k+1).
- So the margin lemma becomes: Phi_W(P) + 2 > 2 (Phi_W_top(H) + 2) 2^(N+delta-m)  -- a comparison of the automaton on a
  list vs on its re-encoding. Next: get exact (H, P, m, N, delta) at real last stretches and test this identity.
