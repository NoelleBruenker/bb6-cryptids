import HwRules2
import MacroMisc

/-! # The half-word rules of `HwRules2` on `Aw`/`Cw`/`enc` (macro form). Checked by Lean's kernel. -/

namespace H115779
open TM

theorem hw0_left (q : Nat) (L : Tape) (ds : List Nat) :
    (cons true (cons true (cons false (cons true (rep q [true, false, true, true, false, true] (cons true (cons true (cons true (cons true (cons false (enc ds L))))))))))) =
      enc (ds ++ [1] ++ List.replicate (2 * q + 1) 0) L := by
  have r1 := rep_rotate q [true] [true, false, true, true, false, true] [true, true, false, true, true, false] rfl
    (cons true (cons true (cons true (cons true (cons false (enc ds L))))))
  have rr : rep (2 * q + 1) [true, true, false] (enc (ds ++ [1]) L) =
      app [true, true, false] (rep q [true, true, false, true, true, false] (enc (ds ++ [1]) L)) := by
    rw [rep_succ, rep_mul2]; rfl
  rw [enc_zeros, rr, enc_snoc]
  show cons true (cons true (cons false (app [true] (rep q _ _)))) = _
  rw [r1]; rfl

theorem h1_left (j : Nat) (L : Tape) (ds : List Nat) :
    rep j [true, true, false, true, true, false] (cons true (cons true (cons true (cons true (cons true (cons true (cons true (cons true (cons false (enc ds L)))))))))) = enc (ds ++ [2] ++ List.replicate (2 * j) 0) L := by
  rw [enc_zeros, rep_mul2, enc_snoc]; rfl

/-- Aw at `H_{3q+3}` then `0 0 1 0 1 0`: C with `X`. -/
theorem aw_hw0_w_enc (q : Nat) (L : Tape) (ds : List Nat) (R : Tape) :
    steps (8 * q + 19) (Aw L ds (cons false (rep (q + 1) W6 (cons false (cons false (cons true (cons false (cons true (cons false (R)))))))))) =
      some (Cw L (ds ++ [1] ++ List.replicate (2 * q + 1) 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons false (R))))))))) := by
  have h := aw_hw0_w 0 q (enc ds L) R
  rw [hw0_left] at h; exact h

/-- Aw at `H_{3q+3}` then `0 0 1 0 0 0`. -/
theorem aw_hw0_w1_enc (q : Nat) (L : Tape) (ds : List Nat) (R : Tape) :
    steps (8 * q + 19) (Aw L ds (cons false (rep (q + 1) W6 (cons false (cons false (cons true (cons false (cons false (cons false (R)))))))))) =
      some (Cw L (ds ++ [1] ++ List.replicate (2 * q + 1) 0) (cons false (cons false (cons true (cons false (cons true (cons false (cons false (R))))))))) := by
  have h := aw_hw0_w1 0 q (enc ds L) R
  rw [hw0_left] at h; exact h

/-- Aw at `H_1`, `W_1`, then a word `0 0 1 0 1 0 ...`: digit 2. -/
theorem aw_h1_w1_enc (L : Tape) (ds : List Nat) (R : Tape) :
    steps 17 (Aw L ds (cons false (cons true (cons false (cons false (cons false (cons true (cons false (cons false (cons false (cons true (cons false (cons true (cons false (R))))))))))))))) = some (Cw L (ds ++ [2]) (cons false (cons false (cons true (cons false (cons true (cons true (cons false (R))))))))) := by
  have h := aw_h1_w1 0 (enc ds L) R
  have e : (cons true (cons true (cons true (cons true (cons true (cons true (cons true (cons true (cons false (enc ds L)))))))))) = enc (ds ++ [2]) L := by rw [enc_snoc]; rfl
  rw [e] at h; exact h

