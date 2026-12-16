import Descent

/-!
## Returning through a park

A parked word A(k) has 3k+1 copies of 10 after 00. An ordinary
word B(k) has 3k+2. Passing through a positive park adds one copy to
the next word. An enlarged B(k) passes this effect along. An enlarged
A(k) becomes an ordinary B(k).
-/

namespace H115779.Bin
open TM Counter

/-- Add one 10 pair to the first word. -/
def bump (R : Tape) := app [false,false,true,false] (TM.tail (TM.tail R))
def triple (k : Nat) (R : Tape) := app [false,false] (rep k W6 (app W6 R))

theorem bump_park (k : Nat) (R : Tape) : bump (park k R) = fw k R := by
  rw [fw_eq]
  rfl

theorem bump_fw (k : Nat) (R : Tape) : bump (fw k R) = triple k R := by
  have g := rep_rotate k [true,false] W6 W6 rfl (app [true,false,true,false] R)
  change app [false,false] (app [true,false] (rep k W6 (app [true,false,true,false] R))) = _
  rw [g]
  rfl

theorem two_zeros {T : Tape} (h : Marked T) : ∃ U, T=cons false (cons false U) :=
  ⟨cons true (skip T),h⟩

theorem triple_core {l m} (h : Core l m) (k) {R : Tape} (hr : Marked R) :
    Span 1 (l.cfg (triple k R)) (((m.z (2*k)).push 0).cfg (bump R)) := by
  obtain ⟨U,rfl⟩ := two_zeros hr
  obtain ⟨n,c,hn,hs,L',he,rfl⟩ := h (ww3 k (cons false U))
  have g := pc_w3 k L' _ _ (cons false U) he
  have e := steps_seq trans hs (steps_seq trans g (dp_to_c _ _ U))
  simp only [cfg,z,cells,cells_put,Counter.tail,tail_put]
  exact ⟨_,by omega,e⟩

/-- Turning at a positive park leaves a word divisible by three. -/
theorem enter_triple (l : Counter) (t k : Nat) (R : Tape) :
    Span 1 (gate (l.X t) (park (k+1) R)) ((l.W t).cfg (triple k R)) := by
  let V := rep k W6 R
  let U := app [true,false,true,false] V
  let T := app [false,false,true,false,true,true,false] U
  have e : steps 7 (gate (l.X t) (park (k+1) R)) = some ((l.X t).cfg T) :=
    yg_to_c_010 _ _ U
  obtain ⟨n,c,hn,hs,L',he,rfl⟩ := coreX l t T
  have h1 := pc_to_xw L' _ _ (cons false U) he
  have h2 := xw_to_c (raw (l.W t).cells) (l.W t).tail (cons false U)
  have g := rep_rotate k W6 W6 W6 rfl R
  unfold triple
  rw [←g]
  exact ⟨_,by omega,steps_seq trans e (steps_seq trans hs (steps_seq trans h1 h2))⟩

theorem park_pos {l m} (h : Pair l m) (t k : Nat) {R : Tape} (hr : Marked R) :
    Span 2 (gate (l.X t) (park (k+1) R))
      ((((m.X (t+1)).z (2*k)).push 0).cfg (bump R)) :=
  (enter_triple l t k R).trans (triple_core (h.coreW t) k hr)

/-- A zero park followed by a fuel word uses the half-word rule. -/
theorem park_zero (l : Counter) (t k : Nat) {R : Tape} (hr : Marked R) :
    Span 1 (gate (l.X t) (park 0 (fw k R))) (((l.W (t+1)).z (2*k)).cfg (bump R)) := by
  obtain ⟨U,rfl⟩ := two_zeros hr
  let T := hw2 k (cons false (cons false U))
  have a : steps 7 (gate (l.X t) (park 0 (fw k (cons false (cons false U))))) =
      some ((l.X t).cfg (fw 0 T)) := yg_to_c_00 _ _ T
  obtain ⟨n,c,hn,hs,L',he,rfl⟩ := coreX l t (fw 0 T)
  have g := pc_w2 0 L' _ _ T he
  rw [Nat.mul_zero, List.replicate_zero, List.append_nil] at g
  have b := aw_half2_enc k 0 (raw (l.W t).cells) (l.W t).tail U
  have endstep := steps_seq trans a (steps_seq trans hs (steps_seq trans g b))
  rw [W,o_succ]
  simp only [cfg,W,o,z,cells_put,cells,tail_put,Counter.tail] at endstep ⊢
  refine (Span.of_steps endstep).weaken ?_
  omega

/-- The arithmetic on the left during a string of enlarged words. -/
def pump (l : Counter) (ks : List Nat) : Counter :=
  ks.foldl (fun u k => u.inc.inc.z (2*k)) l

theorem pump_run (l : Counter) (ks : List Nat) {R : Tape} (hr : Marked R) :
    Span 0 ((l.push 0).cfg (bump (fuel ks R))) (((pump l ks).push 0).cfg (bump R)) := by
  induction ks generalizing l with
  | nil => exact Span.refl _
  | cons k ks ih =>
    rw [fuel,bump_fw]
    have h := triple_core (coreX l 0) k (marked_fuel ks hr)
    exact (h.trans (ih (l.W 0 |>.z (2*k)))).weaken (by omega)

theorem tail_z {l : Counter} (h : l.tail≠[]) (k) : (l.z k).tail≠[] := by
  simp [z,h]

theorem tail_inc {l : Counter} (h : l.tail≠[]) : l.inc.tail≠[] := by
  cases l
  · exact False.elim (h rfl)
  · simp [inc,Counter.tail]

theorem tail_X (l : Counter) (t : Nat) : (l.X t).tail≠[] := by
  simp [Counter.X,o,Counter.tail]

theorem tail_pump {l : Counter} (h : l.tail≠[]) (ks) : (pump l ks).tail≠[] := by
  induction ks generalizing l with
  | nil => exact h
  | cons k ks ih => exact ih (tail_z (tail_inc (tail_inc h)) (2*k))

theorem end_aw (l : Counter) (ht : l.tail≠[]) :
    Span 1 (Aw (raw l.cells) l.tail blank) ((l.inc.X 0).cfg T0) := by
  cases l with
  | start d => exact False.elim (ht rfl)
  | push l d =>
    have h := steps_seq trans (aw_blank (raw l.cells) (l.tail++[d]))
      (steps_seq trans (q_sweep _ _ _) (p_to_c _ _))
    change Span 1 _ (((l.push (d+1)).push 0).cfg T0)
    simp only [cfg,cells,Counter.tail,List.append_assoc,List.singleton_append]
    exact (Span.of_steps h).weaken (by omega)

theorem aw_end (L : Tape) (ds : List Nat) :
    Span 1 (Aw L ds T0) (Cw L (ds++[1]) T0) := by
  obtain ⟨L',he,g⟩ := aw_isPC L ds T0
  have h := pc_f_end_enc 0 L' L (ds++[1]) he
  rw [Nat.mul_zero,List.replicate_zero,List.append_nil] at h
  rw [g]
  exact ⟨_,by omega,h⟩

end H115779.Bin
