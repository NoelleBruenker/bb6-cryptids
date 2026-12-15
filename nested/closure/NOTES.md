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

## Session 14o: margin bookkeeping, and depth-2 overflow on synthetic starts (`marg4.py`, `marg5.py`, `ma1-5.py` in closure/)
- marg5.py logs every top count (PURE) and every depth-1 fuel stretch (XRUN, c >= 20) with exact T = top_pure time of the inner list.
  Every XRUN that stays depth 1 spends exactly u = 2c.
- **Exact block law:** the block a top count appends is B = Φ(R minus its trailing 0), R = the count's input list. E.g. 1_2_2_2 cycle 2:
  R = P·1^m·2·0, m = 58265749, Φ(P·2)+2 = 593037436 = 4·148259359, so B = 148259359·2^(m+2) − 2 by the doubling corollary. Exact match.
- **Inner side:** the next stretch's inner list is P_in·1^(m+1)·2, so T = (Φ(P_in·2)+2)·2^(m+1) − 2 (4049648680·2^(m+1) − 2, exact).
  So each last-stretch margin is a comparison of Φ of two finite heads, with a structural exponent offset.
- **Margin table, log2(T/2c), 6 synthetic starts go(12,[9][5][1]^a[5][1]^b[5][1]^c[3][1]^d):**
  round 1 slots: 2.72 / 4.20 / 2.77; round 2: 5.5 / 5.1 / 0.65; round 3: 9.6 / 7.27 / 3.83 / 0.61 (starts 1222, 1232, 1324).
  Starts 2113 and 2222: round 3 = 8.79 / 6.44 / 3.00 / **−0.27**. The inner list finishes inside the budget, so there is a depth-2
  overflow (thousands of r=24 inner events; the cycle times out). Start 3221 (r=33/42 regime) has 0.13 in round 2 and 0.84 in round 3.
