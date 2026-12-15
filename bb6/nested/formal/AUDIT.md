# Formalization audit: every step the checks use ↔ a Lean theorem

Machine M1 = 1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD--- . Lean files live in bbe `holdouts/<M1>/lean` (copies in `lean2/`).
Status: **L** = a kernel-checked Lean theorem states exactly this step; **L~** = Lean theorem exists at a different granularity
(sweep/core pieces) and still needs a wrapper theorem stating the macro step; **?** = not located yet.

## Python step function used by all checks: macro4.step (no raw TM anywhere; m4run.py disables the fallback)

| macro step (macro.py / macro2-4.py) | Lean |
|---|---|
| C, stop digit 0, Y nonempty → PC(stepD(Y,a+1,ks)) | L~ Inner.core_zero / Sweep.sweep_zero_gen |
| C, stop digit 2i+2, Y nonempty → PC | L~ Inner.core_even / Sweep.sweep_even_gen |
| C, first digit 0 → PC(r+6, rawD ks) | L~ LeftEnd.lend_raw_zero |
| C, first digit 2i+2 → PC(r+3, …) | L~ LeftEnd.lend_raw_even |
| C all odd, r=3 → carry | L~ LeftEnd.lend_carry3 |
| C all odd, r=6j+9 → carry | L~ LeftEnd.lend_carry9 |
| C all odd, r=6j+6, prefix 0001 → Yg nest | L~ LeftEnd2.lend_nest_any |
| PC/Aw word n≡2 → Aw (absorb) | L~ DpSweep.aw_fuel, Walk.walk_fuel, DpSweep.pc_w2 |
| PC/Aw word n≡0, next 0 → Dp | L~ DpSweep.aw_w3, pc_w3, Walk.walk_fuel_w3 |
| PC/Aw word n≡1, next 001 → Yg | L~ DpSweep.aw_w1, pc_w1, Walk.walk_fuel_w1 |
| PC/Aw word n≡1 (n>1), then blank → C 0010 | L HalfEnd.pc_f_end_enc |
| Aw, T blank → Q | L~ QEnd.aw_blank |
| Q → P (last digit d → d+1, 0) | L~ QEnd.q_sweep |
| P → C(ds, 0010) | ? (Nested.P_toCfg region) |
| Aw '01' + blank → C 001010101 | L HalfEnd.aw_h1_end_enc |
| Aw half-word H_{3q+2} + word → C | L HalfEnd.aw_half2_enc |
| Aw W1·H_h, h≡0 / ≡1 / ≡2 | L~ DpSweep.half0_enc / half1_enc / half2_enc |
| Aw 00101·1 → Xw | ? |
| PC 001 + blank → P | ? |
| Xw → C (001…) | L~ InnerRules2.x_word / x_inword |
| Dp → C (0010…) | L~ LeftRules.dp_left |
| Yg 00 → C 001010…  /  Yg 010 → C X | L~ InnerRules2.y_left_gen / LeftRules.y0_left |
| (H) Aw H_{3p+4} → Aw(+[1]+0^(2p+1)) | **L** HwEnd.aw_hw1_enc |
| (H1) Aw H_1·W_{3k+2} → Aw(+[2]+0^(2k)) | **L** HwEnd.aw_h1w2_enc |
| Aw W2^k → Aw(+1^k) (certificate acceleration) | **L** HwEnd.aw_w2run_enc |
| Aw H_{3q+3}·W_{n+2} → C(+[1]+0^(2q+1), X_n) and 6 more half-word cases | L (raw) HwRules2.* — enc wrappers still to write |
| 15 local window steps (≤1 cell left, ≤9 right) | L (raw) WinLocal.win_local_0..14 — macro-state re-reading still to write |
| pump lemma C(Y+[m,0], W3·W2·R) → C(Y+[m+2,0], W3·R) | ? (proved by hand in session 15; Lean wrapper to write) |

## Checks now running on macro4 with the raw TM disabled
front closure exact (0–2 words), 3 words, periodicity, windows j=0..3 with/without half-words, nestin, win2front: all pass.
Strict affine certificates on macro4: running (formal/ to be updated).

## Remaining formal pieces
1. Wrapper theorems for every L~ / ? row (macro config → macro config, on Aw/C/Dpw/Yg/Xw/enc).
2. A Lean `Macro` inductive (states as in macro.py) with `step` and a soundness theorem `steps n (toCfg s) = some (toCfg s')`.
3. The closure argument as a Lean invariant over symbolic token tapes (sizes as `rep k`), checked by `decide` on the 210-front automaton
   with rule names attached; windows as a finite list of parametric runs (the affine certificates become chains of parametric rules).
4. Initial segment (blank → first nest): a concrete `steps` computation (Blank.lean style).