/-- Aw at `H_1` then `W_{3j+3}` then a word. -/
theorem aw_h1_w0_enc (j : Nat) (L : Tape) (ds : List Nat) (R : Tape) :
    steps (8 * j + 20) (Aw L ds (cons false (cons true (cons false (cons false (cons false (rep (j + 1) W6 (cons false (cons false (R)))))))))) =
      some (Cw L (ds ++ [2] ++ List.replicate (2 * j + 1) 0) (cons false (cons false (cons true (cons false (R)))))) := by
  have h := aw_h1_w0 j 0 (enc ds L) R
  have e : (cons true (cons true (cons false (rep j [true, true, false, true, true, false] (cons true (cons true (cons true (cons true (cons true (cons true (cons true (cons true (cons false (enc ds L)))))))))))))) =
      enc (ds ++ [2] ++ List.replicate (2 * j + 1) 0) L := by
    rw [enc_zeros, rep_succ, rep_mul2, enc_snoc]; rfl
  rw [e] at h; exact h

/-- Aw at `H_1` then `W_{3j+4}` then `W_{m+2}`. -/
theorem aw_h1_wq1_enc (j : Nat) (L : Tape) (ds : List Nat) (R : Tape) :
    steps (8 * j + 25) (Aw L ds (cons false (cons true (cons false (cons false (cons false (rep (j + 1) W6 (cons true (cons false (cons false (cons false (cons true (cons false (cons true (cons false (R)))))))))))))))) =
      some (Cw L (ds ++ [2] ++ List.replicate (2 * (j + 1)) 0) (cons false (cons false (cons true (cons false (cons true (cons true (cons false (R))))))))) := by
  have h := aw_h1_wq1 j 0 (enc ds L) R
  rw [h1_left] at h; exact h

/-- Aw at `H_1` then `W_{3j+1}` then `W_1`. -/
theorem aw_h1_wq1_w1_enc (j : Nat) (L : Tape) (ds : List Nat) (R : Tape) :
    steps (8 * j + 17) (Aw L ds (cons false (cons true (cons false (cons false (cons false (rep j W6 (cons true (cons false (cons false (cons false (cons true (cons false (cons false (cons false (R)))))))))))))))) =
      some (Cw L (ds ++ [2] ++ List.replicate (2 * j) 0) (cons false (cons false (cons true (cons false (cons true (cons false (cons false (R))))))))) := by
  have h := aw_h1_wq1_w1 j (enc ds L) R
  rw [h1_left] at h; exact h

/-- Aw at `H_1` then `W_{3j+1}` then blank. -/
theorem aw_h1_wq1_end_enc (j : Nat) (L : Tape) (ds : List Nat) :
    steps (8 * j + 15) (Aw L ds (cons false (cons true (cons false (cons false (cons false (rep j W6 (cons true (cons false (blank)))))))))) =
      some (Cw L (ds ++ [2] ++ List.replicate (2 * j) 0) (cons false (cons false (cons true (cons false (blank)))))) := by
  have h := aw_h1_wq1_end j (enc ds L)
  rw [h1_left] at h; exact h

/-- Aw over a run `(1 0 1 0 1 0)^k`: `2k` zero digits. -/
theorem aw_arun_enc (k : Nat) (L : Tape) (ds : List Nat) (R : Tape) :
    steps (8 * k) (Aw L ds (rep k W6 R)) = some (Aw L (ds ++ List.replicate (2 * k) 0) R) := by
  have h := aw_arun k (enc ds L) R
  have e : cons true (rep k [true, true, false, true, true, false] (cons true (cons true (cons false (enc ds L))))) =
      t3 (cons false (enc (ds ++ List.replicate (2 * k) 0) L)) := by
    rw [enc_zeros, rep_mul2]
    have r := rep_rotate k [true, true, false] [true, true, false, true, true, false] [true, true, false, true, true, false]
      rfl (enc ds L)
    show cons true (rep k _ (app [true, true, false] (enc ds L))) = _
    rw [← r]; rfl
  rw [e] at h; exact h

end H115779
