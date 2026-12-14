import DpSweep

/-!
# Sweeps that reach the inner left end, for any tape right of them

The left end of an inner counter is the left end of the tape (`raw r`), so the outer left-end lemmas apply with
the blank right end replaced by any tape `T`.  Each lemma starts where every left-start piece ends
(`D` on a `0` right of the digits) and ends right after the core, in the form the right-end lemmas
(`pc_w1/2/3`, `half0/1/2_enc`) take: `111 L'` with `1^5 L' = [S]`, or a new nest in phase Y.
Checked by Lean's kernel.
-/

namespace H115779

open TM

/-- After the core: `111 L' A> T` with `1^5 L' = [S]` over `L`. -/
def PostCore (n : Nat) (c : Config) (L : Tape) (S : List Nat) (T : Tape) : Prop :=
  ∃ L', steps n c = some ⟨t3 L', T, .A⟩ ∧ app [true, true, true, true, true] L' = enc S L

theorem l_of_F_P {Z L : Tape} {ds : List Nat} (h : (some (F Z) : Option Config) = some (P L ds)) :
    app [true, true, true, true, true] Z = enc ds L := by
  have := congrArg (fun o : Option Config => (o.map (fun c => tail (tail c.l))).getD blank) h
  simpa [F, P] using this

/-- Stop at the first digit, a 0: the leftmost block grows by 6. -/
theorem lend_raw_zero (r : Nat) (ks : List Nat) (T : Tape) :
    PostCore (9 + lcost ks + rcost ks) ⟨enc ([0] ++ odds ks) (raw r), cons false T, .D⟩ (raw (r + 6)) (rawD ks) T :=
  ⟨_, core_zero (raw r) ks T, l_of_F_P ((sweep_zero_gen (raw r) ks).symm.trans (raw_zero r ks))⟩

/-- Stop at the first digit, `2i+2`: the leftmost block grows by 3. -/
theorem lend_raw_even (r i : Nat) (ks : List Nat) (T : Tape) :
    PostCore (9 + 10 * (2 * i + 2) + lcost ks + rcost ks) ⟨enc ([2 * i + 2] ++ odds ks) (raw r), cons false T, .D⟩
      (raw (r + 3)) (stepD (List.replicate (2 * i + 1) 0) 0 ks) T :=
  ⟨_, core_even (raw r) i ks T, l_of_F_P ((sweep_even_gen (raw r) i ks).symm.trans (raw_even r i ks))⟩

/-- Every digit odd, leftmost block `1^3`: carry. -/
theorem lend_carry3 (k : Nat) (ks : List Nat) (T : Tape) :
    PostCore (lcost (k :: ks) + (8 * k + 37) + rcost ks) ⟨enc (odds (k :: ks)) (raw 3), cons false T, .D⟩
      (raw 3) (stepD (List.replicate (2 * k + 2) 0) 0 ks) T := by
  have h1 := left_pass (raw 3) (k :: ks) [] T
  rw [List.nil_append] at h1
  have h2 : steps (8 * k + 37) ⟨enc [] (raw 3), cons false (modR (k :: ks) T), .D⟩ =
      some ⟨app [true, true, true] (rep k [false, true, true, false, true, true]
        (app [false, true, true, false, true, true, false, true, true, true] blank)), modR ks T, .A⟩ := by
    show steps (8 * k + 37) ⟨raw 3, cons false (cons false (cons false (rep (3 * k + 2) [true, false]
      (modR ks T)))), .D⟩ = _
    rw [rep_3k2, rot3]
    exact carry3 k _
  have h3 := right_pass ks (rep k [false, true, true, false, true, true]
    (app [false, true, true, false, true, true, false, true, true, true] blank)) T
  have e : rep k [false, true, true, false, true, true]
      (app [false, true, true, false, true, true, false, true, true, true] blank) =
      app (ones (3 * 0)) (cons false (enc (List.replicate (2 * k + 2) 0) (raw 3))) := by
    rw [show List.replicate (2 * k + 2) 0 = [] ++ List.replicate (2 * k + 2) 0 from rfl, enc_zeros,
      rep_add (2 * k) 2, rep_mul2]
    exact (rep_rotate k [false] [true, true, false, true, true, false] [false, true, true, false, true, true]
      rfl _).symm
  rw [e] at h2 h3
  exact ⟨_, steps_congr trans (by omega) (steps_seq trans h1 (steps_seq trans h2 h3)), close (raw 3) ks _ 0⟩

