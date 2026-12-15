import DpSweep
import HwRules

/-! # Half-word rules (H), (H1) and the W2-run acceleration on `Aw`/`enc`

(H)  `Aw L ds` facing `0 (10)^(3p+4) R` is `Aw L (ds ++ [1] ++ 0^(2p+1)) R`.
(H1) `Aw L ds` facing `0 1 0 0 0 (10)^(3k+2) R` is `Aw L (ds ++ [2] ++ 0^(2k)) R`.
(W2) `Aw L ds` facing `(0 0 1 0 1 0)^k R` is `Aw L (ds ++ 1^k) R`.
Checked by Lean's kernel. -/

namespace H115779
open TM

theorem aw_hw1_enc (p : Nat) (L : Tape) (ds : List Nat) (R : Tape) :
    steps (8 * (p + 1) + 3) (Aw L ds (cons false (rep (p + 1) W6 (cons true (cons false R))))) =
      some (Aw L (ds ++ [1] ++ List.replicate (2 * p + 1) 0) R) := by
  have h := aw_hw1 (p + 1) (enc ds L) R
  have e : cons true (cons true (rep (p + 1) [true, false, true, true, false, true]
      (cons true (cons true (cons true (cons true (cons false (enc ds L)))))))) =
      t3 (cons false (enc (ds ++ [1] ++ List.replicate (2 * p + 1) 0) L)) := by
    have r1 := rep_rotate (p + 1) [true] [true, false, true, true, false, true] [true, true, false, true, true, false] rfl
      (cons true (cons true (cons true (cons true (cons false (enc ds L))))))
    have rr : rep (2 * p + 1) [true, true, false] (enc (ds ++ [1]) L) =
        app [true, true, false] (rep p [true, true, false, true, true, false] (enc (ds ++ [1]) L)) := by
      rw [rep_succ, rep_mul2]; rfl
    rw [enc_zeros, rr, enc_snoc]
    show cons true (app [true] (rep (p + 1) _ _)) = _
    rw [r1]
    rfl
  exact h.trans (congrArg (fun l => some (⟨l, _, _⟩ : Config)) e)

theorem aw_h1w2_enc (k : Nat) (L : Tape) (ds : List Nat) (R : Tape) :
    steps (8 * k + 9) (Aw L ds (cons false (cons true (cons false (cons false (cons false (rep k W6 (cons true (cons false (cons true (cons false R))))))))))) =
      some (Aw L (ds ++ [2] ++ List.replicate (2 * k) 0) R) := by
  have h := aw_h1w2 k (enc ds L) R
  have e : cons true (cons true (cons true (cons false (rep k [true, true, false, true, true, false]
      (cons true (cons true (cons true (cons true (cons true (cons true (cons true (cons true
        (cons false (enc ds L)))))))))))))) =
      t3 (cons false (enc (ds ++ [2] ++ List.replicate (2 * k) 0) L)) := by
    rw [enc_zeros, rep_mul2, enc_snoc]; rfl
  exact h.trans (congrArg (fun l => some (⟨l, _, _⟩ : Config)) e)

theorem enc_ones (xs : List Nat) (m : Nat) (L : Tape) :
    enc (xs ++ List.replicate m 1) L = rep m [true, true, true, true, true, false] (enc xs L) := by
  induction m generalizing xs with
  | zero => simp
  | succ m ih =>
    rw [List.replicate_succ, show xs ++ 1 :: List.replicate m 1 = (xs ++ [1]) ++ List.replicate m 1 by simp,
      ih, enc_snoc]
    exact rep_app_comm m [true, true, true, true, true, false] (enc xs L)

theorem aw_w2run_enc (k : Nat) (L : Tape) (ds : List Nat) (R : Tape) :
    steps (6 * k) (Aw L ds (rep k [false, false, true, false, true, false] R)) =
      some (Aw L (ds ++ List.replicate k 1) R) := by
  have h := aw_w2run k (enc ds L) R
  have e : rep k [true, true, true, false, true, true] (cons true (cons true (cons true (cons false (enc ds L))))) =
      t3 (cons false (enc (ds ++ List.replicate k 1) L)) := by
    rw [enc_ones]
    exact (rep_rotate k [true, true, true, false] [true, true, true, true, true, false]
      [true, true, true, false, true, true] rfl (enc ds L)).symm
  exact h.trans (congrArg (fun l => some (⟨l, _, _⟩ : Config)) e)

end H115779
