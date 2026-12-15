# Formalization audit: every step the checks use ↔ a Lean theorem

Machine M1 = 1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD--- . Lean files live in bbe `holdouts/<M1>/lean` (copies in `lean2/`).
Status (session 16e): every row is **L**; check with `lean/check_macro.sh` (LEAN_CACHE=off rebuild: ALL CHECKED).
**L** = a kernel-checked Lean theorem states exactly this step; **L~** = Lean theorem exists at a different granularity
(sweep/core pieces) and still needs a wrapper theorem stating the macro step; **?** = not located yet.

## Python step function used by all checks: macro4.step (no raw TM anywhere; m4run.py disables the fallback)

| macro step (macro.py / macro2-4.py) | Lean |
|---|---|
| C, stop digit 0, Y nonempty → PC(stepD(Y,a+1,ks)) | L MacroMisc.c_zero |
| C, stop digit 2i+2, Y nonempty → PC | L MacroMisc.c_even |
| C, first digit 0 → PC(r+6, rawD ks) | L MacroLeft.c_lend_zero |
| C, first digit 2i+2 → PC(r+3, …) | L MacroLeft.c_lend_even |
| C all odd, r=3 → carry | L MacroLeft.c_carry3 |
| C all odd, r=6j+9 → carry | L MacroLeft.c_carry9 |
| C all odd, r=6j+6, prefix 0001 → Yg nest | L MacroLeft.c_nest |
| PC/Aw word n≡2 → Aw (absorb) | L DpSweep.aw_fuel (fuel [k], walkD [k] = [1]++0^(2k)), DpSweep.pc_w2 (PC in hc form = IsPC) |
| PC/Aw word n≡0, next 0 → Dp | L DpSweep.aw_w3, pc_w3 |
| PC/Aw word n≡1, next 001 → Yg | L DpSweep.aw_w1, pc_w1 |
| PC/Aw word n≡1 (n>1), then blank → C 0010 | L HalfEnd.pc_f_end_enc |
| Aw, T blank → Q | L QEnd.aw_blank (= MacroMisc.aw_to_q) |
| Q → P (last digit d → d+1, 0) | L QEnd.q_sweep |
| P → C(ds, 0010) | L MacroMisc.p_to_c |
| Aw '01' + blank → C 001010101 | L HalfEnd.aw_h1_end_enc |
| Aw half-word H_{3q+2} + word → C | L HalfEnd.aw_half2_enc |
| Aw W1·H_h, h≡0 / ≡1 / ≡2 | L DpSweep.half0_enc / half1_enc / half2_enc (hc form; Aw = IsPC via WinMacro.aw_isPC) |
| Aw 00101·1 → Xw | L MacroMisc.aw_to_xw |
| PC 001 + blank → P | L MacroMisc.pc_to_p |
| Xw → C (001…) | L MacroMisc.xw_to_c |
| Dp → C (0010…) | L MacroMisc.dp_to_c |
| Yg 00 → C 001010…  /  Yg 010 → C X | L MacroMisc.yg_to_c_00 / yg_to_c_010 / yg_to_c_blank |
| (H) Aw H_{3p+4} → Aw(+[1]+0^(2p+1)) | **L** HwEnd.aw_hw1_enc |
| (H1) Aw H_1·W_{3k+2} → Aw(+[2]+0^(2k)) | **L** HwEnd.aw_h1w2_enc |
| Aw W2^k → Aw(+1^k) (certificate acceleration) | **L** HwEnd.aw_w2run_enc |
| Aw H_{3q+3}·W_{n+2} → C(+[1]+0^(2q+1), X_n) and 6 more half-word cases, + A-run acceleration | L HwEnd2.aw_hw0_w_enc, aw_hw0_w1_enc, aw_h1_w1_enc, aw_h1_w0_enc, aw_h1_wq1_enc, aw_h1_wq1_w1_enc, aw_h1_wq1_end_enc, aw_arun_enc |
| 15 local window steps (≤1 cell left, ≤9 right) | L WinMacro.yg_win0, xw_win2, xw_win11, dp_win12, pc_win5, pc_win8, pc_win{1,3,4,6,7,9,10,13,14} (PC with last digit d+1; Aw is PC with last digit 1, aw_isPC). Which (kind, rule) pairs occur: closure/wlmap.py |
| pump lemma C(Y+[m,0], W3·W2·R) → C(Y+[m+2,0], W3·R) | derived: C stop-0 → PC, PC word n≡0 → Dp, Dp → C (macro4 trace: C→PC→Dp→C); follows once those rows are L |

## Checks now running on macro4 with the raw TM disabled
front closure exact (0–2 words), 3 words, periodicity, windows j=0..3 with/without half-words, nestin, win2front: all pass.
Strict affine certificates on macro4 (MACRO2=1 STRICT=1 TMIN=5): j-families pass; three-axis 2,652 cert_ok; one/two-axis all 18 (j,h) jobs
cert_ok with 0 failures (certrun2x.py: families whose larger members need more look-ahead are branched on the next token, 129 such, all ok).

## Remaining formal pieces
1. ~~Wrapper theorems for every L~ / ? row~~ done (session 16e).
2. A Lean `Macro` inductive (states as in macro.py) with `step` and a soundness theorem `steps n (toCfg s) = some (toCfg s')`.
3. The closure argument as a Lean invariant over symbolic token tapes (sizes as `rep k`), checked by `decide` on the 210-front automaton
   with rule names attached; windows as a finite list of parametric runs (the affine certificates become chains of parametric rules).
4. Initial segment (blank → first nest): a concrete `steps` computation (Blank.lean style).
