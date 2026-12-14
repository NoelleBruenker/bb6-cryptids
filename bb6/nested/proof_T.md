# Closed form for the counter's overflow time T (proved)

Setting: a list S of naturals. One counter step: take the rightmost even digit x (everything to its right, τ, is odd).
Every odd digit 2k+1 in τ becomes 0^(2k) 1 (call this U(τ)).
* If x = 0, x disappears and its left neighbour y gets +2.
* If x = 2k ≥ 2, x becomes 0^(2k−1) 1 and y gets +1.
If x is the leftmost digit, the increment goes into an absorbing left boundary.
T(S) = the number of steps until all digits are odd (this is `memo.proc(S)[0]`: the inner counter's time to its next left-end event).

## The automaton
Everything here is defined syntactically, with no reference to T. Read S right to left with a state in {E, Z, W}, starting in E.
Each suffix X gets a map (s; m, c) by composing the table below. For a prefix P and a state s, Φ_s(P) is the value you get by folding P
right to left starting in state s, then evaluating at the empty prefix with base values Φ_E() = 0, Φ_Z() = 1, Φ_W() = 2.
Then Φ(P·X) = m·Φ_s(P) + c whenever X has map (s; m, c), and Φ(S) := Φ_E(S).
(Intuition only: Φ_Z(P) will turn out to be T(P 0) and Φ_W(P) to be T(P 2). Nothing below uses that.)
Prepending digit x to a suffix in state s:

| state | x = 1 | x = 0 | x = 2k ≥ 2 | x = 2k+1 ≥ 3 |
|---|---|---|---|---|
| E | E; 1, 0 | Z; 1, 0 | W; 2^(k−1), 0 | Z; 2^k, −2^k |
| Z | Z; 2, −1 | W; 1, 1 | W; 2^k, 1 | Z; 2^(k+1), 1 − 2^(k+1) |
| W | W; 2, 2 | Z; 2, 0 | Z; 2^(k+1), 2 − 2^(k+1) | W; 2^(k+1), 2 |

(The x = 1 and x = 0 columns are just the k = 0 cases of the general Z/W rules.) Maps compose: if X has (s; a, b) and x in state s gives (s'; m, c), then xX has (s'; a·m, a·c + b).
Φ(S) := the composed map's value on the empty prefix.

**Theorem.** T(S) = Φ(S) for every list S.
(Also checked numerically: Φ = T on ~3,000 random lists, and Φ(S) = 1 + Φ(step S) on 156,657 random steps, 0 bad: `tform.py`, `tform3.py`.)

## Proof
**Positivity (of Φ-values).** For any P: Φ_E(P) ≥ 0, Φ_Z(P) ≥ 1, Φ_W(P) ≥ 2. This holds on the empty P, and each table entry maps these bounds to themselves
(e.g. Φ_E(P 2k+1) = 2^k (Φ_Z(P) − 1) ≥ 0, and Φ_W(P 2k) = 2^(k+1)(Φ_Z(P) − 1) + 2 ≥ 2). This is pure induction on |P|, no T involved.

**U-lemma.** Let τ be all odd.
(a) If τ is all 1s, its map is (E; 1, 0) and U(τ) = τ.
(b) Otherwise τ has map (Z; a, −a) and U(τ) has map (W; a/2, a − 1), with a a power of 2 that is at least 2.

Proof of (b), by induction on prepending an odd digit d = 2k+1:
* τ all 1s and d ≥ 3: dτ has (Z; 2^k, −2^k). U(dτ) = 0^(2k) 1 τ. Prepending the 1 leaves (E; 1, 0). The zeros then give, after m of them:
  (Z; 2^j, 2^j − 1) for m = 2j+1, and (W; 2^(j−1), 2^j − 1) for m = 2j. At m = 2k that's (W; 2^(k−1), 2^k − 1) ✓.
* τ = (Z; a, −a): dτ has (Z; a·2^(k+1), −a·2^(k+1)) ✓. U(dτ) = 0^(2k) 1 U(τ). Prepending the 1 in W gives (W; a, 2a − 1).
  Each pair of zeros then gives (W; 2^j a, 2^(j+1) a − 1), so 2k zeros give (W; 2^k a, 2^(k+1) a − 1) ✓.

**Φ = 0 on all-odd lists.** All 1s: Φ = Φ_E() = 0. Otherwise: Φ = a·1 − a = 0.

**Φ drops by exactly 1 per step.** Write S = P y x τ, where x is the rightmost even digit and y (if any) is its left neighbour.
The step only changes y x τ. So it's enough that the map of y x τ before and after the step lands in the same state with the same multiplier,
and with a constant exactly 1 larger before. The rest of the prefix is then folded identically. (Without a y, compare values directly.)
The cases, with the U-lemma giving the maps of τ and U(τ):

| τ | x | y | before | after |
|---|---|---|---|---|
| all 1s | 0 | 2j | (W; 2^j, 1) | y+2: (W; 2^j, 0) |
| all 1s | 0 | 2j+1 | (Z; 2^(j+1), 1 − 2^(j+1)) | (Z; 2^(j+1), −2^(j+1)) |
| all 1s | 0 | none | 1 | 0 |
| all 1s | 2k | 2j | (Z; 2^(k+j), 2^(k−1)(2 − 2^(j+1))) | y+1 in Z after (Z; 2^(k−1), 2^(k−1) − 1): constant 1 smaller |
| all 1s | 2k | 2j+1 | (W; 2^(k+j), 2^k) | (W; 2^(k+j), 2^k − 1) |
| all 1s | 2k | none | 2^k | 2^k − 1 |
| (Z; a, −a) | 0 | 2j | (Z; a 2^(j+1), a(2 − 2^(j+1))) | from (W; a/2, a − 1), y+2: (Z; a 2^(j+1), 2a − a 2^(j+1) − 1) |
| (Z; a, −a) | 0 | 2j+1 | (W; a 2^(j+1), 2a) | (W; a 2^(j+1), 2a − 1) |
| (Z; a, −a) | 0 | none | 2a | 2a − 1 |
| (Z; a, −a) | 2k | 2j | (Z; a 2^(k+j+1), a 2^k (2 − 2^(j+1))) | after 0^(2k−1) 1 U(τ) = (Z; 2^k a, 2^k a − 1), y+1: constant 1 smaller |
| (Z; a, −a) | 2k | 2j+1 | (W; a 2^(k+j+1), a 2^(k+1)) | (W; same, a 2^(k+1) − 1) |
| (Z; a, −a) | 2k | none | a 2^(k+1) | a 2^(k+1) − 1 |

(Before the step, x τ has map (Z; 1, 0) or (W; 2^(k−1), 0) when τ is all 1s, and (W; a, 0) or (W; a 2^k, 0) when τ has map (Z; a, −a).)

**Conclusion.** Φ ≥ 1 on any list that isn't all odd: its rightmost even digit lands in Z or W with multiplier ≥ 1 and constant 0,
and positivity covers the rest. So Φ is a natural number that drops by exactly 1 per step and is 0 exactly on all-odd lists. The run therefore stops, after exactly Φ(S) steps, i.e. T(S) = Φ(S). Only here does T enter. ∎

## Consequences
* **Affine law (proved):** a run of n ones prepended in state Z gives Φ ↦ 2^n (Φ − 1) + 1, and in state W it gives Φ ↦ 2^n (Φ + 2) − 2.
  So T(P [1]^n Q) is affine in 2^n, which is the extrapolation rlproc uses for T.
  (The extrapolation of the *output state* and the *inc*, which rlproc also uses, is still only empirically checked.)
* T is computable in O(#runs) arithmetic even when block lengths are tower numbers. A run [d]^m also has a closed form,
  as a composition of one 2×2 affine map applied m times.
* The parity of the total inc is just the final state (Z = even, W = odd), which matches the 3 "interface classes" seen in `iface2.py`.

## Corollary (doubling law for the last stretch), proved from the automaton
For any prefix P and m >= 0:  T(P 1^m 2) = (T(P 2) + 2) * 2^m - 2.
Proof: reading right to left, the digit 2 (k=1) in state E goes to W with map v -> v. Each 1 in state W is
(W; 2, 2), i.e. v -> 2v + 2. So T(P 1^m 2) = f^m(Phi_W(P)) with f(v) = 2v+2, f^m(v) = 2^m (v+2) - 2, and
T(P 2) = Phi_W(P). QED. (Same argument gives the session-12 doubling laws for 2e and 0 endings.)
