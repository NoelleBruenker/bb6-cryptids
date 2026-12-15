import DpSweep
import Carry

/-! # The remaining short macro steps: P → C, Aw at `0 0 1 0 1 1` → Xw, PC at `0 0 1` + blank → P

`Cw L ds R` is phase C: `L [ds] D>0 R`. Checked by Lean's kernel. -/

namespace H115779
open TM

def Cw (L : Tape) (ds : List Nat) (R : Tape) : Config := ⟨enc ds L, cons false R, .D⟩

/-- **P → C**: `P L ds` is `Cw L ds (0 0 1 0)` eight steps later. -/
theorem p_to_c (L : Tape) (ds : List Nat) :
    steps 8 (P L ds) = some (Cw L ds (cons false (cons false (cons true (cons false blank))))) := rfl

/-- **Aw at `0 0 1 0 1 1`**: the digit `1` is appended and the run enters phase X. -/
theorem aw_to_xw (L : Tape) (ds : List Nat) (R : Tape) :
    steps 5 (Aw L ds (cons false (cons false (cons true (cons false (cons true (cons true R))))))) =
      some (Xw L (ds ++ [1]) (cons true R)) := by
  rw [Xw, enc_snoc]; rfl

/-- **PC at `0 0 1` with blank after**: phase P. -/
theorem pc_to_p (L' L : Tape) (S : List Nat) (hc : app [true, true, true, true, true] L' = enc S L) :
    steps 4 ⟨t3 L', cons false (cons false (cons true blank)), .A⟩ = some (P L S) := by
  rw [P, ← hc]; rfl

/-- **Dp → C**. -/
theorem dp_to_c (L : Tape) (ds : List Nat) (R : Tape) :
    steps 6 (Dpw L ds (cons false R)) = some (Cw L ds (cons false (cons false (cons true (cons false R))))) := rfl

/-- **Xw → C** (the tape right of the head starts with `1`). -/
theorem xw_to_c (L : Tape) (ds : List Nat) (R : Tape) :
    steps 5 (Xw L ds (cons true R)) = some (Cw L ds (cons false (cons false (cons true R)))) := rfl

/-- **Yg → C**, the tape right of the head starts `0 0`. -/
theorem yg_to_c_00 (L : Tape) (ds : List Nat) (R : Tape) :
    steps 7 (Yg L ds (cons false (cons false R))) =
      some (Cw L ds (cons false (cons false (cons true (cons false (cons true (cons false R))))))) := rfl

/-- **Yg → C**, the tape right of the head starts `0 1 0`. -/
theorem yg_to_c_010 (L : Tape) (ds : List Nat) (R : Tape) :
    steps 7 (Yg L ds (cons false (cons true (cons false R)))) =
      some (Cw L ds (cons false (cons false (cons true (cons false (cons true (cons true (cons false R)))))))) := rfl

/-- **Yg → C** with blank to the right (the `0 0` case, `R = blank`). -/
theorem yg_to_c_blank (L : Tape) (ds : List Nat) :
    steps 7 (Yg L ds blank) =
      some (Cw L ds (cons false (cons false (cons true (cons false (cons true (cons false blank))))))) := by
  have e : Yg L ds blank = Yg L ds (cons false (cons false blank)) := by rw [cons_false_blank, cons_false_blank]
  rw [e]; exact yg_to_c_00 L ds blank

/-- **Aw facing blank → Q** (restated from `QEnd.aw_blank`). -/
theorem aw_to_q (L : Tape) (ds : List Nat) : steps 1 (Aw L ds blank) = some (Q L ds) := rfl

/-- Phase PC: `⟨t3 L', R, .A⟩` where `1 1 1 1 1 L'` is `enc S L`. -/
def IsPC (L : Tape) (S : List Nat) (R : Tape) (c : Config) : Prop :=
  ∃ L', app [true, true, true, true, true] L' = enc S L ∧ c = ⟨t3 L', R, .A⟩

/-- **C, stop digit 0** (`Y ++ [a]` before it, odd digits after): phase PC with `stepD Y (a+1) ks`. -/
theorem c_zero (L : Tape) (Y : List Nat) (a : Nat) (ks : List Nat) (T : Tape) :
    ∃ c, steps (9 + lcost ks + rcost ks) (Cw L (Y ++ [a, 0] ++ odds ks) T) = some c ∧
      IsPC L (stepD Y (a + 1) ks) T c := by
  have h1 := core_zero (enc (Y ++ [a]) L) ks T
  rw [← enc_append, show Y ++ [a] ++ ([0] ++ odds ks) = Y ++ [a, 0] ++ odds ks by simp] at h1
  exact ⟨_, h1, _, close_zero L Y a ks, rfl⟩

/-- **C, stop digit 2i+2**: phase PC with `stepD (Y ++ [a+1] ++ 0^(2i+1)) 0 ks`. -/
theorem c_even (L : Tape) (Y : List Nat) (a i : Nat) (ks : List Nat) (T : Tape) :
    ∃ c, steps (9 + 10 * (2 * i + 2) + lcost ks + rcost ks) (Cw L (Y ++ [a, 2 * i + 2] ++ odds ks) T) = some c ∧
      IsPC L (stepD (Y ++ [a + 1] ++ List.replicate (2 * i + 1) 0) 0 ks) T c := by
  have h1 := core_even (enc (Y ++ [a]) L) i ks T
  rw [← enc_append, show Y ++ [a] ++ ([2 * i + 2] ++ odds ks) = Y ++ [a, 2 * i + 2] ++ odds ks by simp] at h1
  exact ⟨_, h1, _, close_even L Y a i ks, rfl⟩

end H115779
