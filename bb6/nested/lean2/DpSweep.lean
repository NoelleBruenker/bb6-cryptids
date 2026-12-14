import Walk
import Inner2
import LeftRules

/-!
# Phase Dp sweeps, and the right pass at a word boundary

Configurations (left tape read outward from the head):

* `Aw L ds R`: `L [ds] 0 1 1 1 A> R`, the right pass at a word boundary of the passed region.
* `Dpw L ds R`: `L [ds] 0 1 1 1 D> R`, phase Dp.
* `Yg L ds R`: `L [ds] 0 1 1 1 0 F> R`, phase Y (`Yw L ds R = Yg L ds (0 R)`).

A Dp sweep is `dp_left`, the shared core, then a half word `0 (1 0)^n` of the passed region (`half_0/1/2` by
`n mod 3`); from `Aw` the pass crosses fuel words (`aw_fuel`) and stops at a word of size `1` or `0 mod 3`.
Checked by Lean's kernel.
-/

namespace H115779

open TM

def Aw (L : Tape) (ds : List Nat) (R : Tape) : Config := ⟨t3 (cons false (enc ds L)), R, .A⟩
def Dpw (L : Tape) (ds : List Nat) (R : Tape) : Config := ⟨t3 (cons false (enc ds L)), R, .D⟩
def Yg (L : Tape) (ds : List Nat) (R : Tape) : Config := ⟨cons false (t3 (cons false (enc ds L))), R, .F⟩

theorem Yw_eq_Yg (L : Tape) (ds : List Nat) (R : Tape) : Yw L ds R = Yg L ds (cons false R) := rfl

def W6 : List Bool := [true, false, true, false, true, false]
def V6 : List Bool := [true, true, false, true, true, false]

/-- The rest of a half word `0 (1 0)^(3k+2)` after its first cell. -/
def hw2 (k : Nat) (R : Tape) : Tape := cons false (rep k W6 (app [true, false, true, false] R))
/-- A word `0 0 (1 0)^(3j+3)` and the first `0` of the next. -/
def ww3 (j : Nat) (R : Tape) : Tape :=
  app [false, false] (rep j W6 (app [true, false, true, false, true, false, false] R))

/-- A word `0 0 (1 0)^(3j+1)` and the `0 0 1` of the next. -/
def ww1 (j : Nat) (R : Tape) : Tape :=
  app [false, false] (rep j W6 (app [true, false, false, false, true] R))

/-! ## The right pass at a word boundary -/

/-- **The pass crosses fuel**: each passed digit `2k+1` becomes digits `1, 0^(2k)`. -/
theorem aw_fuel (ks : List Nat) (L : Tape) (E : List Nat) (R : Tape) :
    steps (wcost ks) (Aw L E (fuel ks R)) = some (Aw L (E ++ walkD ks) R) := by
  have h := walk_fuel ks (cons false (enc E L)) R
  rw [walkL_enc] at h
  exact h

/-- **The pass stops at a word `0 0 (1 0)^(3j+1)`**: phase Y. -/
theorem aw_w1 (j : Nat) (L : Tape) (E : List Nat) (R : Tape) :
    steps (8 * j + 7) (Aw L E (ww1 j R)) =
      some (Yg L (E ++ [1] ++ List.replicate (2 * j) 0) R) := by
  have h := walk_w1 j (cons false (enc E L)) R
  have e : app [false, true, true, true, false] (rep j V6 (app [true, true, true, true, true, false] (enc E L))) =
      cons false (t3 (cons false (enc (E ++ [1] ++ List.replicate (2 * j) 0) L))) := by
    rw [enc_zeros, rep_mul2, enc_snoc]; rfl
  exact h.trans (congrArg (fun l => some (⟨l, _, _⟩ : Config)) e)

/-- **The pass stops at a word `0 0 (1 0)^(3j+3)`**: phase Dp. -/
theorem aw_w3 (j : Nat) (L : Tape) (E : List Nat) (R : Tape) :
    steps (8 * j + 11) (Aw L E (ww3 j R)) =
      some (Dpw L (E ++ [1] ++ List.replicate (2 * j) 0 ++ [0]) R) := by
  have h := walk_w3 j (cons false (enc E L)) R
  have e : app [true, true, true, false, true, true, false] (rep j V6 (app [true, true, true, true, true, false] (enc E L))) =
      t3 (cons false (enc (E ++ [1] ++ List.replicate (2 * j) 0 ++ [0]) L)) := by
    rw [enc_snoc, enc_zeros, rep_mul2, enc_snoc]; rfl
  exact h.trans (congrArg (fun l => some (⟨l, _, _⟩ : Config)) e)

