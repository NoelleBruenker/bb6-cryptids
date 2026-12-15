import LeftEnd2
import MacroMisc

/-! # The left-end C steps in macro form (`Cw` → `IsPC` / `Yg`). Checked by Lean's kernel. -/

namespace H115779
open TM

theorem postCore_isPC {n : Nat} {c : Config} {L : Tape} {S : List Nat} {T : Tape} (h : PostCore n c L S T) :
    ∃ c', steps n c = some c' ∧ IsPC L S T c' := by
  obtain ⟨L', h1, h2⟩ := h
  exact ⟨_, h1, L', h2, rfl⟩

theorem c_lend_zero (r : Nat) (ks : List Nat) (T : Tape) :
    ∃ c', steps (9 + lcost ks + rcost ks) (Cw (raw r) ([0] ++ odds ks) T) = some c' ∧
      IsPC (raw (r + 6)) (rawD ks) T c' :=
  postCore_isPC (lend_raw_zero r ks T)

theorem c_lend_even (r i : Nat) (ks : List Nat) (T : Tape) :
    ∃ c', steps (9 + 10 * (2 * i + 2) + lcost ks + rcost ks) (Cw (raw r) ([2 * i + 2] ++ odds ks) T) = some c' ∧
      IsPC (raw (r + 3)) (stepD (List.replicate (2 * i + 1) 0) 0 ks) T c' :=
  postCore_isPC (lend_raw_even r i ks T)

theorem c_carry3 (k : Nat) (ks : List Nat) (T : Tape) :
    ∃ c', steps (lcost (k :: ks) + (8 * k + 37) + rcost ks) (Cw (raw 3) (odds (k :: ks)) T) = some c' ∧
      IsPC (raw 3) (stepD (List.replicate (2 * k + 2) 0) 0 ks) T c' :=
  postCore_isPC (lend_carry3 k ks T)

theorem c_carry9 (j : Nat) (ks : List Nat) (T : Tape) :
    ∃ c', steps (lcost ks + (20 * j + 91) + rcost ks) (Cw (raw (6 * j + 9)) (odds ks) T) = some c' ∧
      IsPC (raw 3) (stepD (List.replicate (2 * j + 3) 0) 0 ks) T c' :=
  postCore_isPC (lend_carry9 j ks T)

theorem c_nest (j : Nat) (ks : List Nat) (T R : Tape) (hT : modR ks T = cons false (cons false (cons true R))) :
    steps (lcost ks + (20 * j + 26)) (Cw (raw (6 * j + 6)) (odds ks) T) =
      some (Yg (raw 3) (List.replicate (2 * j + 1) 0) R) :=
  lend_nest_any j ks T R hT

end H115779
