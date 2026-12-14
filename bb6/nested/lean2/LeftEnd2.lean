import LeftEnd
import NestRules
import NestRules2

/-!
# A nest starting with any odd first digit

`lend_nest` needed the first digit to be 1.  With first digit `2k+1` the start is the same run of the head
(`nest_start_k`, for all `j` and `k`), and the passed part of the first digit is left as `0 (1 0)^(3k+1)` right of
the new phase-Y end.  Checked by Lean's kernel.
-/

namespace H115779

open TM

theorem raw_six (j : Nat) : raw (6 * j + 6) =
    cons true (cons true (cons true (cons true (cons true (cons true (rep j [true, true, true, true, true, true] blank)))))) := by
  rw [raw, show 6 * j + 6 = 6 + 6 * j by omega, app_ones_add, show 6 * j = 6 * j + 0 by omega, app_ones_six]; rfl

theorem zeros_raw3 (j : Nat) : enc (List.replicate (2 * j + 1) 0) (raw 3) =
    app [true, true, false] (rep j [true, true, false, true, true, false] (cons true (cons true (cons true blank)))) := by
  rw [show List.replicate (2 * j + 1) 0 = [] ++ List.replicate (2 * j + 1) 0 from rfl, enc_zeros,
    show 2 * j + 1 = 1 + 2 * j by omega, rep_add, rep_mul2]; rfl

/-- **Nest start, first digit `2k+1`.** -/
theorem lend_nest_k (j k : Nat) (ks : List Nat) (T : Tape) :
    steps (lcost (k :: ks) + (20 * j + 26)) ⟨enc (odds (k :: ks)) (raw (6 * j + 6)), cons false T, .D⟩ =
      some (Yg (raw 3) (List.replicate (2 * j + 1) 0)
        (cons false (cons true (cons false (rep k [true, false, true, false, true, false] (modR ks T)))))) := by
  have h1 := left_pass (raw (6 * j + 6)) (k :: ks) [] T
  rw [List.nil_append] at h1
  have h2 := nest_start_k j k (modR ks T)
  have e1 : (⟨enc [] (raw (6 * j + 6)), cons false (modR (k :: ks) T), .D⟩ : Config) =
      ⟨cons true (cons true (cons true (cons true (cons true (cons true (rep j [true, true, true, true, true, true] blank)))))),
        cons false (cons false (cons false (cons true (cons false (cons true (cons false
          (rep k [true, false, true, false, true, false] (modR ks T)))))))), .D⟩ := by
    show (⟨raw (6 * j + 6), cons false (cons false (cons false (rep (3 * k + 2) [true, false] (modR ks T)))), .D⟩ : Config) = _
    rw [raw_six, rep_3k2]; rfl
  rw [e1] at h1
  unfold Yg; rw [zeros_raw3]
  exact steps_seq trans h1 h2

/-- **Nest start, any digits**: if every digit is odd (or there are none) and the leftmost block is `1^(6j+6)`, a
nest starts whatever the first digit; it only needs `0 0 1` right of the left pass. -/
theorem lend_nest_any (j : Nat) (ks : List Nat) (T R : Tape)
    (hT : modR ks T = cons false (cons false (cons true R))) :
    steps (lcost ks + (20 * j + 26)) ⟨enc (odds ks) (raw (6 * j + 6)), cons false T, .D⟩ =
      some (Yg (raw 3) (List.replicate (2 * j + 1) 0) R) := by
  have h1 := left_pass (raw (6 * j + 6)) ks [] T
  rw [List.nil_append, hT] at h1
  have h2 := nest_start_any j R
  have e1 : enc [] (raw (6 * j + 6)) =
      cons true (cons true (cons true (cons true (cons true (cons true (rep j [true, true, true, true, true, true] blank)))))) :=
    raw_six j
  rw [e1] at h1
  unfold Yg; rw [zeros_raw3]
  exact steps_seq trans h1 h2

end H115779