/-- Every digit odd, leftmost block `1^(6j+9)`: carry. -/
theorem lend_carry9 (j : Nat) (ks : List Nat) (T : Tape) :
    PostCore (lcost ks + (20 * j + 91) + rcost ks) ⟨enc (odds ks) (raw (6 * j + 9)), cons false T, .D⟩
      (raw 3) (stepD (List.replicate (2 * j + 3) 0) 0 ks) T := by
  have h1 := left_pass (raw (6 * j + 9)) ks [] T
  rw [List.nil_append] at h1
  have h2 : steps (20 * j + 91) ⟨enc [] (raw (6 * j + 9)), cons false (modR ks T), .D⟩ =
      some ⟨app [true, true, true] (rep j [false, true, true, false, true, true]
        (app [false, true, true, false, true, true, false, true, true, false, true, true, true] blank)),
        modR ks T, .A⟩ := by
    show steps (20 * j + 91) ⟨app (ones (6 * j + 9)) blank, cons false (modR ks T), .D⟩ = _
    rw [app_ones_six, rot3]
    exact carry9 j _
  have h3 := right_pass ks (rep j [false, true, true, false, true, true]
    (app [false, true, true, false, true, true, false, true, true, false, true, true, true] blank)) T
  have e : rep j [false, true, true, false, true, true]
      (app [false, true, true, false, true, true, false, true, true, false, true, true, true] blank) =
      app (ones (3 * 0)) (cons false (enc (List.replicate (2 * j + 3) 0) (raw 3))) := by
    rw [show List.replicate (2 * j + 3) 0 = [] ++ List.replicate (2 * j + 3) 0 from rfl, enc_zeros,
      rep_add (2 * j) 3, rep_mul2]
    exact (rep_rotate j [false] [true, true, false, true, true, false] [false, true, true, false, true, true]
      rfl _).symm
  rw [e] at h2 h3
  exact ⟨_, steps_congr trans (by omega) (steps_seq trans h1 (steps_seq trans h2 h3)), close (raw 3) ks _ 0⟩

/-- Every digit odd, the first one 1, leftmost block `1^(6j+6)`: a new nest starts, in phase Y, and the
region the left pass went over (`modR ks T`) is right of it. -/
theorem lend_nest (j : Nat) (ks : List Nat) (T : Tape) :
    steps (lcost (0 :: ks) + (20 * j + 26)) ⟨enc (odds (0 :: ks)) (raw (6 * j + 6)), cons false T, .D⟩ =
      some (Yc (raw 3) (List.replicate (2 * j + 1) 0) (modR ks T)) := by
  have h1 := left_pass (raw (6 * j + 6)) (0 :: ks) [] T
  rw [List.nil_append] at h1
  have h2 := nest_start j (modR ks T)
  have e1 : (⟨enc [] (raw (6 * j + 6)), cons false (modR (0 :: ks) T), .D⟩ : Config) =
      ⟨rep j [true, true, true, true, true, true] (cons true (cons true (cons true (cons true (cons true
        (cons true blank)))))), cons false (cons false (cons false (cons true (cons false (cons true (cons false
        (modR ks T))))))), .D⟩ := by
    show (⟨app (ones (6 * j + 6)) blank, _, _⟩ : Config) = _
    rw [app_ones_six]; rfl
  rw [e1] at h1
  have e2 : cons false (cons true (cons true (rep j [true, false, true, true, false, true] (cons true (cons false
      (cons true (cons true (cons false (cons true (cons true (cons true blank))))))))))) =
      cons false (cons true (cons true (cons true (cons false (enc (List.replicate (2 * j + 1) 0) (raw 3)))))) := by
    rw [show List.replicate (2 * j + 1) 0 = [] ++ List.replicate (2 * j + 1) 0 from rfl, enc_zeros, rep_add (2 * j) 1,
      rep_mul2]
    have := rep_rotate j [true, false] [true, true, false, true, true, false] [true, false, true, true, false, true]
      rfl (app [true, true, false, true, true, true] blank)
    show app [false, true, true] (rep j [true, false, true, true, false, true] (app [true, false]
      (app [true, true, false, true, true, true] blank))) = _
    rw [← this]; rfl
  rw [e2] at h2
  exact steps_seq trans h1 h2

end H115779
