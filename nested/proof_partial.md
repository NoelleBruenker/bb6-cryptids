# Exact partial runs: the Tail lemma and the Level (binary readout) lemma

Setting: counter lists S (left boundary absorbing), one step acts on the rightmost even digit.
partial(S, b) = (state after exactly b steps, total increment delivered to the left), for 0 <= b < T(S).
The recursion for partial (pop the first digit x, run the suffix, then the x-step, then recurse) follows
directly from the definition of a step plus the proved proc recursion (proof_proc.md); what was missing
was a way to handle runs whose length is a tower number. Two lemmas close that gap.

## Lemma Tail
For any S and any N >= 0: partial(S·1^N, b) = (partial(S, b).state · 1^N, same increment), and
proc(S·1^N) = (T(S), i, S'·1^N).

Proof. A step acts on the rightmost even digit x and rewrites every odd digit 2k+1 to its right as 0^(2k) 1.
For a trailing 1 (k = 0) that is the identity, and trailing 1s never change which digit is the rightmost even
one. So the 1^N block is never read and never changed. ∎

## Lemma Level
Let Q be a list (no trailing 1s) such that, with A := T(Q) + 1,
 (P1) A = 2^α is a power of 2,
 (P2) proc(1·Q) = (2A − 1, 1, V·1^m1) with V all odd, not all 1s, and a(V) = A/2
      (a = fold multiplier from proof_proc.md),
 (P3) U(V) = Q·1^e with e >= 1.
Then for all j >= 1: proc(1^j Q) = (A·2^j − 1, 1, P_j) with P_j = 1^(j−1)·V·1^(m_j), m_j = m1 + A(2^(j−1) − 1).
And for j >= 2 and 0 <= b < A·2^j − 1, write β_m := bit (α+m−1) of b (m = 2..j), b1 := b mod 2A, and
F1 := partial(1·Q, b1) if b1 < 2A − 1, else (P_1, 1). Then

  partial(1^j Q, b) = ( d_j d_(j−1) … d_2 · F1.state · 1^tail ,  β_j )

with d_m = 1 − β_m + β_(m−1) for m >= 3, d_2 = 1 − β_2 + F1.inc, and
tail = (number of m in 2..j with β_m = 1)·(e + m1 − A) + (b − b1)/2.

Proof sketch.
(i) proc part, induction on j. Prepending x = 1 to 1^(j−1) Q whose proc has increment 1 gives x2 = 2, the
"x2 = 2j+2 with j = 0, S1 not all ones" case of the proc recursion: T grows by 4a(S1), the increment is 1, the
output is 1·S1·1^(2a). Since S1 = P_(j−1) = 1^(j−2) V 1^m, and each leading 1 contributes k'+1 = 1 to log2 a, we have
a(S1) = 2^(j−2)·a(V) = A·2^(j−3), so 4a(S1) = A·2^(j−1) and T_j = T_(j−1) + A·2^(j−1), which with T_1 = 2A − 1 gives A 2^j − 1.
(ii) partial part. Let T_k := A 2^k − 1. With x = the leftmost 1 and the suffix 1^(j−1) Q:
 - if b < T_(j−1): the suffix is still running, the leftmost digit only gets the suffix's increment:
   state = (1 + inc)·partial(1^(j−1)Q, b).state, increment 0.  [this is β_j = 0]
 - if b = T_(j−1): state = 2·P_(j−1).
 - if b > T_(j−1): the suffix finished (leftmost digit 1+1 = 2), one more step turns the 2 into 0·1 and
   applies U to everything to its right, delivering +1 to the left: the list is
   0 · 1 · U(1^(j−2) V 1^m) = 0 · 1^(j−1) · Q · 1^(e + m_(j−1) + 1 − 1), using (P3) and U(1) = 1.
   The 0 then waits while 1^(j−1) Q runs (its increment 1 makes it odd, so it never fires within this run,
   and T(0·1^(j−1)Q) = T_(j−1)). So state = (0 + inc)·partial(1^(j−1)Q, b − A 2^(j−1)).state · tail-ones,
   with increment 1 to the left.  [this is β_j = 1, and b − A 2^(j−1) clears that bit]
 Unrolling down to the 1·Q level (j = 1) gives exactly the digit, increment and tail formulas; the tail
 ones from each β = 1 level sit to the right of everything else, by Lemma Tail. ∎

So a partial state is a direct "readout" of b's binary: a 2 where b's bits go 0→1 (reading downward), a 0 where
they go 1→0, and 1s elsewhere. For tower-number b, the binary of b is a short list of runs, so the readout is
a short run-length list.

## Checks
- Level lemma vs the plain recursion: 2440 random (Q, j, b) with ints, 0 bad (pexactH.py main).
- Bit-run extraction of tower numbers: 363 random tower numbers, runsval(bitruns(b)) == b, 0 bad.
- Real trajectory: with ALL extrapolation switched off (USE_PEX=False, and proc is the proved rproc,
  'extrap' count 0), the simulator reproduces the earlier trajectory exactly through cycle 9.
- Every partial result in cycles 0–6 also passes the independent Φ certificate (Φ(S) − Φ(S') = b), 0 bad.

Preconditions (P1)–(P3) are checked per Q with exact arithmetic before the lemma is used; if they fail the
code falls back to the plain recursion (never to extrapolation).
