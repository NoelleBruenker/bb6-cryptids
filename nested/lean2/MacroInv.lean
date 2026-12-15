import InitT

/-! # The conditional theorem: a closed set of macro states gives non-halting

`not_halts_of_cfg_inv`: if some set of machine configurations contains a configuration reached from blank tape and
every configuration in it reaches, in at least one step, another configuration in it, the machine never halts.
`not_halts_of_macro_inv`: the same for a set of macro states closed under the proved macro program `mstep`
(each step at least one machine step), containing the first nest `sNest1`.  This is the target of a closure
certificate: everything else needed for the final theorem is already kernel-checked. -/

namespace H115779
open TM

theorem steps_comp : ∀ (a b : Nat) (c c' c'' : Config), steps a c = some c' → steps b c' = some c'' →
    steps (a + b) c = some c''
  | 0, b, c, c', c'', h1, h2 => by
    simp only [steps, TM.steps, Option.some.injEq] at h1; subst h1; simpa using h2
  | a + 1, b, c, c', c'', h1, h2 => by
    rw [show a + 1 + b = (a + b) + 1 by omega]
    simp only [steps, TM.steps] at h1 ⊢
    cases hs : TM.step trans c with
    | none => rw [hs] at h1; exact absurd h1 (by simp)
    | some d => rw [hs] at h1; exact steps_comp a b d c' c'' h1 h2

theorem not_halts_of_cfg_inv (Inv : Config → Prop) (t : Nat) (c0 : Config) (h0 : steps t init = some c0)
    (hc0 : Inv c0) (hstep : ∀ c, Inv c → ∃ n c', 0 < n ∧ steps n c = some c' ∧ Inv c') : ¬ HaltsFromBlank := by
  have reach : ∀ m, ∃ N c, m ≤ N ∧ steps N c0 = some c ∧ Inv c := by
    intro m
    induction m with
    | zero => exact ⟨0, c0, Nat.le_refl 0, rfl, hc0⟩
    | succ m ih =>
      obtain ⟨N, c, hN, hs, hi⟩ := ih
      obtain ⟨n, c', hn, hs', hi'⟩ := hstep c hi
      exact ⟨N + n, c', by omega, steps_comp N n c0 c c' hs hs', hi'⟩
  apply not_halts_of_forall
  intro m
  obtain ⟨N, c, hN, hs, _⟩ := reach m
  have h := steps_comp t N init c0 c h0 hs
  rw [show t + N = m + (t + N - m) by omega] at h
  exact steps_le trans h

theorem not_halts_of_macro_inv (I : MT → Prop) (h0 : I sNest1)
    (hstep : ∀ s, I s → ∃ s' n, mstep s = some (s', n) ∧ 0 < n ∧ I s') : ¬ HaltsFromBlank := by
  obtain ⟨c0, hc0, hr0⟩ := reach_nest1
  apply not_halts_of_cfg_inv (fun c => ∃ s, I s ∧ s.Rep c) _ c0 hc0 ⟨sNest1, h0, hr0⟩
  rintro c ⟨s, hs, hr⟩
  obtain ⟨s', n, he, hn, hs'⟩ := hstep s hs
  obtain ⟨c', hc', hr'⟩ := mstep_sound s s' n c he hr
  exact ⟨n, c', hn, hc', s', hs', hr'⟩

end H115779