/-! ## Half words, after the core: `L' ` is any left tape with `1^5 L' = [S]` -/

theorem half0_enc (k : Nat) (L' L : Tape) (S : List Nat) (R : Tape)
    (hc : app [true, true, true, true, true] L' = enc S L) :
    steps (8 * k + 6) ⟨t3 L', cons false (cons false (cons true (cons false (cons false (rep k W6 (cons false R)))))), .A⟩ =
      some (Dpw L (S ++ List.replicate (2 * k) 0) R) := by
  have h := half_0 k L' R
  have e : cons true (rep k V6 (cons true (cons true (cons false (cons true (cons true (cons true (cons true (cons true L'))))))))) =
      t3 (cons false (enc (S ++ List.replicate (2 * k) 0) L)) := by
    rw [enc_zeros, rep_mul2, ← hc]
    have r := rep_rotate k [true, true, false] V6 V6 rfl (app [true, true, true, true, true] L')
    exact (congrArg (cons true) r).symm
  exact h.trans (congrArg (fun l => some (⟨l, _, _⟩ : Config)) e)

theorem half1_enc (k : Nat) (L' L : Tape) (S : List Nat) (R : Tape)
    (hc : app [true, true, true, true, true] L' = enc S L) :
    steps (8 * k + 10) ⟨t3 L', cons false (cons false (cons true (cons false (cons false (rep k W6
        (cons true (cons false (cons false (cons false (cons true (cons false R))))))))))), .A⟩ =
      some (Yw L (S ++ [0] ++ List.replicate (2 * k) 0) R) := by
  have h := half_1 k L' R
  have e : cons false (cons true (cons true (cons true (cons false (rep k V6 (cons true (cons true (cons false
      (cons true (cons true (cons true (cons true (cons true L'))))))))))))) =
      cons false (t3 (cons false (enc (S ++ [0] ++ List.replicate (2 * k) 0) L))) := by
    rw [enc_zeros, rep_mul2, enc_snoc, ← hc]; rfl
  exact h.trans (congrArg (fun l => some (⟨l, _, _⟩ : Config)) e)

theorem half2_enc (k : Nat) (L' L : Tape) (S : List Nat) (R : Tape)
    (hc : app [true, true, true, true, true] L' = enc S L) :
    steps (8 * k + 9) ⟨t3 L', cons false (cons false (cons true (cons false (cons false (rep k W6
        (cons true (cons false (cons true (cons false R))))))))), .A⟩ =
      some (Aw L (S ++ [0] ++ List.replicate (2 * k) 0) R) := by
  have h := half_2 k L' R
  have e : cons true (cons true (cons true (cons false (rep k V6 (cons true (cons true (cons false
      (cons true (cons true (cons true (cons true (cons true L')))))))))))) =
      t3 (cons false (enc (S ++ [0] ++ List.replicate (2 * k) 0) L)) := by
    rw [enc_zeros, rep_mul2, enc_snoc, ← hc]; rfl
  exact h.trans (congrArg (fun l => some (⟨l, _, _⟩ : Config)) e)

/-! ## The Dp left start and core -/

/-- Dp sweep, stop digit 0, up to the half word: the core leaves `111 L'` with `1^5 L' = [stepD Y (a+1) ks]`. -/
theorem dp_core_zero (L : Tape) (Y : List Nat) (a : Nat) (ks : List Nat) (T : Tape) :
    steps (15 + lcost ks + rcost ks) (Dpw L (Y ++ [a, 0] ++ odds ks) (cons false T)) =
      some ⟨t3 (rpass ks (cons true (enc (Y ++ [a]) L))), cons false (cons false (cons true (cons false T))), .A⟩ := by
  have h0 := dp_left (enc (Y ++ [a, 0] ++ odds ks) L) T
  have h1 := core_zero (enc (Y ++ [a]) L) ks (cons false (cons false (cons true (cons false T))))
  rw [← enc_append, show Y ++ [a] ++ ([0] ++ odds ks) = Y ++ [a, 0] ++ odds ks by simp] at h1
  exact steps_congr trans (by omega) (steps_seq trans h0 h1)

theorem dp_core_even (L : Tape) (Y : List Nat) (a i : Nat) (ks : List Nat) (T : Tape) :
    steps (15 + 10 * (2 * i + 2) + lcost ks + rcost ks) (Dpw L (Y ++ [a, 2 * i + 2] ++ odds ks) (cons false T)) =
      some ⟨t3 (rpass ks (rep i [false, true, true, false, true, true]
        (app [false, true, true, false, true, true, true] (enc (Y ++ [a]) L)))),
        cons false (cons false (cons true (cons false T))), .A⟩ := by
  have h0 := dp_left (enc (Y ++ [a, 2 * i + 2] ++ odds ks) L) T
  have h1 := core_even (enc (Y ++ [a]) L) i ks (cons false (cons false (cons true (cons false T))))
  rw [← enc_append, show Y ++ [a] ++ ([2 * i + 2] ++ odds ks) = Y ++ [a, 2 * i + 2] ++ odds ks by simp] at h1
  exact steps_congr trans (by omega) (steps_seq trans h0 h1)

theorem close_zero (L : Tape) (Y : List Nat) (a : Nat) (ks : List Nat) :
    app [true, true, true, true, true] (rpass ks (cons true (enc (Y ++ [a]) L))) = enc (stepD Y (a + 1) ks) L := by
  rw [← close L ks Y (a + 1), ← open_zero]

theorem close_even (L : Tape) (Y : List Nat) (a i : Nat) (ks : List Nat) :
    app [true, true, true, true, true] (rpass ks (rep i [false, true, true, false, true, true]
        (app [false, true, true, false, true, true, true] (enc (Y ++ [a]) L)))) =
      enc (stepD (Y ++ [a + 1] ++ List.replicate (2 * i + 1) 0) 0 ks) L := by
  rw [← close L ks (Y ++ [a + 1] ++ List.replicate (2 * i + 1) 0) 0, ← open_even]

/-! ## Example of a whole Dp sweep: stop digit 0, half word `n ≡ 2`, fuel `fs`, stop at a `0 mod 3` word -/

theorem dp_sweep_fuel_w3 (L : Tape) (Y : List Nat) (a : Nat) (ks : List Nat) (k : Nat) (fs : List Nat) (j : Nat) (R : Tape) :
    steps (15 + lcost ks + rcost ks + (8 * k + 9) + wcost fs + (8 * j + 11))
      (Dpw L (Y ++ [a, 0] ++ odds ks) (cons false (hw2 k (fuel fs (ww3 j R))))) =
      some (Dpw L (stepD Y (a + 1) ks ++ [0] ++ List.replicate (2 * k) 0 ++ walkD fs ++ [1] ++
        List.replicate (2 * j) 0 ++ [0]) R) := by
  have h0 := dp_core_zero L Y a ks (hw2 k (fuel fs (ww3 j R)))
  have h1 := half2_enc k _ L _ (fuel fs (ww3 j R)) (close_zero L Y a ks)
  have h2 := aw_fuel fs L (stepD Y (a + 1) ks ++ [0] ++ List.replicate (2 * k) 0) (ww3 j R)
  have h3 := aw_w3 j L (stepD Y (a + 1) ks ++ [0] ++ List.replicate (2 * k) 0 ++ walkD fs) R
  exact steps_congr trans (by omega) (steps_seq trans h0 (steps_seq trans h1 (steps_seq trans h2 h3)))


/-! ## The right pass right after the core: `111 L'` with `1^5 L' = [S]`

The three word stops, for the first word met (`Aw L E` is the case `L' = 0 [E]`, `S = E ++ [1]`). -/

theorem pc_w2 (k : Nat) (L' L : Tape) (S : List Nat) (R : Tape)
    (hc : app [true, true, true, true, true] L' = enc S L) :
    steps (8 * k + 6) ⟨t3 L', fw k R, .A⟩ = some (Aw L (S ++ List.replicate (2 * k) 0) R) := by
  have h := walk_w2 k L' R
  have e : app [true, true, true, false] (rep k V6 (app [true, true, true, true, true] L')) = t3 (cons false (enc (S ++ List.replicate (2 * k) 0) L)) := by
    rw [enc_zeros, rep_mul2, ← hc]; rfl
  exact h.trans (congrArg (fun l => some (⟨l, _, _⟩ : Config)) e)

theorem pc_w1 (j : Nat) (L' L : Tape) (S : List Nat) (R : Tape)
    (hc : app [true, true, true, true, true] L' = enc S L) :
    steps (8 * j + 7) ⟨t3 L', ww1 j R, .A⟩ = some (Yg L (S ++ List.replicate (2 * j) 0) R) := by
  have h := walk_w1 j L' R
  have e : app [false, true, true, true, false] (rep j V6 (app [true, true, true, true, true] L')) = cons false (t3 (cons false (enc (S ++ List.replicate (2 * j) 0) L))) := by
    rw [enc_zeros, rep_mul2, ← hc]; rfl
  exact h.trans (congrArg (fun l => some (⟨l, _, _⟩ : Config)) e)

theorem pc_w3 (j : Nat) (L' L : Tape) (S : List Nat) (R : Tape)
    (hc : app [true, true, true, true, true] L' = enc S L) :
    steps (8 * j + 11) ⟨t3 L', ww3 j R, .A⟩ = some (Dpw L (S ++ List.replicate (2 * j) 0 ++ [0]) R) := by
  have h := walk_w3 j L' R
  have e : app [true, true, true, false, true, true, false] (rep j V6 (app [true, true, true, true, true] L')) = t3 (cons false (enc (S ++ List.replicate (2 * j) 0 ++ [0]) L)) := by
    rw [enc_snoc, enc_zeros, rep_mul2, ← hc]; rfl
  exact h.trans (congrArg (fun l => some (⟨l, _, _⟩ : Config)) e)

/-! ## Phase Y with a `0` ahead (`Y'0'`): left start, core, and the passed digit 1 right of it is the first word -/

theorem y0_core_zero (L : Tape) (Y : List Nat) (a : Nat) (ks : List Nat) (R : Tape) :
    steps (16 + lcost ks + rcost ks) (Yg L (Y ++ [a, 0] ++ odds ks) (cons false (cons false R))) =
      some ⟨t3 (rpass ks (cons true (enc (Y ++ [a]) L))), fw 0 R, .A⟩ := by
  have h0 := y0_left (enc (Y ++ [a, 0] ++ odds ks) L) R
  have h1 := core_zero (enc (Y ++ [a]) L) ks (app [false, false, true, false, true, false] R)
  rw [← enc_append, show Y ++ [a] ++ ([0] ++ odds ks) = Y ++ [a, 0] ++ odds ks by simp] at h1
  exact steps_congr trans (by omega) (steps_seq trans h0 h1)

theorem y0_core_even (L : Tape) (Y : List Nat) (a i : Nat) (ks : List Nat) (R : Tape) :
    steps (16 + 10 * (2 * i + 2) + lcost ks + rcost ks) (Yg L (Y ++ [a, 2 * i + 2] ++ odds ks) (cons false (cons false R))) =
      some ⟨t3 (rpass ks (rep i [false, true, true, false, true, true]
        (app [false, true, true, false, true, true, true] (enc (Y ++ [a]) L)))), fw 0 R, .A⟩ := by
  have h0 := y0_left (enc (Y ++ [a, 2 * i + 2] ++ odds ks) L) R
  have h1 := core_even (enc (Y ++ [a]) L) i ks (app [false, false, true, false, true, false] R)
  rw [← enc_append, show Y ++ [a] ++ ([2 * i + 2] ++ odds ks) = Y ++ [a, 2 * i + 2] ++ odds ks by simp] at h1
  exact steps_congr trans (by omega) (steps_seq trans h0 h1)

/-- **A whole Y'0' sweep, stop digit 0**: the counter steps, the passed `1` and then the fuel `fs` are absorbed,
and the pass stops at a `1 mod 3` word in phase Y. -/
theorem y0_sweep_fuel_w1 (L : Tape) (Y : List Nat) (a : Nat) (ks fs : List Nat) (j : Nat) (R : Tape) :
    steps (16 + lcost ks + rcost ks + 6 + wcost fs + (8 * j + 7))
      (Yg L (Y ++ [a, 0] ++ odds ks) (cons false (cons false (fuel fs (ww1 j R))))) =
      some (Yg L (stepD Y (a + 1) ks ++ walkD fs ++ [1] ++ List.replicate (2 * j) 0) R) := by
  have h0 := y0_core_zero L Y a ks (fuel fs (ww1 j R))
  have h1 := pc_w2 0 _ L _ (fuel fs (ww1 j R)) (close_zero L Y a ks)
  simp only [Nat.mul_zero, Nat.zero_add, List.replicate_zero, List.append_nil] at h1
  have h2 := aw_fuel fs L (stepD Y (a + 1) ks) (ww1 j R)
  have h3 := aw_w1 j L (stepD Y (a + 1) ks ++ walkD fs) R
  exact steps_congr trans (by omega) (steps_seq trans h0 (steps_seq trans h1 (steps_seq trans h2 h3)))

end H115779
