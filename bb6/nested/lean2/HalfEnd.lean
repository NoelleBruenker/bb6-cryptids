import DpSweep
import HalfRules
import EdgeRules
import EdgeRules2

/-! # The walker over a half-word of size 2 mod 3 (the former raw-TM fallback)

`Aw L ds` facing `0 (10)^(3q+2) 0 0 (10)^m R` reaches the C state with digits
`ds ++ [1] ++ 0^(2q)` and passed region `0 0 (10)^(m+1) R`. -/

namespace H115779
open TM

theorem aw_half2_enc (q m : Nat) (L : Tape) (ds : List Nat) (R : Tape) :
    steps (8 * q + 14) (Aw L ds (cons false (rep q W6
        (app [true, false, true, false, false, false] (rep m [true, false] R))))) =
      some ⟨enc (ds ++ [1] ++ List.replicate (2 * q) 0) L,
        cons false (cons false (cons false (cons true (cons false (rep m [true, false] R))))), .D⟩ := by
  have h := aw_half2 m q (enc ds L) R
  have e : cons true (rep q [true, false, true, true, false, true]
      (cons true (cons true (cons true (cons true (cons false (enc ds L))))))) =
      enc (ds ++ [1] ++ List.replicate (2 * q) 0) L := by
    rw [enc_zeros, rep_mul2, enc_snoc]
    exact rep_rotate q [true] [true, false, true, true, false, true] [true, true, false, true, true, false] rfl _
  exact h.trans (congrArg (fun l => some (⟨l, _, _⟩ : Config)) e)

/-- Tape-end case: `Aw L ds` facing `0 1 0` then blank is the C state with passed region `0 0 (10)^3`. -/
theorem aw_h1_end_enc (L : Tape) (ds : List Nat) :
    steps 24 (Aw L ds (cons false (cons true (cons false blank)))) =
      some ⟨enc ds L, cons false (cons false (cons false (cons true (cons false (cons true
        (cons false (cons true (cons false (cons true (cons false blank)))))))))), .D⟩ := by
  have h := aw_h1_end (enc ds L)
  exact h

/-- Right pass after the core meets the last word `0 0 (10)^(3q+1)` before blank tape. -/
theorem pc_f_end_enc (q : Nat) (L' L : Tape) (S : List Nat)
    (hc : app [true, true, true, true, true] L' = enc S L) :
    steps (8 * q + 12) ⟨t3 L', cons false (cons false (rep q W6 (cons true (cons false blank)))), .A⟩ =
      some ⟨enc (S ++ List.replicate (2 * q) 0) L,
        cons false (cons false (cons false (cons true (cons false blank)))), .D⟩ := by
  have h := pc_f_end q L'
  have e : rep q [true, true, false, true, true, false]
      (cons true (cons true (cons true (cons true (cons true L'))))) =
      enc (S ++ List.replicate (2 * q) 0) L := by
    rw [enc_zeros, rep_mul2, ← hc]; rfl
  exact h.trans (congrArg (fun l => some (⟨l, _, _⟩ : Config)) e)

end H115779