- **Uniform shift:** within a round, the 2113/2222 margins sit ~0.83 bits below the 1222 ones in *every* slot, so one head-dependent
  factor (the inner list's left part) shifts the whole round. Last-stretch margin = universal slot constant + log2(head factor ratio).
- Consistent with 13e/13f: the real run's last-stretch margins are 0.64 / 0.66 / 0.62 bits (ratios 1.56 / 1.58 / 1.54), with no
  universal inequality behind them. Plausible starts of the same shape do overflow. **So any proof must track the real head exactly
  (head churn). There is no automaton inequality valid for all heads.**

## Session 14p: head churn is not finite-state in any usable sense (`hc1-3.py`, `gdeep.py` in closure/)
- hc1: a single top count's output head (the front tokens before the first big block) does NOT depend on the big block sizes
  (m+0..+11, +16..+128 all give the identical head 1^2 9 3^2 1^2 3 1^5 3^2 1 5).
- hc2/hc3: a whole round's head DOES. Perturbing the second-to-last block m by 1, 2, 3 or 2^j (j up to 25) changes the next head
  and even the next r (18 -> 12/24/36/48/54). There is no "m mod 2^k" cutoff. In the true system m is itself Φ of an earlier head,
  so the per-round state is roughly a ~30-digit head plus the ~30-bit tower coefficients (148259359, 397919841, ...): finite but
  astronomically large, and it looks chaotic. Eventual periodicity isn't checkable, and with a ~0.6-bit margin that has ~0.4-bit
  noise (synthetic starts went to −0.27), depth-1-only may even fail later in the real run.
- **Consequence: the margin route (prove depth 1 forever) is very likely a dead end.** Better target: a depth-agnostic invariant
  (tape grammar G + the W parity induction), which needs no margins.
- gdeep.py: a small deep-nesting start ('P',12,[1,1,1,1,3]+[1]^70), 40k macro steps, nests up to r=18, no stuck step.
  One C state breaks the G1 sub-claim from proof_W ("a size-0 front followed by W1 then a full word never occurs"):
  T = W3 W1 W2^6 W1 at r=3. The next steps are harmless (Dp -> W2 front -> Aw walks across the W2s and stops at W1 END),
  so G1 has to be restated rather than proved as written.

## Session 14q: depth-agnostic route, grammar at depth >= 2 (`gdeep3/4/5.py` in closure/)
Target now: no "stay at depth 1" claim. Invariant = tape grammar + the W parity induction, valid at any nest depth.
- gdeep3 (16 random deep-nesting P starts x 20k macro steps, 106,661 C states): 0 violations of the exact grammar
  G = X·I | W1·I | W2·E | W2·H·I | W0·(W1 E | W2 I), I = ((W2)* W1)* E (sizes mod 3).
- gdeep4 (40 more starts, 200k C states, up to 3 nest levels seen as W1 blocks): 0 G violations, and 0 W violations
  (every X-front C state has Φ odd, i.e. the digits end in 0 1^t).
- gdeep5 (session-5 family [1]^a d [1]^b, r in 6/12/18, a<=8, d in 3/5/7, 432 starts x 3k steps): only a=4, d=3, b>=65 at r=12
  leaves G, always at macro step 673/676:
    W0 W1 W2^k W1 E  (a W0 front directly on a level-end W1), then Dp merges them into a W2 front: W2 W2^k W1 E.
  The walker then crosses every W2 and stops at the base W1 END (aw end rule). Harmless here, and still no W violation.
- What G must become: allow W0·I and W2·(W2)* W1 E (fronts that merge down to the base). The dangerous version would be the
  same merge with >=2 levels left below. Then the walker (Aw) faces a level-end W1 followed by a full word: the "bare route from Aw",
  which Lemma Y/S2 currently exclude. Note that crossing any word of size 3k+2 with k >= 1 appends [0]^(2k) 1, so the
  digits end in 0 1^t and Φ is odd (safe). Only a walk across size-2 words only keeps the old parity. So even that case reduces to a
  parity fact, not a margin.
- Next: (1) a targeted search for a W0 front on a level-end W1 with >= 2 levels below (start from gdeep5 family, more steps,
  more a/d), (2) restate G1/S2 to "bare route from Aw only after crossing a size>=5 word", and check it on data.

## Session 14r: W without the grammar; the one dangerous shape (`wcheck.py`, `danger.py` in closure/)
- wcheck.py on 1,245 crafted starts (the 14b crafted2 grid, which mostly LEAVES grammar G; the 14e bad frames; the session-5
  [1]^a d [1]^b family): 52,537 X-front C states, **0 W violations, 0 halts**. All 49,109 bare-route turnarounds are
  PC right after an Xw-made F_0 front, with Φ odd. So W/S2 hold even where G fails, and G is stronger than needed.
- Producer check, by reading macro.py: a C front "W1 followed by a full word" (bare route straight from PC) can only be made by Xw (k=0).
  P gives W1+blank. Dp gives '0010'+T[1:] = a merged W_{n+1} (n>=1), or W1+blank, or W1+half word. Yg gives a front of size >=2 or X.
  The Aw end rules give W3 / W_{>=2} / W1+blank. So S2 can only fail through the **Aw bare route**: a walker that crossed front words of
  size = 2 mod 3 and then faces an interior level-end W1 with more tape behind it.
- Parity of the Aw bare route: crossing a word of size 3k+2 with k>=1 appends [0]^(2k) 1, so Φ is odd (safe). Only crossings of words
  of size exactly 2 keep the PC parity.
- danger.py: crafted T = W3 W1 W2^a W1 (levels...) W1. Then Dp merges W3+W1 into a size-2 front, Aw crosses the size-2 words and
  bare-routes at the next level-end with Φ EVEN. That happened 357 times and gave 450 W violations, but no halt within 6k macro steps.
  So the danger is real at the W level.
- **The whole remaining gap is now one structural lemma:** a size-0 front (W3 from Xw on X_2, i.e. a Y that hit a level-end
  F-word W_{3k+1}, k>=1) is never directly followed by another level-end F-word that still has tape behind it.
  Equivalently: no two adjacent level-end words in T except at the bottom. Adjacent level-ends need a level whose pushed
  W2 run was empty, i.e. a nest with <= 1 digit. That matches session 3's "link 1" (nest from X with <= 1 digit at depth >= 2).
- Next: prove "every nest that pushes a level (not the outermost) has >= 2 digits" or find where empty runs come from;
  check on data that adjacent level-ends occur only at the bottom (base W1 E).

## Session 14s: hunting the dangerous shape (`nestlog.py`, `hunt3.py`, `hunt3b.py`, `hunt4.py` in closure/)
- nestlog (150 random all-odd starts with 1-40 digits, r in 6..30, plus the 72-start session-5 family, 6k macro steps each):
  nests with live levels underneath: 49, all with >= 5 digits, at fronts W1 (38) or level-end words W4/W7/W10 (11; these are the
  "nest exactly when the frame runs out" events). <= 1-digit nests: 4, all with only the base underneath (harmless).
- hunt3b: every P start with r in {6,12,18,24} and 1-3 digits from {0,1,2,3,5,7,9,11} (2,336 starts x 1.5k steps):
  no W violation, no X-front nest, no danger shape, no halt.
- hunt4: 120 two-defect starts [1]^a d1 [1]^b d2 [1]^c (5k steps): 0 W violations, 0 halts. Danger detector hits only
  W0 W1 W1 E / W0 W1 (W2)* W1 E (base directly below), again only in the [1]^4 3 ... r=12 family at macro step 673. There are 36 more
  W0·W1·base states, all harmless.
- Mechanism (by hand, partly): adjacent level-ends above the base need a level that nests when its front is its LAST run word
  (or its level-end) AND a parent that did the same. That's two exact-exhaustion coincidences in consecutive levels.
  One exhaustion nest happens naturally (quick-nest law at L = n_j - 1; the W4/W7/W10-front nests above). Two in a row: never seen.
- So the remaining lemma is an exact-coincidence exclusion, a different kind of claim from the tower-margin inequality (14o/14p). An
  equality can in principle be ruled out by a congruence (like Lemma P rules out wraps by parity). Next: write the
  exhaustion-nest condition as an equation in the process-P picture (session 5: every level = counter from (3,[0]^(2j+1)),
  2 steps/word, appends [0]^(2k) per word 3k+2) and look for a mod-2/mod-3 obstruction to the double coincidence.

## Session 14t: double exhaustion exists; W breaks, still no halt (`dbl*.py`, `dx*.txt` in closure/)
- Process-P model (pp.run), exhaustive frames L<=12 (70k): nests only ever at phase X (W holds), exhaustion nests only quick ones.
- dbl2/3: truncating a frame at its overflow word forces an exhaustion nest. Among 3.7k children of such nests, 18 also nest exactly at
  their own frame end (**double exhaustion**). Frames: m=3 (j=1) with run W5 W2^19 / W2^20, or W8 W2^39, or 0^4 W5 W2^63, m=7 ...
- dbl5: these frames as full-model C(12, 1·digits, T) with 1-3 extra levels underneath: **parity W breaks** (12 X-fronts with even Φ,
  via Dp -> size-2 front -> Aw bare route, exactly as predicted in 14r). All 4 breaking setups are the session-5 shape
  [1]^5 3 [1]^63/64 at r=12 on top of T = W1 W2^3 W1 W2^2 W1 or W1 W1 W2^4 W1.
- Raw TM on those 4 tapes (c/tmrun, checked against the known 161-step halt): **running after 6·10^10 steps, no halt**.
- So the danger chain has at least 3 independent coincidence layers: exhaustion nest -> double exhaustion -> W break ->
  (still needed) an r = 0 mod 6 wrap at the bad X-front, plus the rest of the session-3 chain. The "no adjacent level-ends" lemma is
  false for crafted-but-plausible tapes, and W is stronger than non-halting needs.
- Verdict: no local or structural lemma closes it. Every layer is a timing coincidence, so a proof still needs reachability
  information about the actual run (back to the tower-scale trajectory). The real run (cycles 0-12) shows none of the layers:
  no depth-2 nest at all.

## Session 14u: congruence angle (`cong1.py`, `cong2.py` in closure/)
- 2-adic part, a clean structural fact: for every tower-scale stretch (6 synthetic starts, 3 rounds), T = A·2^E − 2 and 2c = A'·2^E' − 8
  (or −10), so T − 2c ≡ 6 or 8 (mod 2^min(E,E')). Hence an overflow can land within a few steps of the frame end only if
  T − 2c is literally 6 or 8, i.e. only if the leading terms are EXACTLY equal: A·2^E = A'·2^E'.
  Every near-miss short of an exact equality is ruled out (the gap is >= 2^E − 8, astronomically large).
- That remaining equality is an exact identity between two head-derived integers, odd(Φ(P_in·2)+2) = odd(top coefficient), with
  matching 2-adic shifts. Data: shifts are +1/+2/−3/−4/−5 (never 0), and the odd parts mod 3 and mod 9 vary with the start.
  No fixed residue forbids equality. The 2-adic shift comes from head valuations, which churn.
- So congruences kill all approximate coincidences at tower scale, but not the exact ones. Excluding those needs the two leading
  coefficients' ratio to never be exactly a power of 2. That's a much weaker claim than a margin (the real ratio sits at 1.54-1.58),
  but it's still a statement about the churning heads for all future rounds. Non-tower (small) levels have no 2-adic slack at all
  and would need the finite level laws (quick-nest etc.) instead.

## Session 14v: tower-scale exhaustion nests are ruled out 2-adically (`win.py`, `cong3.py` in closure/)
- **Danger window, calibrated in the symbolic model (win.py):** take a real XRUN state (inner list R, T = 766885598) with frame
  F = [[2,n],[1,1]] and vary c = n−1 so that T − 2c runs from −12 to 12:
    T − 2c >= 4 : the level ends with no nest (Q1, frame used up), safe
    T − 2c = 2  : nest at X with F = [[1,1]]  (front = level-end word: the exhaustion nest)
    T − 2c = 0  : nest at X with F = [[2,1],[1,1]] (one run word left: the adjacency-making nest)
    T − 2c < 0  : overflow mid-frame (ordinary deeper nest)
  So the dangerous events are exactly T − 2c ∈ {0, 2}.
- **2-adic fact:** for every tower-scale stretch, T − 2c ≡ 6 or 8 (mod 2^8, and by construction mod 2^min(E,E')):
  T = (Φ(P_in·2)+2)·2^M − 2 ≡ −2 (doubling law, inner list ends 1^M 2), or T ≡ 0 with 2c ≡ −6 in the deep r=24 stretches;
  c = (top block) − 4/−5, with block = Φ(..1^m 2) ≡ −2, so 2c ≡ −8/−10.
  Data: 38,822 tower-scale stretches over 6 starts (incl. ~38.8k deep r=24 stretches in the overflowing starts 2113/2222):
  residue 6 or 8 every time, never a small |T − 2c|.
- **Consequence:** at tower scale an exhaustion nest is impossible by a congruence alone. No margin is needed, and nothing about
  the head ratio (14u over-complicated this: equality of leading terms only matters for T − 2c ∈ {6,8}, which is outside the window).
- Left to make it a proof: (a) prove the residues (doubling law plus exact XRUN/F bookkeeping offsets, both mechanical);
  (b) old-block stretches (c = earlier, non-tower block sizes) have big, growing margins (2.7 -> 5.1 -> 7.3 bits...), which still
  needs an argument; (c) levels spawned by mid-frame overflows: show their stretches are tower-scale too (same 2-adic form) or
  covered by the finite quick-nest/pop laws; (d) the finite prefix of the real run is covered by exact simulation (cycles 0-12).

## OPEN IDEA (parked, 14v): what blocks the halt after a W break
- The 4 crafted tapes in closure/dx0-3.txt (session-5 shape [1]^5 3 [1]^63/64 at r=12 on extra levels) break W
  (X-fronts with even Φ) but the raw TM runs 6·10^10 steps without halting. So some later link of the session-3 halting chain
  (r = 0 mod 6 wrap at the bad X-front -> parks -> Y'0' bump -> J/L tokens -> X eats L) is failing there. If that link has a simple
  local invariant (e.g. r mod 6 at bad X-fronts, or a park-pattern parity), non-halting could skip W and the coincidence analysis.
- To do: trace those runs in the macro model past each W break and see which link fails, and why.

## Session 14w: residue case table (`cong4.py`) + CORRECTION to 14v's count
- CORRECTION: of the "38,822 tower-scale stretches" in 14v, 38,788 are one degenerate state repeated in the overflowing starts
  2113/2222 (r=24, inner list all odd, so T = 0: an immediate overflow, i.e. a mid-frame nest; the cycle then loops and times out).
  The genuine tower-scale stretches number **36**: 6 starts x 3 rounds x 2.
- They fall into exactly 2 local classes (r = 3, F = [(2,B), (1,1)] or with extra levels):
    A: inner list Q·1^M·[2]          T ≡ −2, c ≡ −4  -> T − 2c ≡ 6   (18 cases)
    B: inner list Q·1^M·[0]^2·[2]    T ≡ −2, c ≡ −5  -> T − 2c ≡ 8   (18 cases)
  T ≡ −2 in both, from the general affine law Φ(Q 1^M S) = (Φ(Q S) + c_S)·2^M − c_S with c_(2) = c_(0,0,2) = 2.
  c = (top block) − 4/−5 with the block ≡ −2. The offsets −2/−3 are words used by edge steps between the top count and the stretch (still to trace).
- The degenerate r=24 state needs its own look: is it a real rule-level cycle, or a simulator artifact?

## Session 14x: residue bookkeeping traced; simulator bug; depth-2 breaks the clean picture (`trace_c.py`, `fixrun.py`, `deep.py`)
- trace_c (start 1222, cycle 2, rule by rule): the top count leaves the block [1]^B, B ≡ −2. The nest turns each top digit 1 into one
  W2 fuel word, so the fuel count is B. The Y right before the stretch eats one word (count B−1), and XRUN takes c = count − 1 = B − 2 ≡ −4 (class A).
  Class B eats one more word (−5). The inner list at that moment ends 0^2 1^M 2 with M = previous block + 1, so T ≡ −2 mod 2^M.
  So the class-A/B residues are explained by the proved doubling law plus 1-2 words of edge bookkeeping.
- **Simulator bug (affects 14o):** in the overflowing starts 2113/2222, the "thousands of r=24 inner events" were symmac.batch returning
  XRUN with u = 0 forever (inner list already all odd), not real dynamics. Patched (return None when u == 0): fixrun.py / deep.py.
- deep.py (2113 with the patch, continuing through inner nests): round-3 last stretch overflows mid-frame (OVF, residue 6), giving a
  depth-2 nest at r=24. Inside depth 2: stretches with tower c have residues 8, 8, and then **4**, a new class, outside {6,8}.
  4 is still outside the depth-1 danger window {0,2}, but the window has only been calibrated at depth 1. Right after that the depth-2
  counter has a digit whose VALUE is a tower number (from Dp-half "+2 per word" over a tower-long run). run_budget can't handle it,
  so the simulation stops there.
- Status: the 2-adic exclusion is solid for depth-1 last stretches (classes A/B). At depth >= 2 new residue classes and new shapes
  (tower-valued digits) appear, so the case table isn't closed. Overflowing starts are synthetic; the real run has no depth-2 so far.
  Next options: (1) restrict the proof to "depth 1 forever" for the real run, where the 2-adic lemma covers exhaustion but negative
  margins (mid-frame overflow) still need excluding, which is the margin problem again; or (2) extend the simulator to tower-valued digits
  and catalogue depth-2 residue classes plus their windows.

## Session 14y: tower-valued digits; a residue-2 class shows up (`zext.py`, `deep2.py` in closure/)
- zext.py: closed-form extrapolation for long non-1 runs (mainly 0-runs from expanding a tower-valued digit). Fit
  v(h) = a + b·h + C·2^h with h = n/2 at the matching parity, digits allowed to grow linearly. Tower-safe arithmetic (no Fractions;
  /4 done as two exact halvings). Check vs the proved rlexact.rproc: 153/153 exact on runs of 40-1500. About half the shapes don't fit
  this form and fall back.
- deep2.py on start 2113 (patched batch + zext + top-count path accepting tower digits) gets further: the round-3 last stretch
  overflows mid-frame (residue 6, OVF), giving a depth-2 nest at r=24. Its stretches have residues 8, 8, 4. Depth 2 ends; next comes a top-level N at
  r=30. That nest's stretches: 140 (non-tower), 8, 8, and then **2** (full, i.e. T > 2c by a huge amount, so safe this time).
- **So residue class 2 is reachable** (in this synthetic start, after a depth-2 episode). For a residue-2 stretch, T − 2c = 2 (the
  exhaustion nest) is NOT excluded 2-adically; it needs exact equality of the leading terms, the head-coefficient question of 14u.
  So the 2-adic argument alone does not close the general case. It does close every stretch in classes 4/6/8.
- Next wall: symmac.walk can't handle a fuel token whose kind is tower-valued (a word W_{3k+2} with k a tower, from a tower digit).
- Real run: still no depth-2 episode through cycle 12, and all its last stretches are class A/B (6/8).

## Session 14z: the residue-2 class; idea 2 answered (`deep3.py`, `deep3.pkl`, `idea2.py` in closure/)
- deep3 (2113 with full stretch logging, 18 stretches): residue sequence 198 232 6 | 152 8 6 | 76 8 8 6(OVF) | 140 8 8 4 | 140 8 8 2.
  * residue 4 (stretch 13) and residue 2 (stretch 17): the inner list ends 2^2 1^H 2 0^2 1^H 2, so T ≡ −2 as usual, but c ≡ −3 resp. −2:
    the fuel holds a word of tower-valued kind D (from a tower digit), so the edge bookkeeping eats fewer words before the stretch.
  * leading terms: same leading exponent (difference 0) in both, coefficients 36879300075 vs 11109938907 (ratio 3.32) and
    88418907627 vs 11109938907 (ratio 7.96). So no tie, and T − 2c is astronomically large: safe.
  * The 2c coefficient 11109938907 is exactly the T coefficient of the depth-1 last stretch that overflowed (14o, stretch 14).
    Blocks made by one level feed the next level's budget, so tie conditions link coefficients across levels.
- So for class-2 stretches, danger needs an exact tie of two ~35-bit integers (Φ-derived coefficients, same exponent). Only classes
  4/6/8 are excluded unconditionally.
- **Idea 2 answered:** in the 4 W-breaking crafted tapes (dx0-3), every bad X-front (even Φ) has Φ ≈ 5.9·10^21 or 1.2·10^22, because a digit
  of value 129/131 sits in the list, built by Dp-half "+2 per word" over a 63-word run. The bad parity heals within 2-4 X-fronts,
  since a zero-append flips Φ odd again. A halt would need Φ to count all the way to 0 at an X-front before the next append. So a W break is
  transient: the real invariant is "W, or Φ much larger than the time until the next zero-append". That's a quantitative but plausibly
  local statement, possible future direction.

## Session 15a: self-healing parity is false for crafted tapes; X-front nests still don't halt (`heal*.py`, `xn0-10.txt` in closure/)
- heal.py (300 danger.py-style crafted tapes + the 4 dx tapes): 337 parity breaks. Φ at a break can be 0 (wrap right there), 236 breaks
  never heal within the run, and 23 wraps land on X-fronts. So "W or Φ >> time to next append" is false for crafted tapes.
- heal2: 11 crafted tapes reach an actual X-front NEST (all digits odd, r = 0 mod 6, X front). X-front nest digit lists: [5,1,1,1,1],
  [9,1,1,1], [1,3,1,1,1,1], [1,3,3,1,1], [1] (r=30), ... Exported as raw tapes xn0-10.txt.
- Raw TM (c/tmrun) on all 11: **running after 2·10^10 steps each, no halt.**
- heal3: after each X-front nest the macro model leaves its rule set exactly once (Y facing 011..., PC facing 0011.../1010...).
  The raw fallback handles it, and it produces a Yg with r != 3 (r = 6/12/18/24/30, digits like (5,1,1), (1,3,1), (1,)) and R starting
  0100/0101. The halting family needs Yg(r in {6,12}, digits EXACTLY [0,1] or [0,1,1], R = 0110...) (13m). None of these match:
  the digit lists are too long or start odd, and R has the wrong prefix.
- So after W there are still >= 2 independent layers: digit list [0,1]/[0,1,1] at the post-nest Yg, plus R = 0110. These are session 3's
  "link 1" (nest with <= 1 digit) and later links.
- Most promising next direction: **backward analysis from the halting family at the macro level**. Enumerate macro predecessors of
  Yg(6|12, [0,1]|[0,1,1], 0110...), iterate a few levels, and see whether the backward set needs something provably absent, e.g. a
  1-digit all-odd list at an X-front with a specific tape. That would be a local proof that skips W and all coincidence analysis.

## session 15b — backward analysis from halting family
- halting chain re-derived: every path to halt passes through a C state with a tiny digit list (<=2 digits) at an X-front nest.
- clos/tiny.py census (240 runs): tiny lists inside nested levels occur ONLY within 20 sweeps of a level start (start/deep/W1 60, start/deep/X 29, top 46, later/deep 0).
- clos/lstart.py: enumerated 50,274 level-start contexts (j=0..2, odd-digit lists len<=2 over {1,3,5,7}, 1-3 words sizes {1,2,3,4,5,7,8}+base, X-front variant), 300 full-model steps each: all 'ok', 0 halts.
- proof skeleton: (A) tiny lists only arise in a level's start phase [UNPROVEN, empirical]; (B) level-start phase depends only on bounded local context [UNPROVEN: far-tape independence]; (C) finite check of all local contexts [done for the enumerated box].

## session 15c — lemma A (tiny lists only at level starts)
- C-step length law (macro.py rules): b=0 branch ΔL_C = -1 + 2Σk; b≠0 branch ΔL_C = 1 + 2i + 2Σk (k = halves of trailing odd digits, i=(b-2)/2); left-end rules give ΔL ≥ -1 or a level reset (Yg r=3).
  Word phase (PC/Aw/Dp/Yg/Xw/Q/P) never removes digits.
- A1 (PROVED modulo gap fallbacks): ΔL = -1 per C-to-C cycle iff b=0, all trailing odds are 1, and the word phase adds nothing. Afterwards the tail is [a+2] 1^m, so the next cycle has ΔL ≥ +1.
  Hence within a level L ≥ (running max) - 1 (drawdown ≤ 1). Confirmed on 167 levels (lenev4.py) and 158 levels (lenev2.py: never two drops in a row).
- Corollary: a level starting with [0]^(2j+1), j≥2, never has a tiny list (≤2 digits). Once any level's list hits 4 digits it never gets tiny again in that level.
- abstract bounce search (bounce.py, bounce2.py): the rules alone (arbitrary appends) allow staying short forever, so A2 needs the tape ahead.
- A2 finite tree check (a2tree.py, a2tree2.py): level start C(3,[0]^(2j+1), X(h) + tokens), j∈{0,1}, h=0..15, tokens W1..W15 and X0..X5, expanded DFS until the list reaches ≥4 digits without the run peeking past the prefix (14-char lookahead margin).
  ALL branches decided 'ok', 0 halts, 0 exceptions; max depth 7 tokens (j=1, h=0).
- caveats:
  (1) gap fallbacks (raw TM) occur: 'Y 011xxx', 'Aw T=010..', 'Aw T=1100', 'PC T=0011', 'PC T=1010'. Observed ΔL ≥ 0 across each (gapd.py), but these must be promoted to proven macro rules.
  (2) word sizes and h are bounded (≤15) in the tree check; a symbolic n = 3q+r version is needed for a real proof.
  (3) it assumes the tape ahead at a level start parses as X(h) + W/X tokens (G grammar / S1).

## session 15d — gap fallbacks (raw-TM steps outside the macro rules)
- gapx.py: every gap is tiny: ≤19 TM steps, reaches ≤5 cells left (inside the fixed kind suffix, no digit cells), ≤10 cells into T.
- gapnat.py: 100 natural runs from P starts: 0 gaps, 0 S1 violations. Gaps only come from crafted/post-X-front-nest tapes.
- gapall.py (all 12-bit windows): arbitrary windows can halt, so we must restrict to windows that can actually occur.
- gaps1/gaps2.py: every S1-legal C front (fronts '0010110'+no11 or '00'+no11 of length 20/22/24), walked to the next C, with tails incl. all-odd r=6,9,12 (and an empty list):
  0 halts, 0 exceptions; every gap leaves the existing digits untouched and only appends (ΔL ≥ 0).
  ⇒ A1 (drawdown ≤ 1) holds including gaps on S1-legal tapes.
- gaps3/4.py: one buried X inserted anywhere (14,184 fronts), multi-sweep: 0 halts. New gaps PC·0011 (last digit d→d−1, ΔL=0) and PC·1010 (odd last digit −1, appends zeros) MODIFY digits.
- gaps5.py: drawdown ≤ 1 still holds with a single buried X; drawdown −2 occurs (534 cases, none tiny) only for front X immediately followed by a second X.
  ⇒ A1 needs a patch for post-X-front-nest levels: handled by tree check v3 (a2tree3.py: run until all buried X are consumed, require L≥4 then).
- symbolic sizes: for word sizes n≥8 (and half-words h≥6), processing the word appends ≥4 zeros, so L≥4 right at that state. The tree checks with sizes ≤15 cover all residues mod 3 twice above that threshold.
- a2tree3.py (post-nest level starts: X(h) + one buried X + words; W1..9, X0..2, h<7; ran 580 s before timeout): ~7M branches, 0 halts, 0 exceptions,
  BUT ~25% hit the depth cap of 9 tokens (e.g. X1 W7 W8 W8 W8 W9 ...). That's suspicious, since big words should give L≥4 at once; the verdict/consumption logic probably has a bug (special Aw rule eats a whole word).
  Its 'tiny_with_buriedX' stat is meaningless (it counts the start list itself). TODO: debug the verdict, then rerun.

## session 15e — post-nest tree check fixed; pump lemma
- a2tree3 bug: the verdict only accepted at C states, so one long Aw sweep that crossed the prefix end looked 'need'. Fix: accept at ANY state with L≥4 once the buried X is consumed (L only grows within a sweep, so the next C has L≥4 too).
- remaining undecided branches were a real PUMP. Proved from the macro rules (symbolic m, any prefix Y):
    C(Y+[m,0], W3·W2·R)  →  C(Y+[m+2,0], W3·R)      (C-step b=0 merge, then PC on W3 → Dp adds [0], Dp regenerates W3 from the W2)
  With Y nonempty the list stays at len(Y)+2 ≥ 3 at C (not tiny). With Y = [] it's [m,0] = 2 digits = TINY but not all-odd (no nest) while the pump runs. Not seen reached in the trees, but it's a hole to close.
- a2tree4.py (W2-runs as block tokens R_k, k=3..10, ≤2 single W2s in a row):
  * one buried X, words ≤12, X0..3, h<10, j∈{0,1}: ~87k branches, ALL decided ok, 0 halts, 0 exceptions (t4a.txt)
  * two buried X, words ≤8, X0..1, h<7: ~1.07M branches, 0 halts; 520 hit the depth cap of 14 (j=1,h=0, long W1 runs) (t4b.txt)
  * those leftovers rerun with words ≤3, X0..1, cap 18: 245k branches, all decided, 0 halts (max depth 17)
- patched A1: drawdown ≤ 1 holds on S1-legal tape. Post-nest windows (until every buried X is consumed) are covered by the tree check, which ends with L≥4 and no halt; after that A1 applies again ⇒ no tiny list until the next level reset.
- open holes: symbolic sizes (n, h, k large); the Y=[] pump; ≥3 buried X's; the 'rest of tape is S1-legal after the window' assumption; the depth-capped 2-X branches with larger words.

## session 15f — the Y-empty pump [m,0]
- Entry analysis (macro rules): a C-step output of length 1 comes only from [a,0] → [a+2] (the pump itself), from [0,1] → [1] via the b=0, Y=[] left-end rule (r+6), or from a gap.
  So outside gaps, the tiny pump C([m,0], W3·W2·R) can only be ENTERED from C([0,1], W3·W2·…), and [0,1] is exactly a halting-family list.
- pumpreach.py: over the whole one-buried-X tree (a2tree4 12 4 10 1 14), C([m,0]) facing W3·00… was reached 0 times. (Only [0,2] facing W3 shows up: b=2, not the pump.)
  Tiny C lists in those trees: 14,769 empty, 14,790 one-digit, 15,225 two-digit all-odd, 76,744 two-digit mixed. All of them are inside level-start/post-nest windows, with 0 halts.
- pumpx2.py (exits of the pump: C([m,0], W3·R), R = token trees with W2-run blocks, ≤1 X, cap 10): m∈{0..5}, r∈{3,9}, ~1.87M branches per (m,r) before the 590 s timeout: 0 halts, 0 exceptions.
  Verdict counts are identical for every m ≥ 1, i.e. m is irrelevant. ~2.7% hit the cap on long W1 runs; a trace shows they just grow (a second pump [25,k,0] on W2, then the list explodes to 9+ digits).
- status: the Y-empty pump is unreached in every check and harmless on exit. A proof still needs the "[0,1] never faces W3·W2" lemma, or the exit check made symbolic in m.

## session 15g — the S1 ↔ W "loop", and tape-only invariants
- Reread proof_W.md: S1 and W are a JOINT induction over time (a nest at an X-front at step t+1 needs W to fail at an X-front ≤ t). So it's not circular.
  The genuine open input is S2, which reduces to grammar fact G1, which needs the tape grammar I. Sessions 13y–14b already showed that grammar+parity abstractions aren't inductive: spurious traces need small Φ at size-0 fronts, and the real blocker there is r mod 6.
- New: tape-only invariants (no digit coupling), in s0.py, s0walk*.py, lk_learn.py, lk_close.py:
  * S0 = (suffix of X)·(0|10|X)* is NOT closed: Dp/Yg/Aw rules shift a buried X into `0010101100…`, and gaps write `0010111…`.
  * From all 27,483 S0-token C fronts (length 18 + base), walked ≤400 steps with 11 digit tails: T never contains `1111`, 0 halts, 0 exceptions.
  * But "no 1111" is not an invariant by itself: started from ALL no-1111 strings, 18,496 runs halt (e.g. C(6,[],0011000…) → Yg facing 1000… halts).
  * The learned 7-local language (factors of reachable C-state T's) grows to ALL strings under the one-cycle closure in 4 rounds, with halts.
  ⇒ No local (k-testable) tape language works without coupling to (r, digits). Confirms 14b: the invariant must tie r mod 6 and the digit tail to the front of T.
- Concrete next idea: extend gcheck4's abstract state (kind, Φ-class, explicit front tokens, tail state) with r mod 6 plus a flag "first digit is the only even one" (the left-end/+3/+6 cases), so the spurious "nest at size-0 front" traces get r=3 and die.
- rfront.py (200 natural runs × 8000 macro steps, C states by front class × r mod 6): wraps only at F-class fronts (W≡1: 155 at r≡0, 123 at r≡3).
  Size-0 fronts never occur. X-fronts: 5,485 at r≡3 and 30 at r≡0, all non-wrap. So r mod 6 alone doesn't block X-front nests in principle; Φ parity (W) is what does.
  The coupled abstraction needs both r mod 6 AND Φ-class.

## session 15h — trying to refine gcheck4 (Φ growth / X_{≡2} fronts)
- gcheck4's spurious traces go: X-front (big Φ) → Xw → size-0 front W_c0 (Φ big even) → PC Φ=9 → Dp zero-append ("any odd") → C Φ=1 → … → X_{c2}-front with Φ=0, i.e. an X-front wrap.
- Append-growth lemma Φ(S++A) ≥ 2Φ(S)+1 is FALSE: e.g. Φ([5,3,5,5,5,5,2,0]) = 608,549 but Φ(…+[0]) = 3, because Φ is time-to-next-wrap and a trailing [2,0,0] wraps in 3 steps. So Φ magnitude can't be carried through appends by a simple bound.
- xj2.py, natural runs (160 × 8000 macro steps): 4,484 X-fronts created by Yg, ALL X_{≡0} (j ≡ 0 mod 3). X_{≡1}/X_{≡2} fronts never occur naturally, and neither do size-0 fronts (rfront.py).
- xj3.py, crafted grammar-shaped tapes (400 × 4000): X_{≡1} 28 times, X_{≡2} ~220 times, with Φ as small as 1–4, including EVEN Φ (Φ=2 and 4 at r≡0 mod 6, i.e. W-breaking X-fronts), mostly within the first ~40 macro steps (crafted-start artifacts).
  ⇒ any "Φ ≥ c at X_{≡2} fronts" lemma must use reachability, not just grammar + (r, Φ-class). Same conclusion as 14b.
- Recommendation: the inductive invariant has to be the frame stack itself (each nest level = a frame created by (j, ks); 14b says pop digits depend only on (j, ks)).
  Plan: (1) prove "X_{≢0} fronts only arise at a frame pop", (2) tabulate pop outcomes as a function of (j, ks) symbolically, (3) show the pop never produces an X_{≢0} front with Φ even / a G1 violation.

## session 15i (overnight) — the A1 route as the main proof line
- Decision: the frame-stack route (14c–14l) leads into the tower-scale margin problem, so the main line is now the A1 route.
  It doesn't need W/S2/G1, only: (I) the tape is S1-legal after each post-nest window, (II) windows finite-checked, (III) A1 on S1 tapes.
  Outline: closure/PROOF_OUTLINE_A1.md.
- a2tree5.py = a2tree4 + "at window end the tape ahead is S1-legal (no 11 except a front X)". The first version checked at the NEXT C,
  which blew up the tree (long sweeps never reach a C inside the prefix). It now checks at the acceptance state.
  * one buried X, j∈{0,1}, words ≤12, X0..3, h<10: all branches ok, 0 S1bad, 0 halts (t5a.txt)
  * a2tree5j.py, j∈{2,3}: never a tiny C list inside any window, all ok; counts identical for j=2 and j=3
- period.py: for every decided leaf of the one-X tree (j∈{0,1}, h<6), shifting a big token's size by +3/+6/+30
  (W_n n≥8, X_j j≥2, pump R_k k≥6) and h→h+3 (h≥3): 248k comparisons, the verdict NEVER changes. Strong evidence that the verdicts
  are periodic in sizes mod 3 above small thresholds. Needs a proof (symbolic runs, cf. zext.py).

## session 15j (overnight) — full A1 argument assembled; verify_all PASS
- Write-up: closure/PROOF_OUTLINE_A1.md (argument + status tags + caveats). Verifier: closure/verify_all.py: all 7 checks PASS
  (gap check on S1 fronts, windows j=0,1, windows j=2,3 never tiny, affine certs 1-2 axes, 3 axes, j axis, no nest inside windows).
- Affine trajectory certificates (cert.py, certrun2/3.py, certj.py): sizes p+3t, t=0..4. Required: same verdict, and for t≥1 the same skeleton
  with every count affine in t with slope ≥0 (pump lemma used as an acceleration for W2 runs; RLE groups only W2 runs).
  48,880 leaves (1–3 axes: W n≥8, X j≥1, h≥3, R k≥3) + 4,906 leaves on the j axis: ALL pass.
- nestin.py: 0 nests inside any window ⇒ ≤1 buried X at a time.
- Initial segment: blank tape → C(3,[],"") → first nest at the 14th C (C(18,1^6) → Yg(3,[0]^5)); lists before it are tiny but at top level with no X-front; no halt.
- The actual halting chain (traced): Yg(6,[0,1]) facing 0110 → gap → C(6,[0,1],0010111…) → PC(12,[1]) → Xw → C(12,[1],0011…) → nest at a 0011 front →
  4 sweeps later Yg faces 1000… → HALT. Needs an F word right before an X (a `11` off the front), i.e. non-S1 tape: impossible outside windows,
  and inside windows everything is concrete.
- s1walk.py over ALL no-11 fronts: some (unreachable) windows such as `000101…` give digit-editing gaps and non-S1 outputs, so arbitrary no-11 tapes
  are too broad. s1walk2.py over WORD-structured S1 fronts (≤4 words W1..W8 + base W1, optional front X0..X4; 28,086 fronts × 16 digit tails incl.
  (6,[0,1]), (12,[0,1,1]); multi-sweep ≤400 steps): 0 halts, 0 digit-editing gaps, 0 non-S1 outputs, 0 exceptions. The only events are X-front nests (= windows).
  ⇒ the outside-window invariant is "word-structured S1 tape" (F1 gives the word structure of the interior).
- frontclose.py (front automaton): a C-state front = first 4 runs of T (Z=0-runs, A=(10)-runs, O=1-runs, sizes ≤14); continuation = 0–2 words from {W1,W2,W3,W4,W5,W8} + base W1;
  14 digit tails incl. (6,[0,1]), (12,[0,1,1]). Seeds X_j·W2·W1 (j<5) and W_n·W2·W1 (n≤8). Iterate C→C until no new fronts.
  Converges in 4 rounds to 70 fronts (they include the G-style W2·H_p fronts). Over 34,822 C→C transitions: 0 halts, 0 digit-editing gaps, 0 non-S1 outputs,
  0 exceptions. 1,026 X-front nests (= windows). fronts.pkl saved.
  ⇒ the outside-window regime is closed. (Caveat: the continuation sample is small and needs an F1-based argument that deeper words don't matter.)

## session 15k (overnight) — digit-independence simplification; front closure + window↔front linkage
- Observation: word-phase rules and gaps read only T (never digits). Outside windows the digits matter only for the C-step branch (PC vs. nest),
  so the A1 bookkeeping is unnecessary. New assembly (PROOF_OUTLINE_A1.md §3b/§4): initial segment → closed front set outside windows →
  every nest = a concrete window → windows end on a closed front → affine certificates for big sizes.
- frontclose v2 (K=4 runs, continuations 0–2 words of size 1–13, cap 16): fixpoint 210 fronts in 3 rounds, ~500k transitions, 0 halts / 0 gapMOD / 0 notS1 / 0 EXC.
- win2front.py: all 91,436 window leaves end on a front in the closed set.
- a2tree6.py (= a2tree5 + half-word tokens H_p, p≤12, after W2): all ok, 0 halts.
- Reproducibility fix: win2front used to overwrite extra_seeds.pkl (with an empty set when 0 NEW). The window-end seeds are now frozen in
  extra_seeds_fixed.pkl (= the closed 210-front set), and win2front writes only extra_seeds_new.pkl. verify_all.py now has 10 steps.

## session 15l (overnight) — closing the front-closure caveats
- fcwide.py: front closure re-run with 2,161 digit tails (every r = 3..36 step 3 × every list of length 1–3 over digits 0–4, plus 300 random longer lists):
  77M C→C transitions, 0 new fronts, 0 halts, 0 digit-editing gaps, 0 non-S1. So the closed set doesn't depend on the 14 sample tails.
- Truncation: 31k transitions in frontclose were "truncated" (the sweep reached the last <14 cells). Cause: Aw absorbs every word with n ≡ 2 mod 3
  and keeps going, so a sweep over all-≡2 words runs to the tape end (Aw → Q → P → C(…,'0010')). The real right end of M1's tape is always a word
  followed by blanks (P gives T='0010'), so fcexact.py runs every case with the exact end and no truncation: all 538,020 cases (210 fronts × 183 conts × 14 tails)
  reach the next C or an X-front nest, 0 new fronts, 0 halts, 0 capped.
- fcperiod.py: word-size periodicity. For every closed front, continuation (0–2 words of size ≤13) and tail, shifting one front A-run or one continuation word
  of size ≥9 by −3 gives the same macro-kind sequence and the same output front up to the class (exact for <3, else (big, k mod 3)): 801,696 comparisons, 0 mismatches.
  So word sizes ≥ 9 behave like their −3 shift, and the size cap 13 covers every residue class twice.
- Remaining [W] for front closure: (a) 2 continuation words suffice: a sweep either stops at the first word with n ≢ 2 (reading ≤ 10 cells past it, gap locality)
  or absorbs ≡2 words without changing the rest of T, so a third word is never read before the next C except via absorption, which reduces to a shorter front;
  (b) write the periodicity as a lemma from the rule guards (n mod 3, n > 1, h mod 3, gap reads ≤ 10 cells).
- verify_all.py now has 13 steps.
- Bug found and fixed: frontclose reads K from sys.argv[1], so scripts that import it with their own argv got the wrong front length
  (fcexact3 with argv 3 → K=3 → spurious "new" 3-run fronts; fcperiod with "9 3" ran at K=9, which is only stricter). All importers now set fc.K=4.
- fcexact3.py: continuations with 3 words (sizes 1–13, 6.9M transitions) and 4 words (sizes 1–8, 13.6M transitions), exact tape end: 0 new fronts, 0 halts.
  With periodicity this is the computational form of "2 continuation words suffice". fcperiod re-run at K=4: 0 mismatches.

## session 15m (overnight) — guard-safe affine certificates
- Concern: an affine family with a growing field x(t) = x0 + s·t, s > 0, could flip a threshold guard (x ≥ c) after t = 4 even if t = 1..4 agree.
- cert.py STRICT=1 adds, per line, guard-safety conditions on every growing field (r: s ≡ 0 mod 6 and r ≥ 9; digit values: s even; list length ≥ 4,
  |pre| ≥ 3, last run of pre / last run of list ≥ 2 if growing; T word and A-run sizes: s ≡ 0 mod 3 and size ≥ 6, since gap look-ahead ≤ 10 cells;
  0/1 runs ≥ 6; W2-run multiplicity ≥ 2). certrun2s/3s.py: grids t = 0..5, lines on t = 2..5, every other axis fixed at each of 0..5
  (the old runs fixed other axes only at 1..4, so the other-axis-at-base families are now covered explicitly too).
- First try with lines t = 1..4 failed only on the X axis: X_4 has an A-run of 4 < 6. With lines t = 2..5: ALL pass:
  47,281 one/two-axis leaves, 1,599 three-axis leaves, j axis (4,906+ leaves). t = 0, 1 instances are direct simulations.
- verify_all.py now has 17 steps.

## session 15n (overnight) — gap locality correction + H-absorption lemma
- realcheck.py: macro-simulating the real run from the blank tape (10,000 macro steps, 3,333 C states, L grows to 1,665): every C front is in the
  closed set (after periodicity reduction). Only 1 nest in that stretch; the real run is very regular.
- gaploc.py (instrumented gap resolution) over the exact closure: the claim "every gap ≤19 TM steps, ≤10 cells right" is FALSE.
  All gaps met are Aw facing a half-word H_h = 0(10)^h. For h ≡ 0, 2 they are local; for h ≡ 1 the TM keeps sweeping:
  it reads H_h, then every following word with size ≡ 2 mod 3, and stops ≤ 6 cells into the first word with size ≢ 2 (hsweep.py, all h ≤ 6,
  1–4 words of sizes 1–7). Up to 111 steps / 82 cells in the closure sample.
- hpump.py, H-absorption lemma (empirical, 1,800 tests, 0 failures): Aw(ds, H_h·W_a·R) with h ≡ 1 and a ≡ 2 (mod 3) gives the SAME r and output tape
  as Aw(ds, H_h·R), with a block of 2(a div 3)+1 digits inserted into the list. So the long gap is an Aw-style absorption sweep, and the
  "2 continuation words suffice" argument goes through: absorbed words leave the tape untouched and only add digits (which the outside-window
  argument doesn't read). This lemma should be proved like the Aw rule (Lean), which would also remove the only non-local gap family.
- Outline §0 corrected accordingly.
- TM-level pieces of the H-absorption lemma (proved by exact segment walks; the head never leaves a segment to the left, and it arrives at the
  segment's right end before reading past it, so each walk holds for any left and right context):
  * state A over '00' → state C, writing '11'; C over '101010' → C, writing '011011'; C over '1010' → A, writing '0111'.
    By induction on k, state A at the start of W_{3k+2} arrives in state A at the next cell after the word, writing '11'+('011011')^k+'0111'. This holds for ALL k
    and does not depend on the left content, so the Aw rule's absorption step is valid behind any left context.
  * state A over '0' → B, writing '1'; B over '101010' → B; B over '10' → A. So A at the start of H_{3k+1} arrives in state A at the next word.
  * Hence in the long gap the rightward sweep is exactly H_{3k+1} followed by Aw-absorption of every ≡2 word, all k.
  * Not proved yet: the stop at the first ≢2 word and the return trip leftward over the absorbed blocks (the head does come back over them, in state E).
    Empirically (hpump.py) the result is just a digit-block insertion. Next step: a left-walk lemma for state E (or whatever the return state is) over the
    written blocks '11(011011)^k0111'.

## session 15o (overnight) — the non-local gap family is two provable macro rules
- hrule_proof.py PROVES (exact segment walks + induction, independent of left/right context):
  (H)  Aw(ds, H_{3m+1}·R) = Aw(ds+[1]+[0]^(2m−1), R) for m ≥ 1, because A over '0' → B ('1'), B over '101010' → B ('101101'), B over '10' → A ('11'),
       and '0111'+'1'+('101101')^m+'11' = enc([1]+[0]^(2m−1))+'0111'.
  (H1) Aw(ds, H_1·W_{3k+2}·R) = Aw(ds+[2]+[0]^(2k), R) for k ≥ 0, because A over '010' → A ('111'), then A over W_{3k+2} → A ('11'+('011011')^k+'0111'),
       and '0111'+'111'+'11'+('011011')^k+'0111' = enc([2]+[0]^(2k))+'0111'.
  Raw-TM cross-check: 2,712 random instances, 0 mismatches. (So the "long gap" was just the TM passing through an Aw state whose left encoding
  becomes valid only after the half-word is absorbed.)
- macro2.py = macro.step + (H) + (H1). With it, the gaps left in the exact closure (3 words, sizes ≤ 8) are only Aw at H_h with h ≡ 0 (reads ≤ 3 cells past
  the half-word) and Aw at H_1 followed by a word ≢ 2 (passes that word by the same periodic walks, then ≤ 3 cells). Max 43 TM steps, linear in h.
  So every remaining gap = periodic segment walks + ≤ 3–4 cells of local behavior, which is the theoretical reason behind fcperiod's periodicity.
- verify_all.py: 18 steps.

## session 15p (overnight) — everything re-checked with the (H)/(H1) rules in the macro step
- m2run.py runs any check with macro2.step. All pass: windows a2tree5/5j/6, nestin (0 nests), win2front (0 new fronts), fcexact, fcexact3 (3 words),
  fcperiod (0 mismatches). So the gap-locality premise used in §3c now holds inside windows too.
- Strict affine certificates under macro2 needed one more proved acceleration: Aw(ds, W2^k·R) → Aw(ds+[1]^k, R) (the Lean Aw rule for n=2, iterated;
  cert.aw_accel, checked against iterated steps). Then ALL pass: 51,690 one/two-axis leaves, 1,791 three-axis leaves, j axis.
  (The leaf sets are a bit larger than under macro.step because the tree's look-ahead bookkeeping depends on step granularity.)
- verify_all.py: 23 steps (macro2 variants added).

## session 15q — independent raw-TM cross-checks
- rawcross.py: own TM simulator (transition table only, no macro code). For ALL 91,424 window leaves (j = 0..2, h < 6), every macro C state of the
  trajectory appears in order as an exact raw configuration (left encoding, head, whole tape to the right); 0 raw halts. 31 s.
- rawcross2.py: same for every case of the exact front closure (210 fronts × 183 continuations × 14 tails): 530,883 C→C transitions reproduced exactly,
  7,137 nest cases; 0 raw halts.
- So the window and closure checks don't rest on the macro rules' correctness (only on the raw simulator, ~15 lines). verify_all.py: 25 steps.

## session 15r — FILL convention
- fillcheck.py: every window leaf (all 91k, j ≤ 2, h < 6) re-run with 6 continuations after the prefix (W1^4, W2^5, W5W3W7, H_4·W1², W13·W1, W4·W2³·W1):
  same verdict and the same macro trajectory up to the final (verdict) state. Only the final sweep can run into the continuation (an Aw sweep over W2's),
  which changes how many 1-digits get absorbed and the tape after it, but not the verdict.
- A continuation containing an X (a 2nd X) does flip verdicts to S1bad, as expected; it's not a legal continuation (≤ 1 buried X, nestin).
- End fronts: the tape after any window is front + words + final W1 (the last word of T is always the W1 made by P, since words change only at the front);
  every front W_a·W_b·W1 with a, b ≤ 13 is in the closed 210-front set, and sizes ≥ 14 reduce by periodicity. So window ends land in the closed set
  whatever the continuation, not only for FILL (complements win2front).
- verify_all.py: 26 steps.

## session 15s — F1 table checked
- f1table.py: 60,000 random macro states (C/PC/Aw/Dp/Yg/Xw, random digits and r, tapes of words, W2·H_p pairs, optional front X, final W1):
  one macro2 step never touches more than the first 2 tokens of T (Aw/PC ≤ 2, Yg ≤ 1, C/Dp/Xw 0), and the new prefix always parses into tokens. 0 violations.
  (No gaps came up in this random sample; the gaps were measured on the exact closure by gaploc6: first token + ≤ 4 cells.)

## session 15t — full verify_all: 26/26 PASS (closure/verify_all5.out, ~45 min on 4 cores)
Open for a submission-grade proof: Lean versions of (H)/(H1), the Aw-run acceleration, and the affine-extension lemma; the written §1 derivation
(now only a cross-check); periodicity (fcperiod) as a written lemma from the gap structure; the affine certs and periodicity still run on the macro code
(windows and closure are raw-TM cross-checked).

## session 16a — formalization: half-word rules in Lean (kernel-checked)
- lean2/gen11.py (symtm) → HwRules.lean: aw_hw1 (A over 0(10)^(3q+1), any L/R), aw_h1w2 (A over 010·W_{3k+2}), aw_w2run (A over W2^k). ALL CHECKED.
- lean2/HwEnd.lean (on bbe's Aw/enc): aw_hw1_enc  Aw L ds (0 (10)^(3p+4) R) →(8(p+1)+3 steps) Aw L (ds++[1]++0^(2p+1)) R;
  aw_h1w2_enc  Aw L ds (0 1 0·W_{3k+2}·R) →(8k+9) Aw L (ds++[2]++0^(2k)) R;  enc_ones;  aw_w2run_enc  Aw L ds (W2^k R) →(6k) Aw L (ds++1^k) R. ALL CHECKED.
  So (H), (H1) and the Aw-over-W2-run acceleration used by the certificates are now Lean theorems. Build: lean2/check_hw.sh (copy into bbe holdouts/<M>/lean).

## session 16b — closure is now gap-free with Lean rules
- lean2/gen12.py → HwRules2.lean (symtm, ALL CHECKED), any L and R: aw_hw0_w (A at H_{3q+3}·W_{n+2} → C, +[1]+0^(2q+1), front X_n),
  aw_hw0_w1 (H_{3q+3}·W1·00 → C, W2·H), aw_h1_w1 (H_1·W1·W_{m+2} → C, +[2], X_m), aw_h1_w0 (H_1·W_{3j+3}·00 → C, +[2]+0^(2j+1), W_{m+1}),
  aw_h1_wq1 (H_1·W_{3j+4}·W_{m+2} → C, +[2]+0^(2j+2), X_m), aw_h1_wq1_w1 (H_1·W_{3j+1}·W1·00 → C, W2·H), aw_h1_wq1_end (H_1·W_{3j+1}·blank).
- macro3.py = macro2 + these. Raw-TM cross-check 16,623 new-rule instances, 0 mismatches. gapcat3: the exact closure (fronts × 0–2 words × tails)
  now has ZERO raw-TM fallbacks, so every closure transition is a parametric Lean rule ⇒ word-size periodicity is no longer empirical there
  (parametric in rep counts) once the closure is re-run over symbolic size classes.
- Windows still have 311k fallbacks (gapwin.py): non-S1 local shapes around the buried X ('0011', '011…', H1·X_j, H0·H0·1, …), some of which
  sweep W2 runs. Idea: prove each window family directly with symtm (start config with symbolic rep counts = the affine axes; symtm's cross
  rules do the W2 runs), giving one Lean theorem per family and replacing the affine-extension lemma entirely.

## session 16c — macro4: no raw TM anywhere
- Key observation: if a raw-TM fallback is stopped at the FIRST configuration that is any macro state (tmmacro.py classifies C/PC/Aw/Dp/Yg/Xw/P/Q
  from the left encoding + state), every fallback inside the window trees is one of 15 tiny literal rewrites (≤ 1 cell left, ≤ 9 right).
  lean2/gen13.py → WinLocal.lean (symtm, any L/R): ALL CHECKED.
- macro4.py = macro3 rules + those 15 local steps; m4run.py runs any check with the raw-TM fallback disabled. With it:
  exact closure (0–2 words) and 3 words, periodicity, windows j=0..3 with and without half-words, nestin (0), win2front (0 new fronts): all pass.
- One more acceleration for the certificates: aw_arun (HwRules2, symtm cross rule): Aw(ds, (101010)^k R) → Aw(ds+[0]^(2k), R), any R. Raw-TM check 300/300.
- Strict certificates on macro4: j axis all pass; three axes 2,652 leaves pass with the T threshold at 5 pairs (TMIN=5). Justification: every
  literal guard/window in macro3/macro4 spans ≤ 10 cells, so a run of ≥ 5 pairs looks the same as any longer run. One/two axes: running.
- formal/AUDIT.md: table of every Python step ↔ Lean theorem (exact / needs wrapper / missing).
- Pushed everything to github JakobBruenker/bb6-cryptids (commit e2b4b75).

## session 16e — strict certs done on macro4; every audit row now a Lean theorem
- certrun2x.py (MACRO2=1 STRICT=1 TMIN=5 T0=2, via m4run, no raw TM): all 18 (j,h) jobs cert_ok, 0 fail, 0 verdict_change.
  The 8 X-axis families that went ok→need at larger sizes were branched on the next token (as the tree does): 129 branched, all ok.
  Job (1,0) needs sharding (SHARD via JOBS env, default now 4 shards per job).
- New Lean files (all kernel-checked; `lean/check_macro.sh`, LEAN_CACHE=off rebuild: ALL CHECKED):
  - MacroMisc.lean: Cw (phase C), IsPC (phase PC as ∃L', 11111 L' = enc S L). p_to_c, aw_to_xw, pc_to_p, dp_to_c, xw_to_c,
    yg_to_c_00/010/blank, aw_to_q, c_zero, c_even.
  - MacroLeft.lean: c_lend_zero, c_lend_even, c_carry3, c_carry9, c_nest (left-end C steps in macro form).
  - HwEnd2.lean (generated by gen14.py from HwEnd2.tmpl): enc wrappers for all 8 HwRules2 rules incl. aw_arun_enc.
  - WinMacro.lean (gen14.py WinMacro.tmpl): the 15 local window steps as macro steps. Key facts: Aw L ds R is IsPC with digits
    ds++[1] (aw_isPC); a rule starting `L 1 A>` on PC with last digit d+1 leaves enc(S++[d]) (pc_last); `L A> 0 1 0 x` grows the
    last digit (pc_grow). closure/wlmap.py lists which (kind, rule) pairs occur.
- The pump lemma is a composite C→PC→Dp→C of rows that are now L.
- AUDIT.md: no L~ / ? rows left.
- verify_all.py: 11 macro4 (no raw TM) steps added (37 total).
- Next: Lean `Macro` state type + step function + soundness from these theorems; then the closure/window/certificate data.

## Session 16f: symbolic layer begins
- SymCore.lean: affine size expressions, symbolic segment tapes (lit/rep words, blank or opaque tail), symbolic greedy matcher with soundness (smatch_sound). Kernel-checked.
- SymRules.lean (gen17.py): 31 tape-level rule specs (WSpec) over symbolic patterns, each with an OK proof (every concrete instance takes >0 steps to the stated MTT). Kernel-checked.
- phistep.py: per-step digit potential Φ = len - dc over 25k real macro steps. Every non-nest step has ΔΦ in {0,2}; the only negative step is the C->Yg nest. Plan: per-spec local Φ lemma.
- Next: window/P/Q tape specs, symbolic digits + state + covering lemma, symbolic C-step.

## Session 16g: symbolic engine (symeng/se.py), outside closure done, inner nests found
- symeng/se.py: Python reference engine mirroring the Lean specs (SymRules/SymRules2 + C rules) on symbolic states:
  kind, r (affine or "any"), digits (opaque with Φ ≥ m, or explicit runs with affine values/counts [+ opaque prefix]),
  tape = normalized segments (lit / rep of W6 or W2) + tail (blank or grammar tag). Rule choice follows MacroRunT.rulesT order
  incl. notTF filters; Aw falls back to PC rules on ds++[1]. Splits: t -> 0 | t+1, t -> m t + i; tail unfold by grammar productions.
- Outside regime (run1.py): start C(any r, Φ≥3, T ∈ S = words* W1 blank). Closes at 210 states, 0 fails, Φ never drops (no window
  decrement rule fires). From Python's 210 fronts (run2.py): 881 states, 0 fails.
- Windows (run4.py, from sNest1): nests become Yg(3,[0]^(2j+1), H·K_N) with tag K_N = (V-run | W_{3k+5})* · front_N · S.
  Exit to opaque when kind C, Φ ≥ 3, S1-legal, and tail S / blank / K_N ⊆ S.
- FINDING: "no nest inside a window" (nestin.py claim) is FALSE. xnest.py: C(3,[0]^(2j+1), X0·W2^t·X0·W2·W1) nests before the buried X
  is consumed for j=0,1 (t≥5) and j=2 (t≥10). xnest2.py: the run still ends ok (one inner nest at r=18, then the V-run is eaten at
  3 macro steps per W2; t up to 80). The old tree check simulated through these nests, so its verdicts may stand, but the lemma
  as written is wrong and the affine extension must cover runs with inner nests.
- Engine status: inner nests handled as windows with explicit tapes (0 fails at 40k states) but no convergence: long W2 runs in
  windows need loop acceleration (widening: generalize a recurring state with a fresh count variable).
- RELAX experiment (exit to opaque with a buried X in the tail): junk gaps (Yg facing 1000...) appear, so buried-X tails must stay
  in explicit-digit mode.

## Session 16h: engine tuning (symeng/se.py), no convergence yet
- Extra end-of-tape rules needed by the engine (raw TM, checked for several digit lists; Lean lemmas TODO):
  PC S | 001001 B -> C S++[0] | 001 B;  PC S | 0010101 B -> C S++[0] | 001 B;  PC S++[d+1] | 101001 B -> C S++[d,0,0] | 001 B.
- Widening along exploration paths (same shape, constants differ; digit values only by even steps, r by 6), with
  0-step edges (split/unfold/exit/subsume) kept acyclic via 0-step ancestor sets.
- Digit abstraction "H": explicit head ++ arbitrary rest, r explicit. C-step outcomes: b in rest (head same), b = rest[0]
  (head.last +1/+2), rest all odd (head scan, incl. le/carry/nest). Nests only when the head is all odd and r = 0 mod 6.
  With HKEEP=1 + coarse head/r classes the opaque part is small (23 heads, 4 r classes).
- Blocker: windows after X-front nests. Their tail K = (V-run | W_{3k+5})* · base must be consumed before exit, and explicit
  digits grow with every star word, so explicit windows never close (300k states, 0 failures, 32 window tags).
  Unioning the bases, or exiting to H with a buried X, or H-digits from the window start all create junk tapes (0011 fronts,
  Yg facing 1...), i.e. those abstractions are too coarse.
- Next idea: a rest flag that remembers "rest has an even digit" (appended 0^(2k), k>=1), or a proper level/counter lemma.

## session 16i: product closure (prod.py), and the coupling wall again
- prod.py = tape graph (digits ignored, edge effects recorded) x head graph (r + H/He digit heads), explicit windows at nests.
- Fixes: head cap HK=3 runs in hcanon (head graph now closes, ~200 heads); split handling in head_apply (hsplit);
  foldS on every tape node; tape nodes carry an "has an even digit" flag (app/ext zeros set it, C clears it).
- Tape grammar tried: S with X tokens anywhere -> junk (W1 X adjacencies, tapes with 111). Two-state grammar
  S/SA (X only after a W_{=2} word or at the front) + tags KW->S, KA->SA collapses most window tags.
- Without windows the closure nearly finishes: 133-300 tapes, ~200 heads, <10 fails.
- Blocker: spurious nests at X fronts (e.g. C | X_{3t+3} . SA reached via PC|W1 W_{=2} -> Yg -> C with no digit change).
  Data (xr.py/xr2.py, macro.py runs): X-front C states NEVER have all-odd digits, but the even digit is usually far
  from the end ('big' 6386 of 9732): it is an old leading zero from an earlier nest. So "no nest at an X front" is a
  global counter fact (carry into the oldest digits only when the tape front is back at F), which the decoupled
  head x tape product cannot see. Same wall as session 14b ("invariant must tie (r, digits) to the tape").
- Next idea: frame/counter theory: track per tape position a bound on which digit the next carry can reach,
  i.e. couple "head (oldest digits) changes" to the tape front being F_old (pop of a frame).

## session 16j: coupled pair closure (pair.py) does not converge either
- pair.py: states = (head, tape node) pairs, tape graph built lazily, windows only where a nest head meets its real tape.
- 300k pairs at cap, 66k todo, 7.4k tapes, 488 windows (516k window states); fails: 204 tape (e.g. PC | W4 H_{=0} . SA,
  junk from window exits), 102 windows not closing (nests with head [1^(3+t),*], r=12+6t at fronts like 0010 V^t . SA).
- Data (xr2.py, index of FIRST even digit at X-front C states): 0:7910 1:1122 2:426 3:186 4:46 5:25 >=6:17.
  So the even digit that blocks a nest at X fronts is usually in the oldest 3 digits, but not always: no fixed head
  width captures it.
- Session 13e/13f recap: only the left region's capacity supplies the ~1-bit last-stretch margin; right-end-only
  invariants fail. Every finite abstraction tried so far (grammar x Phi, stack, head x tape, pairs) leaks spurious nests.

## session 16k: frame data (fr2.py, fr3.py in /tmp, macro.py runs)
- Every all-odd C state is preceded by a C step whose OUTPUT was already all-odd (walk appended only odds);
  X-front C states always follow a C step with a non-all-odd output.
- C steps with all-odd output happen only at fronts: W1 E (fuel exhausted), W2 E, or X ... (then Xw -> C at a W front).
  Never at "W1 W..." (which would walk W1 -> Yg -> C at an X front with unchanged digits).
- Reading: overflow of the digit counter (all-odd) is synchronised with the fuel running out (front W1 E) or with an
  X turnaround. That is a counter-vs-fuel coupling: the fuel words were written by the last nest as words(ks), so the
  tape is (roughly) the complement of the counter. A finite abstraction that forgets values cannot see the sync;
  the invariant has to relate digits and words positionally (digit-by-word), not by flags.
- Candidate abstraction: digits = head ++ opaque mid ++ exact tail (appends go to tail, C on an even-containing tail is
  exact). Problem: when the C scan enters mid, whether mid still has an even digit is lost (gen0 merges [a,0] -> [a+2]).
- Alternative: whole-configuration regular invariant (FAR-style / SAT search over DFAs on the TM tape), since the
  digit-word correspondence is positional and might be regular modulo small counts.

## session 16l: robustness of the machine, n-gram invariant check
- craft/mk.py: 200 configs C(r=6j+6, all-odd digits, tape X_j + random words + 0010) = the "spurious" X-front nests:
  0 halt in 2*10^8 raw steps each.
- craft/mk3.py: 1000 random macro configs (kind in C/PC/Aw/Dp/Yg/Xw, any r 3..30, ANY digits 0..7, tape = random
  sequence of W_n, X_j, H_p tokens): 0 halt in 5*10^6 steps. With junk tokens ('1','11','011',...) 10/400 halt.
  With arbitrary TM state at arbitrary positions ~20% halt. So the kind/encoding context matters, values/order mostly don't.
  Suggests a coarse invariant: left = macro-kind encoding of (r, any digits), right = (W|X|H)* tokens.
- ctl/slk.py: strictly k-local (n-gram) closed language, F seeded from a real run and grown: HALT reachable for
  k = 4..12 (first version claimed CLOSED: bug, left move used rw instead of rw[1:]; caught by replaying the real run
  against the abstract set). Matches bbe's note that the BB(5) deciders fail on it.
- bbe status (9 Nov): from blank tape only ONE nested run so far (sweep 5,391); the next is ~10^800 sweeps away.
- Next candidates: token-level closure over the coarse language above (macro kinds + any digits + W/X/H tokens),
  extending the macro rules to every token adjacency (the gaps like Aw facing H_{=0}+word need new Lean lemmas).

## session 16m: coarse closure (coarse.py): digits arbitrary, tape = any W/X/H token sequence, nests allowed anywhere
- With H_0 allowed: PC facing 000 (no macro rule). With H_p p>=1, END = any W then blank:
  20k states, not closed (6k todo), ~200 'no rule' fails (PC facing W_{=0} H_p ...), ~2000 window tags from
  junk C tapes (0010101(10)^.., 001011.., ...) that real runs never produce.
- So the coarse language is not closed under the macro rules: either the macro rule set must be extended to every
  token adjacency (and more junk keeps appearing), or the language must be finer, which brings back the
  spurious-nest problem. No finite abstraction tried so far closes.

## session 16n: frame-stack coarse closure + FAR
- coarse.py with tokens W/X only (H only as nest front), END = any W or X then blank: still not closed
  (20k states, 113 'no rule' fails, 2500 tags). Root junk: nests at non-F fronts bury X tokens; then
  PC | W_{=0} X ... -> pW3 -> Dp -> C | 0010101(10)^.. (no macro rule for the next walk). Real runs never bury X.
- far/far.py: FAR (finite automata reduction): DFA on one side, NFA for the "bad" set derived as least fixpoint,
  checked sound on 119 random 3-state machines (none halt in 2e5 steps). M1: no certificate for any DFA with <= 5
  states (20,225 canonical DFAs) on either side; hand DFAs tracking run lengths mod 1/2/3/6 and zero runs: none.
- Diagnosis: with the real left part, the inner counter never overflows during the fuel stretch (13f margin ~1.5);
  that is a quantitative race, invisible to regular / finite abstractions. Routes left:
  (a) prove the race margin (needs control of the churning left encoding: cryptid-like risk);
  (b) prove deeper nests at any front are harmless: needs macro rules (and Lean lemmas) for every token adjacency
      produced by buried X tokens; the coarse closure shows the junk variety keeps growing.

## session 16o: A1-route windows in the symbolic engine; a hole in the A1 tree check
- coarse2.py: outside regime digit-free ('O'), tails S / T1 / T1n (T1: at most one X, only right after a W_{=2} word),
  nest tails K = (V|WBIG)+ base; every nest opens an explicit window Yg(3,[0]^(2j+1), H.K); exit when L >= 4, segs S1-legal
  and the tail is inside T1. 30k states: 63 tags, ~165 'no rule' fails, all from junk such as C | 0010111010...
- The junk is real TM behaviour after an X-front nest: words(ks) . X_old -> Yg turns the last W2 into X0 right before X_old,
  Xw leaves W1 . X_old, then PC/Yg/Dp produce 001011(10)^.. (a '111'), where the digit-free outside regime then allows nests.
- HOLE in the A1 tree check (a2tree5.py `verdict`): ok is declared once L >= 4 and every X *in the explored prefix* is consumed
  (xend = end of the last explored X, 0 if none); the unexplored continuation is assumed to be FILL (words only). For an X-front nest
  the old front X sits right after words(ks), so with j >= 2 (L = 2j+1 >= 5 at once) the window is declared ok before the buried X
  is read; fillcheck.py itself notes that an X in the continuation flips verdicts to S1bad. So the outline's "window = until the
  buried X is consumed" is not what the code checks, and the outside closure (S1 tapes) never sees the buried X.
  The real machine never nests at an X front (W lemma), so this matters only for the over-approximation; but the A1 proof as
  written depends on it.
- Consequence: the digit-independent outside regime + finite windows cannot close by itself; X-front nests must be excluded,
  which brings back the W lemma (X-front C states have Phi odd), and W's induction needs S2/G1, which fail on crafted tapes
  through double-exhaustion coincidences (14r-14t). Same wall as before, reached from the A1 side.

## session 16p: from W to a tape-universal "no X-front overflow" lemma (/tmp/heal4.py, hx*.py -> closure/hx/)
- heal4: level starts Yg(3,[0]^(2j+1), words(ks)+crafted T), 400 x 8000 macro steps: 3,405 even-Phi X-fronts (W breaks; 1,435 never
  heal), but 0 X-front nests and 0 halts. So W is the wrong target; the real fact is weaker.
- hx: 600 level starts, tapes of arbitrary W/X/H tokens: 0 X-front all-odd C states. hx2/hx3: 1 HALT, needing adjacent X.X tokens
  (unreachable: a nest writes >= 1 word before the buried X).
- hx4: realistic grammar (X only after a W_{=2} word or at the front, H only after W2, no X.X), 1,500 level starts x 4,000 steps:
  0 halts, 0 EXC, and all-odd C outputs only at fronts W1 E (35), W1 o (7), W2 o (6), X (298); never at W1 . word.
- Reduction (by hand, macro.py C rules): C output all-odd <=> input = odd^m 0 1^n (gen b=0 with odd a, or le0).
  X-front all-odd C needs the bare route (Yg without appends), whose digits are the previous C output; every other Yg producer
  appends a 0. So "no X-front overflow" follows from L*: a C at front W1.word never has input odd^m 0 1^n.
- Backward chain for L*: C at W1.word front comes only from Xw on an X0 front (14r); that C1's output must be odd^m 0 1^n, so its
  input is odd^m e 2 1^n (e even) or 2 1^n; X0 fronts come from Yg, and only the bare PC/Aw route keeps a suffix ending in 1;
  so the C before (C0, again at a W1.word front) has input odd^m e 0 0 1^n or 0 0 1^n, and so on: a backward recursion on
  digit-suffix patterns x front shapes. Next: mechanize it (regular suffix patterns, front tokens, r mod 6) and intersect with
  what level starts [0]^(2j+1) can produce.

## session 16q: exhaustive short-tape search for L* (closure/ls/: ex2.py, ex3.py, outputs)
- Survey (w3.py, 1,500 hx4-grammar level starts): C states at W1.word fronts with <= 1 even digit have shapes '', 3 1, 1^14,
  5 1^3, 0 3 1^3, 2 1^4, ... ; near misses but never odd^m 0 1^n.
- ex2.py: DFS over ALL lazily expanded token tapes (W1..W8, X0..X2 after W=2 mod 3, H1..H4 after W2, END = W1 + blank)
  from level starts Yg(3,[0]^(2j+1), words + T), 800 macro steps.
  depth 5 (j<=3,k<=2): 20 L* violations (C at W1.word front with input odd^m 0 1^n), e.g. W2 W1 W2 H2 W1 END -> [1,0,1,1,1].
  So L* as stated is FALSE on grammar tapes. But every violation and every all-odd C at an X front has r = 3 mod 6, so no nest:
  a nest needs r = 0 mod 6 (r+3 events flip the phase; r+6 and resets don't).
  depth 6 (j<=2,k<=1, ~4.5M leaves): 0 X-front nests, 0 violations with r = 0 mod 6; 3 HALTS, all W2^5 X0|X1 END
  (j=1): the X token right before the final W1 becomes W1 . 0011 after Yg/Xw, then Yg faces '1' and F reads 1 -> halt.
  So the grammar must also exclude X directly before the tape end.
- ex3.py: start directly in an r = 0 phase: PC(6, 0^(2i+1) 1 (0^2k 1)*, T), T lazy over the grammar, X allowed at the front:
  X-front nests DO happen (e.g. i=0, ks=[] with T = W1 W1 W2 H2 END -> r=12, [1,1] at an X front; i=1 with T = W2 X0 W2 W2 END).
  So "no X-front nest" is not a property of (phase start, grammar tape); it depends on which fronts the r+3 flip can happen at.
- Real-run census is useless here: from blank the run spends its time in end sweeps (T = 0010) and has only ~1 nested level,
  so "realistic" deep tapes are defined only by the recursion itself.
- Status: corrected target is "r+3 flips never happen with a front that later yields an X-front all-odd C"; this is again a
  tape-universal, history-dependent statement, i.e. the same wall (14r-14t, 16o). No closing invariant found.

## session 16r: where do r+3 flips happen? (closure/ls/ex4.py, fl.py)
- ex4 (all <= 5-token grammar tapes from level starts): ~5,700 flips, all after the level's starting tape was used up
  (front W1 END or self-written W1 W2 W2 ...), digits after the flip 1^8.. / 0 1^5 / 0^5 1^3.
- fl.py (400 long hx4-grammar starts x 3000 steps, head position vs the level's original tape end): 9 flips, 5 mid-tape,
  all early in a level (macro step ~28-34) with digits 0 1^5 / 0 1^6, i.e. inside the nest's own fuel words(ks). 0 X nests.
- So "flips only at the end" is false; an early flip puts the level into the r = 0 phase while it is still eating fuel,
  and whether the phase's first all-odd C lands at the old front (possibly X) is exactly the fuel race (13f, route 1).
  The recursion attack reduces to the race lemma.

## session 16s: race lemma, timing view (closure/ls/par.py, par2.py)
- Sharper statement: an X front lasts one C step (C|X -> PC -> Xw -> C|W1...), so an X-front nest needs the r = 0 phase's
  overflow (a left-end event, timed exactly by proc: times like 2^(j+1)-1, 2^(j+2)a-1) to land on that one step.
- Raw C-step counts mod 2/4/8 since the last left-end event don't separate X fronts from left-end events (par.py).
- par2.py (300 hx4 starts x 3000 steps): ~3,200 X-front C states; only 13 are in an r = 0 phase, and none of those has a
  left-end event at distance 0. Left-end events AT an X front: 63, all r = 3 (restart / flip / r+6), so flips do happen at X fronts.
  Distances from an X front to the next left-end event are 0 or odd (1,3,5,...,19) in this sample.
- Next idea: the right clock is proc's step count (walk steps append digits), not raw C steps; compute, at each flip, the exact
  proc overflow time of the new list 0^(2i+1) 1 U(...) together with the walk digits appended per fuel word, and compare with
  the C-step index of the next X front. Needs rlproc.partial-style bookkeeping (session 13d) for the walk's appended digits.

## session 16t: a parity mechanism for "no X-front nest" (closure/ls/ph.py, ph2.py, rph.py, tr3.py)
- Distinguish all-odd OUTPUT at an X front (harmless: Xw turns X0 into a W1 front, the nest happens one C step later at a W front)
  from all-odd INPUT at an X front (the nest we must exclude).
- ph2.py (2,400 hx4 starts x 3000 steps): 46 r = 0 phases (flip -> nest). Fronts inside phases: only W1.word, X, end W1
  (plus W4/W7 = Xw of X_j). Typical long phase: flip at a W1.W2 front, then C fronts alternate X (odd steps) / W1.W2 (even),
  digits change only by C steps (the bare W1 route and Xw keep digits). 15/15 X-front states have parity opposite to the nest step.
- Mechanism: at a flip the list is 0^(2i+1) 1 U(F); by Lemmas O/R of proof_proc.md the time to all-odd is 2^(i+1)-1 or
  2^(i+2)a-1: ODD. Counting the flip as step 0 (at a W1.word front), all-odd output happens at an odd step = an X front,
  so the all-odd input (nest) is at an even step = a W front. Appended trailing 1s (Aw) are inert (Lemma Tail) and don't shift it.
- The crafted X nests of 16q/ex3 break exactly the hypotheses: phase start at a W1.W1 front (Yg meets 0001, no X step) followed by
  W2.H2 (Aw's H rule makes an X out of an H), or at a W2.X0 front (Aw + Xw before the first C shifts the parity by one).
- Real run from blank (rph.py): the one flip in 15k macro steps happens at the tape END (front W1, |ds| = 2182), as the race
  picture says; the phase then lives in the end region where no X exists.
- Candidate Parity Lemma: in every reachable r = 0 phase, (a) the flip is at a W1.word or end front, (b) until the nest the fronts
  are only X / W1.word alternations, end W1 and Xw images, with no zero appends. Then (O/R oddness) no X-front nest. (a)/(b) are
  local tape conditions near the flip front, much weaker than W or L*; still need a proof that real tapes satisfy them.

## session 16u: the parity invariant, tested (closure/ls/ph3.py, fpar.py, inv.py)
- ph3 (8,000 hx4 level starts x 3000 steps): 132 r = 0 phases, 0 parity breaks, 0 X-front nests. Flip fronts: end W1 (phases of
  exactly 2^k C steps: Lemma O), W1.W_n (n = 2,3,5,8,11,13), W4.W1, W6.W1, W7.W2, one junk W1.X4 (nest at a non-X junk front).
  W_{3k+1}.W_{>=2} acts like W1.word (PC appends 0^(2k), Yg, then C at X).
- Parity formula (from the proved one-pass theorem): proc time T(S) mod 2 = number of digits processed with x2 = 0 while the
  suffix result S1 is all 1s (every other case adds an even amount). fpar.py computes T mod 2 and inc in linear time with
  1-run counts capped (they only matter for a, which only enters even terms); matches fastproc on 5,000 random lists.
- inv.py: at every C state of an r = 0 phase that is NOT in the end region, T(ds) is odd <=> the front is X:
  409 states (X 198, W1.W2 159, W4/W7/W10/W12 fronts, W1.W1 4, W1.X0 1, ...) all ok; exceptions only at end fronts
  (W1 end / W2 end, where no X can come) and one junk front. This invariant implies no X-front nest (nest = T = 0 at the front).
- Not automatic: appending 0^(2k) flips T's parity for ~54% of random lists (independent of k >= 1), so preservation across
  W_{3k+1} walks needs the phase list shape. Next: enumerate the transition types between consecutive C states of a phase
  (X -> W_{j+1}.., W1.W_n -> X, W_{3k+1}.W_n -> X, W1.W1 -> W_{>=2}, ...) and prove T-parity vs front for each, plus the start.

## session 16v: transitions, and the flip front is what matters (closure/ls/trn.py, mut.py, syn.py)
- trn.py (all phases of 16u): every C step lowers T(ds) by exactly 1 (11,582/11,582); between consecutive non-end C steps of a phase
  NO digits are appended; front moves are only X_j -> W_(j+1).. (Xw) and W1.W_n -> X_(n-2) (bare PC/Yg). Other fronts
  (W1.W1, W_(j+1) for j >= 1, W2.W1) occur only as the nest step.
- mut.py: 40 real flip states; keep the first m tokens of the tape, randomise the rest (hx4-like tail): m >= 1 -> 0 X-front nests
  in ~1,000 trials; m = 0 (random front, often X) -> 12 X-front nests. So only the flip's own front token matters.
- syn.py: synthetic flips (C, r = 3 mod 6, ds = b.odd^n with b in {2,4,6}) at front W_n, random tail, 4,000 trials:
  n not = 2 mod 3: 0 X-front nests (all unfinished runs sit in the end region); n = 2 mod 3: X-front nests exist (e.g. ds [2] at W2).
- Candidate split: (A) flips never happen at an X front, nor at a W_(3k+2) front followed by more tape;
  (B) a flip at a W_n front with n not = 2 mod 3 never leads to an X-front nest, whatever the tape after (finite case analysis
  over the walk of W_n, then the parity invariant). Caveat: ex4's exhaustive short tapes do have flips at W2.W1 / W5.W1 fronts,
  but only right before the tape end (harmless there). (A) is again a backward-chain question: e.g. a W2 front comes from
  Yg's '00' branch after a bare W1 . W1 route.

## session 16w: lemma (B), first pieces (closure/ls/exB.py)
- Flip output is D0 = 0^(2i+1) 1 U(F) where F = the flip's odd tail (stepD([0]^(2i+1),0,ks) = 0^(2i+1) . 1 . U(F)), so by
  Lemmas O/R T(D0) = 1, 2^(i+1)-1 or 2^(i+2)a(F)-1: always odd.
- After the flip the PC walks the flip front W_n:
  n = 1, next W_m (m >= 2): bare Yg, C at X_(m-2), digits D0: T odd at an X front (invariant holds).
  n = 1, next W1: Yg meets '00', C at a W_(>=2) front with T odd (invariant fails locally; data: such phases still nest at W).
  n = 3k+1 (k >= 1): Yg with D0 . 0^(2k): T(D0 0^(2k)) is odd for all D0 of flip shape (20,000 random D0, k = 1..3), C at X: ok.
  n = 3k: Dp with D0 . 0^(2k-1): T odd as well, but the next C front is W_(m+1) (m = size of the next word), not X, so the
  invariant has to be stated per front class, not just X vs non-X.
- exB.py, bounded exhaustive check: flips C(r = 3, [b] + F), b in {2,4}, F in {1,3,5}^(<=4), front W_n with n in {1,3,4,6,7},
  every grammar tape of <= 3 further tokens (W1..W8, X0..X3 after W = 2 mod 3, H1..H3 after W2, END), 1000 macro steps:
  0 X-front nests, 0 halts (1,933 nests elsewhere, 1,315 flip-backs; most leaves cut at depth 3 while the phase still runs).
- A proof of (B) needs parity identities T(L . A) vs T(L) for the append patterns A of each walk, on the class of mid-phase
  lists L = (proc steps of D0 with earlier appends); fpar's right-to-left state (inc, all-ones/first digit of S1) is the natural
  transducer for that. Not done.

## session 16x: lemma (B) is false for general tapes (closure/ls/cls.py, cx.py)
- cls.py (synthetic flips at W_n fronts, n not = 2 mod 3, random tails): the "T odd <=> X front" map fails off the W2-alternation
  regions (69 X fronts with even T), and W1.W2 fronts carry both parities. So parity is not the general mechanism; at X fronts
  reached through zero appends the list simply ends in 0 (never all-odd).
- Exact reduction: an X-front nest needs a C with T_rem = 1 (all-odd output next) at a front whose walk to the next C is
  (Aw over W2)* + bare W1 + Yg '010' (no zero appended); so it is T_rem = 1 at such fronts that must be excluded.
- cx.py: flips C(3, [2|4] 1^q) at a W1 front followed by 4 tokens from {W1,W2,W4,W5,H1,H2,X0} then W2^3 W1:
  150 X-front nests out of ~19k, e.g. [2] with W1 . W1 W1 H1 W1, W1 . W1 W1 W5 X0, W1 . W1 W2 H2 W1 (the last one is hx4-grammar legal).
  So (B) fails; whether X-front nests occur depends on tape adjacencies such as W1.W1 and W2.H_p near the flip, i.e. on the
  joint (digits, tape) structure that only the recursion controls. Same wall as 14r-14t, 16o, 16q.
- What survives as proved math: the parity formula for proc times, and "a flip's output 0^(2i+1) 1 U(F) has odd proc time".
