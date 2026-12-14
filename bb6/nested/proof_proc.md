# Exact recursion for the inner counter's run to its next left-end event (proved)

Same setting as proof_T.md. proc(S) = (T, inc, F), where T is the number of steps until all digits are odd (with an absorbing left boundary),
inc is the total added to the boundary, and F is the final all-odd list. Code: `fastproc.fproc`.
Numeric check against step-by-step simulation (`memo.proc`): 5,943 random lists, 0 bad (T, inc and final list all equal).

## Definitions
For an all-odd list F that isn't all 1s, a(F) = 2^K. To get K, take F's rightmost digit that isn't a 1, say 2k+1: it adds k.
Every digit 2k'+1 to its left (1s included) adds k'+1. (This is the multiplier of F's map (Z; a, −a) in proof_T.md.)
So a(d·F') = 2^(k+1)·a(F') if F' isn't all 1s, and a(d·1^p) = 2^k for d = 2k+1 ≥ 3.

## Theorem (one-pass recursion)
proc(()) = (0, 0, ()). For S = x·S0, let (t1, i1, S1) = proc(S0) and x2 = x + i1. Then:
* **x2 odd:** (t1, 0, x2·S1).
* **x2 = 0, S1 all 1s:** (t1 + 1, 2, S1).
* **x2 = 0, S1 = d·F' not all 1s, a = a(S1):** (t1 + 2a, 2 + d, F'·1^a).
* **x2 = 2j+2, S1 = 1^p:** if j = 0, (t1 + 2, 3, 1^(p+1)); if j ≥ 1, (t1 + 2^(j+1), 1, (2j+1)·1^(p + 2^j)).
* **x2 = 2j+2, S1 not all 1s, a = a(S1):** (t1 + 2^(j+2)·a, 1, (2j+1)·S1·1^(2^(j+1)·a)).

There's no re-processing: one right-to-left pass, constant work per digit.

## Lemmas
proc's own recursion is: process S0, then if x2 is even take one step, which leaves S2 = 0^(x2−1) 1 U(S1) (or U(S1) when x2 = 0), and run proc(S2).
The theorem follows by induction on |S| once proc(S2) is known in closed form. These three lemmas give it.
Trailing 1s are inert (they never change and never send anything left), so they just ride along at the end of the output.

**Lemma O (all 1s).** proc(0^m 1^q) is:
* m = 0: (0, 0, 1^q)
* m = 1: (1, 2, 1^q)
* m = 2j, j ≥ 1: (2^(j+1) − 1, 2j+1, 1^(q + 2^j − 1))
* m = 2j+1, j ≥ 1: (2^(j+1) − 1, 0, (2j+1)·1^(q + 2^j − 1))

Proof, by induction on m, peeling the leftmost 0 against the suffix 0^(m−1) 1^q:
* m = 2: the suffix gives (1, 2, 1^q). Then x2 = 2: one step leaves 0·1^(q+1), which costs (1, 2, ·). Total (3, 3, 1^(q+1)) ✓.
* m = 2j+1: the suffix has inc 2j+1, so x2 is odd and the run stops ✓.
* m = 2j+2: the suffix has inc 0, so x2 = 0 and the 0 vanishes (+2 to the left). That leaves U((2j+1)·1^(q+2^j−1)) = 0^(2j) 1^(q+2^j),
  which costs (2^(j+1) − 1, 2j+1, 1^(q + 2^(j+1) − 1)). Total (2^(j+2) − 1, 2j+3, 1^(q + 2^(j+1) − 1)) ✓.

**Lemma R (re-entry).** F all odd, not all 1s, a = a(F). proc(0^m 1 U(F)) is:
* m = 2j: (2^(j+2)·a − 1, 2j+1, F·1^(2^(j+1)·a))
* m = 2j+1: (2^(j+2)·a − 1, 0, (2j+1)·F·1^(2^(j+1)·a))

**Lemma U.** F = d·F' all odd, not all 1s, a = a(F): proc(U(F)) = (2a − 1, d, F'·1^a).

Proof of R and U together, by induction on (|F|, m) lexicographically:
* **U from smaller cases.** U(F) = 0^(d−1) 1 U(F').
  - d = 1: this is R for F' with m = 0, and a = 2a' ✓.
  - d = 2k+1 ≥ 3 with F' not all 1s: this is R for F' with m = 2k, and a = 2^(k+1)a' ✓.
  - d ≥ 3 with F' = 1^p: this is O with m = 2k, q = p+1, and a = 2^k ✓.
* **R, m = 0.** proc(1·U(F)): by U the suffix gives (2a − 1, d, F'·1^a), so x2 = 1 + d = 2k+2. One step (+1 left) leaves 0^(2k+1) 1 U(F') 1^a.
  - F' not all 1s: R with m = 2k+1 gives (2^(k+2)a' − 1, 0, d·F'·1^(2^(k+1)a')). Since 2^(k+1)a' = a, the total is (4a − 1, 1, F·1^(2a)) ✓.
  - F' = 1^p (so d ≥ 3, k ≥ 1, a = 2^k): O with m = 2k+1 gives (2a − 1, 0, d·1^(p + 2a)). Total (4a − 1, 1, F·1^(2a)) ✓.
* **R, m = 1.** The suffix (R with m = 0) has inc 1, so x2 = 1 is odd. Result (4a − 1, 0, 1·F·1^(2a)) ✓.
* **R, m = 2j+1, j ≥ 1.** The suffix (m = 2j) has inc 2j+1, so x2 is odd ✓.
* **R, m = 2j+2.** The suffix (m = 2j+1) has inc 0, so the 0 vanishes. That leaves U((2j+1)·F·1^N) = 0^(2j) 1 U(F) 1^N.
  R with m = 2j gives (2^(j+2)a − 1, 2j+1, ·). Total (2^(j+3)a − 1, 2j+3, F·1^(2^(j+2)a)) ✓.

**Main theorem.** Induction on |S|, using the lemmas for proc(S2):
* x2 = 0: S2 = U(S1). That's S1 itself if S1 is all 1s, otherwise Lemma U.
* x2 = 2j+2: S2 = 0^(2j+1) 1 U(S1). That's Lemma O (q = p+1) if S1 = 1^p, otherwise Lemma R with m = 2j+1.
Adding the 1 step and the step's own inc (2 or 1) gives exactly the five cases. ∎

## What this buys
* The inner counter's run to its next left-end event is solved exactly and provably: time, carry-out and final list,
  in one pass over the list. That's the whole `proc` that rlproc was extrapolating. Runs of equal digits (e.g. [1]^n with n a tower number)
  can be summed in closed form from these cases, so rlproc's extrapolation for proc can be replaced by a proved formula.
* Still not covered: the state *partway* through a run (rlproc.partial, used for budgeted fuel stretches), and the left-end events
  and macro rules (msim2/symmac, which are TM-validated but not proved).
