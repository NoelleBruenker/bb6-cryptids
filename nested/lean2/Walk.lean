import WalkRules
import Sweep

/-!
# The right pass over a list of fuel words

A fuel word for a passed digit `2k+1` is `0 0 (1 0)^(3k+2)`.  `walk_w2` crosses one such word; here it is chained
over any list of them, so a whole right pass over fuel is one theorem.  Checked by Lean's kernel.
-/

namespace H115779

open TM

/-- `111 T`. -/
def t3 (T : Tape) : Tape := cons true (cons true (cons true T))

/-- The fuel word `0 0 (1 0)^(3k+2)` in front of `R`. -/
def fw (k : Nat) (R : Tape) : Tape :=
  cons false (cons false (rep k [true, false, true, false, true, false] (cons true (cons false (cons true (cons false R))))))

/-- A list of fuel words in front of `R`, the first one nearest the head. -/
def fuel : List Nat → Tape → Tape
  | [], R => R
  | k :: ks, R => fw k (fuel ks R)

/-- What one crossed word leaves left of the head (below the `111`). -/
def done1 (k : Nat) (T : Tape) : Tape := cons false (rep k [true, true, false, true, true, false] (cons true (cons true T)))

/-- The left tape after the pass crossed the words `ks` (below the `111`). -/
def walkL : List Nat → Tape → Tape
  | [], L => L
  | k :: ks, L => walkL ks (done1 k (t3 L))

/-- Steps for the walk. -/
def wcost : List Nat → Nat
  | [] => 0
  | k :: ks => (8 * k + 6) + wcost ks

/-- **The right pass crosses any list of fuel words** `ks`, keeping state `A` at the `111` boundary. -/
theorem walk_fuel : ∀ (ks : List Nat) (L R : Tape),
    steps (wcost ks) ⟨t3 L, fuel ks R, .A⟩ = some ⟨t3 (walkL ks L), R, .A⟩
  | [], L, R => rfl
  | k :: ks, L, R => by
    have h1 : steps (8 * k + 6) ⟨t3 L, fuel (k :: ks) R, .A⟩ = some ⟨t3 (done1 k (t3 L)), fuel ks R, .A⟩ :=
      walk_w2 k L (fuel ks R)
    have h2 := walk_fuel ks (done1 k (t3 L)) R
    exact steps_seq trans h1 h2

/-- The pass crosses the words `ks` and then stops at a word `0 0 (1 0)^(3j+1)`, ending in phase Y. -/
theorem walk_fuel_w1 (ks : List Nat) (j : Nat) (L R : Tape) :
    steps (wcost ks + (8 * j + 7))
      ⟨t3 L, fuel ks (cons false (cons false (rep j [true, false, true, false, true, false]
        (cons true (cons false (cons false (cons false (cons true R)))))))), .A⟩ =
      some ⟨cons false (t3 (cons false (rep j [true, true, false, true, true, false] (cons true (cons true (t3 (walkL ks L))))))), R, .F⟩ :=
  steps_seq trans (walk_fuel ks L _) (walk_w1 j (walkL ks L) R)

/-- The pass crosses the words `ks` and then stops at a word `0 0 (1 0)^(3j+3)`, ending in phase Dp. -/
theorem walk_fuel_w3 (ks : List Nat) (j : Nat) (L R : Tape) :
    steps (wcost ks + (8 * j + 11))
      ⟨t3 L, fuel ks (cons false (cons false (rep j [true, false, true, false, true, false]
        (cons true (cons false (cons true (cons false (cons true (cons false (cons false R)))))))))), .A⟩ =
      some ⟨t3 (cons false (cons true (cons true (cons false (rep j [true, true, false, true, true, false] (cons true (cons true (t3 (walkL ks L))))))))), R, .D⟩ :=
  steps_seq trans (walk_fuel ks L _) (walk_w3 j (walkL ks L) R)

/-- The digits a crossed fuel list leaves: a passed digit `2k+1` becomes `1` then `2k` zeros. -/
def walkD : List Nat → List Nat
  | [] => []
  | k :: ks => [1] ++ List.replicate (2 * k) 0 ++ walkD ks

theorem done1_enc (k : Nat) (E : List Nat) (L : Tape) :
    done1 k (t3 (cons false (enc E L))) = cons false (enc (E ++ [1] ++ List.replicate (2 * k) 0) L) := by
  rw [enc_zeros, rep_mul2, enc_snoc]; rfl

/-- **In digits**: the walk over fuel `ks` appends `walkD ks` to the counter. -/
theorem walkL_enc : ∀ (ks : List Nat) (E : List Nat) (L : Tape),
    walkL ks (cons false (enc E L)) = cons false (enc (E ++ walkD ks) L)
  | [], E, L => by simp [walkL, walkD]
  | k :: ks, E, L => by
    show walkL ks (done1 k (t3 (cons false (enc E L)))) = _
    rw [done1_enc, walkL_enc ks]
    simp [walkD, List.append_assoc]

/-- The fuel words are exactly what the outer left pass leaves (`modR`). -/
theorem fuel_modR : ∀ (ks : List Nat) (R : Tape), fuel ks R = modR ks R
  | [], R => rfl
  | k :: ks, R => by
    show fw k (fuel ks R) = cons false (cons false (rep (3 * k + 2) [true, false] (modR ks R)))
    rw [fuel_modR ks, rep_add, rep_mul3]; rfl

end H115779
