import MacroT2

/-! # The macro program: one step, runs, and their soundness -/

namespace H115779
open TM

/-- Keep a rule's answer only when `q` accepts it (used for maximal-word guards; soundness is unaffected). -/
def filt (q : MT → Bool) (f : MT → Option (MT × Nat)) (s : MT) : Option (MT × Nat) :=
  match f s with
  | some (s', n) => if q s' then some (s', n) else none
  | none => none

theorem filt_sound (q : MT → Bool) (f : MT → Option (MT × Nat)) (hf : Sound f) : Sound (filt q f) := by
  intro s s' n c h hr
  unfold filt at h
  split at h
  · rename_i s1 n1 h1
    split at h
    · simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h; exact hf s s1 n1 c h1 hr
    · cases h
  · cases h

/-- The tape ahead does not start `1 0` (the word before it was maximal). -/
def notTF (s : MT) : Bool := match s.T with | true :: false :: _ => false | _ => true

/-- The rules, in the order of macro4.py. -/
def rulesT : List (MT → Option (MT × Nat)) :=
  [rCin, rCle, rCcarry, rCnest, rPC, rQP, rXwC, rXw01, rXw00, rDpC, rDpY, rYg00, rYg010, rYg0,
   aHw0w, aHw0w1, aH1w1, aH1wq1w1, aH1wq1end, aH1w0, aH1wq1, filt notTF aHw1, aH1w2, aQ, aH1end, aHalf2,
   filt notTF pW2, pW3, pFend, pW1, pH0, pH1, filt notTF pH2, pXw, pP,
   pwin5, pwin8, pwin1, pwin3, pwin4, pwin6, pwin7, pwin9, pwin10, pwin13, pwin14]

theorem rulesT_sound : ∀ f ∈ rulesT, Sound f := by
  intro f hf
  simp only [rulesT, List.mem_cons, List.not_mem_nil, or_false] at hf
  rcases hf with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h |
    h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h <;> subst h
  all_goals first
    | exact filt_sound _ _ (by assumption)
    | assumption
    | exact rCin_sound | exact rCle_sound | exact rCcarry_sound | exact rCnest_sound | exact rPC_sound
    | exact rQP_sound | exact rXwC_sound | exact rXw01_sound | exact rXw00_sound | exact rDpC_sound | exact rDpY_sound
    | exact rYg00_sound | exact rYg010_sound | exact rYg0_sound | exact aHw0w_sound | exact aHw0w1_sound
    | exact aH1w1_sound | exact aH1wq1w1_sound | exact aH1wq1end_sound | exact aH1w0_sound | exact aH1wq1_sound
    | exact filt_sound _ _ aHw1_sound | exact aH1w2_sound | exact aQ_sound | exact aH1end_sound | exact aHalf2_sound
    | exact filt_sound _ _ pW2_sound | exact pW3_sound | exact pFend_sound | exact pW1_sound | exact pH0_sound
    | exact pH1_sound | exact filt_sound _ _ pH2_sound | exact pXw_sound | exact pP_sound
    | exact pwin5_sound | exact pwin8_sound | exact pwin1_sound | exact pwin3_sound | exact pwin4_sound
    | exact pwin6_sound | exact pwin7_sound | exact pwin9_sound | exact pwin10_sound | exact pwin13_sound
    | exact pwin14_sound

def firstRule : List (MT → Option (MT × Nat)) → MT → Option (MT × Nat)
  | [], _ => none
  | f :: fs, s => match f s with | some p => some p | none => firstRule fs s

theorem firstRule_sound : ∀ (fs : List (MT → Option (MT × Nat))), (∀ f ∈ fs, Sound f) → Sound (firstRule fs)
  | [], _ => by intro s s' n c h; cases h
  | f :: fs, hfs => by
    intro s s' n c h hr
    unfold firstRule at h
    split at h
    · rename_i p hp; simp only [Option.some.injEq] at h; subst h
      exact hfs f (by simp) s s' n c hp hr
    · exact firstRule_sound fs (fun g hg => hfs g (by simp [hg])) s s' n c h hr

def mstep : MT → Option (MT × Nat) := firstRule rulesT

theorem mstep_sound : Sound mstep := firstRule_sound rulesT rulesT_sound

/-- `k` macro steps, adding up the machine steps. -/
def mrun : Nat → MT → Option (MT × Nat)
  | 0, s => some (s, 0)
  | k + 1, s => match mstep s with
    | some (s1, n1) => (mrun k s1).map (fun p => (p.1, n1 + p.2))
    | none => none

theorem mrun_sound : ∀ (k : Nat) (s s' : MT) (n : Nat) (c : Config), mrun k s = some (s', n) → s.Rep c →
    ∃ c', steps n c = some c' ∧ s'.Rep c'
  | 0, s, s', n, c, h, hr => by
    simp only [mrun, Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h; exact ⟨c, rfl, hr⟩
  | k + 1, s, s', n, c, h, hr => by
    unfold mrun at h
    split at h
    · rename_i s1 n1 h1
      cases h2 : mrun k s1 with
      | none => rw [h2] at h; cases h
      | some p =>
        rw [h2] at h; simp only [Option.map_some, Option.some.injEq, Prod.mk.injEq] at h
        obtain ⟨rfl, rfl⟩ := h
        obtain ⟨c1, hc1, hr1⟩ := mstep_sound s s1 n1 c h1 hr
        obtain ⟨c2, hc2, hr2⟩ := mrun_sound k s1 p.1 p.2 c1 h2 hr1
        exact ⟨c2, steps_seq trans hc1 hc2, hr2⟩
    · cases h

end H115779
