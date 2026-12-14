import LeftEnd
import QRules

/-!
# When the passed region is used up

If the right pass reaches the blank tape at a word boundary (`Aw L E blank`), the next step writes the `1` that
makes the right end phase Q, and the sweep from Q turns the last digit `d` into `d+1, 0` and brings the right end
back to phase P, for every `d` (`phase2_sweep` was the case `d = 1`).  Checked by Lean's kernel.
-/

namespace H115779

open TM

theorem aw_blank (L : Tape) (E : List Nat) : steps 1 (Aw L E blank) = some (Q L E) := rfl

/-- **Phase Q, any last digit**: `d` becomes `d+1, 0`. -/
theorem q_sweep (L : Tape) (ds : List Nat) (d : Nat) :
    steps 25 (Q L (ds ++ [d])) = some (P L (ds ++ [d + 1, 0])) := by
  have h := q_local (app (ones (3 * d)) (cons false (enc ds L)))
  have e1 : enc (ds ++ [d]) L = cons true (cons true (app (ones (3 * d)) (cons false (enc ds L)))) := by
    rw [enc_snoc, show 3 * d + 2 = 2 + 3 * d by omega, app_ones_add]; rfl
  have e2 : enc (ds ++ [d + 1, 0]) L = cons true (cons true (cons false (cons true (cons true (cons true (cons true
      (cons true (app (ones (3 * d)) (cons false (enc ds L)))))))))) := by
    rw [show ds ++ [d + 1, 0] = (ds ++ [d + 1]) ++ [0] by simp, enc_snoc, enc_snoc,
      show 3 * (d + 1) + 2 = 5 + 3 * d by omega, app_ones_add 5 (3 * d)]; rfl
  unfold Q P; rw [e1, e2]; exact h

end H115779
