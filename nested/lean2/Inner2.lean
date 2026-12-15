import Inner
import InnerRules2

/-!
# Inner sweeps against any fuel word

`Inner.lean` proves the inner sweeps when the next passed digit is a 1 (`tok`).  Here the X-phase sweeps are
proved for the two other things the frontier can meet:

* the start of any fuel word `0 0 1 0 …` (a passed digit `2k+1` is `0 0 (1 0)^(3k+2)`, the old right end `0 0 1 0`):
  the end goes to phase Y with a prefix `0` and the rest of the word right of it (`Yw`);
* the inside of a word (`1 …`): the end stays in phase X, two cells further into the word (`Xw`).

Checked by Lean's kernel.
-/

namespace H115779

open TM

/-- Phase Y with prefix `0` and any tape `R` right of it: `[ds] 0 1 1 1 0 F>0 R`.  `Yc L ds W = Yw L ds (1 0 W)`. -/
def Yw (L : Tape) (ds : List Nat) (R : Tape) : Config :=
  ⟨cons false (cons true (cons true (cons true (cons false (enc ds L))))), cons false R, .F⟩

/-- Phase X with any tape right of the head: `[ds] 0 1 1 E> R`.  `X L ds W = Xw L ds (1 0 W)`. -/
def Xw (L : Tape) (ds : List Nat) (R : Tape) : Config :=
  ⟨cons true (cons true (cons false (enc ds L))), R, .E⟩

theorem X_eq_Xw (L : Tape) (ds : List Nat) (W : Tape) : X L ds W = Xw L ds (cons true (cons false W)) := rfl
theorem Yc_eq_Yw (L : Tape) (ds : List Nat) (W : Tape) : Yc L ds W = Yw L ds (cons true (cons false W)) := rfl

/-- **X sweep, stop digit 0, the frontier meets the start of a word `0 0 1 0 R`**: end in phase Y, prefix `0`. -/
theorem inner_X_zero_w (L : Tape) (Y : List Nat) (a : Nat) (ks : List Nat) (R : Tape) :
    steps (21 + lcost ks + rcost ks) (X L (Y ++ [a, 0] ++ odds ks) (app [false, false, true, false] R)) =
      some (Yw L (stepD Y (a + 1) ks) R) := by
  have h0 := x_left (enc (Y ++ [a, 0] ++ odds ks) L) (cons false (app [false, false, true, false] R))
  have h1 := core_zero (enc (Y ++ [a]) L) ks (cons false (cons false (cons true (cons false (app [false, false, true, false] R)))))
  rw [← enc_append, show Y ++ [a] ++ ([0] ++ odds ks) = Y ++ [a, 0] ++ odds ks by simp] at h1
  have h2 := x_word (rpass ks (cons true (enc (Y ++ [a]) L))) R
  unfold Yw X
  rw [← close L ks Y (a + 1), ← open_zero]
  exact steps_congr trans (by omega) (steps_seq trans h0 (steps_seq trans h1 h2))

/-- **X sweep, stop digit `2i+2`, the frontier meets the start of a word.** -/
theorem inner_X_even_w (L : Tape) (Y : List Nat) (a i : Nat) (ks : List Nat) (R : Tape) :
    steps (21 + 10 * (2 * i + 2) + lcost ks + rcost ks) (X L (Y ++ [a, 2 * i + 2] ++ odds ks) (app [false, false, true, false] R)) =
      some (Yw L (stepD (Y ++ [a + 1] ++ List.replicate (2 * i + 1) 0) 0 ks) R) := by
  have h0 := x_left (enc (Y ++ [a, 2 * i + 2] ++ odds ks) L) (cons false (app [false, false, true, false] R))
  have h1 := core_even (enc (Y ++ [a]) L) i ks (cons false (cons false (cons true (cons false (app [false, false, true, false] R)))))
  rw [← enc_append, show Y ++ [a] ++ ([2 * i + 2] ++ odds ks) = Y ++ [a, 2 * i + 2] ++ odds ks by simp] at h1
  have h2 := x_word (rpass ks (rep i [false, true, true, false, true, true]
    (app [false, true, true, false, true, true, true] (enc (Y ++ [a]) L)))) R
  unfold Yw X
  rw [← close L ks (Y ++ [a + 1] ++ List.replicate (2 * i + 1) 0) 0, ← open_even]
  exact steps_congr trans (by omega) (steps_seq trans h0 (steps_seq trans h1 h2))

/-- **X sweep, stop digit 0, the frontier is inside a word (`1 R`)**: end in phase X, `R` right of the head. -/
theorem inner_X_zero_in (L : Tape) (Y : List Nat) (a : Nat) (ks : List Nat) (R : Tape) :
    steps (19 + lcost ks + rcost ks) (X L (Y ++ [a, 0] ++ odds ks) (cons true R)) =
      some (Xw L (stepD Y (a + 1) ks) R) := by
  have h0 := x_left (enc (Y ++ [a, 0] ++ odds ks) L) (cons false (cons true R))
  have h1 := core_zero (enc (Y ++ [a]) L) ks (cons false (cons false (cons true (cons false (cons true R)))))
  rw [← enc_append, show Y ++ [a] ++ ([0] ++ odds ks) = Y ++ [a, 0] ++ odds ks by simp] at h1
  have h2 := x_inword (rpass ks (cons true (enc (Y ++ [a]) L))) R
  unfold Xw X
  rw [← close L ks Y (a + 1), ← open_zero]
  exact steps_congr trans (by omega) (steps_seq trans h0 (steps_seq trans h1 h2))

/-- **X sweep, stop digit `2i+2`, the frontier is inside a word.** -/
theorem inner_X_even_in (L : Tape) (Y : List Nat) (a i : Nat) (ks : List Nat) (R : Tape) :
    steps (19 + 10 * (2 * i + 2) + lcost ks + rcost ks) (X L (Y ++ [a, 2 * i + 2] ++ odds ks) (cons true R)) =
      some (Xw L (stepD (Y ++ [a + 1] ++ List.replicate (2 * i + 1) 0) 0 ks) R) := by
  have h0 := x_left (enc (Y ++ [a, 2 * i + 2] ++ odds ks) L) (cons false (cons true R))
  have h1 := core_even (enc (Y ++ [a]) L) i ks (cons false (cons false (cons true (cons false (cons true R)))))
  rw [← enc_append, show Y ++ [a] ++ ([2 * i + 2] ++ odds ks) = Y ++ [a, 2 * i + 2] ++ odds ks by simp] at h1
  have h2 := x_inword (rpass ks (rep i [false, true, true, false, true, true]
    (app [false, true, true, false, true, true, true] (enc (Y ++ [a]) L)))) R
  unfold Xw X
  rw [← close L ks (Y ++ [a + 1] ++ List.replicate (2 * i + 1) 0) 0, ← open_even]
  exact steps_congr trans (by omega) (steps_seq trans h0 (steps_seq trans h1 h2))

end H115779
