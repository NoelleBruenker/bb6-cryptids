import Suffix

/-!
## Returning to the next enlarged word

A live child turns back at the park and reaches the next park, enlarged
by one pair of cells. With one suspended frame, that is the end marker
itself and Q applies. With two, a final pass crosses the remaining
fuel. We keep the concrete counter through both alternatives.
-/
namespace H115779.Bin
open TM Counter

/-- At the enlarged word we know that the next core succeeds, and
know enough about its result to justify either following walk. -/
def Landing (s : Config) (R : Tape) (C v r h : Nat) : Prop :=
  ∃ l m : Counter, Span 0 s (l.cfg R) ∧ Core l m ∧ m.tail≠[] ∧
    Stock m C v r ∧ (2*C=3*h → Settled m)

namespace Landing

theorem of_pump {s ks g T n C v r h} {l : Counter} (a : Supply C v r h)
    (u : Stock l C v r) (ht : l.tail≠[])
    (e : Span n s ((l.push 0).cfg (bump (fuel ks (park g T))))) :
    Landing s (fw g T) C v r h := by
  have z := pump_run l ks (marked_park g T)
  rw [bump_park] at z
  have q := u.pump_run ks
  exact ⟨_,_,(e.trans z).weaken (by omega),coreX (pump l ks) 0,
    tail_inc (tail_inc (tail_pump ht ks)),q.inc2,fun eq => Settled.w q a eq 0⟩

/-- A positive park leaves an odd number of zero digits. For a zero
park, the first ordinary word is used by the half-word rule instead. -/
theorem arrive {l : Counter} {k ks g T C v r h} (a : Supply C v r h)
    (f : Flat l.a l.p C v) (more : k≠0 ∨ ks≠[]) :
    Landing (gate (l.X r) (park k (fuel ks (park g T)))) (fw g T) C v r h := by
  obtain ⟨m,hp⟩ := pair_of_pos l (f.live a.pos)
  have f' := f.tick hp.tick
  cases k with
  | succ k =>
    have u := park_pos hp r k (marked_fuel ks (marked_park g T))
    exact of_pump a ((Stock.of_X (t:=r+1) a f' (by omega)).zeros k) (tail_z (tail_X m _) _) u
  | zero =>
    cases ks with
    | nil => simp at more
    | cons k ks =>
      have u := park_zero l r k (marked_fuel ks (marked_park g T))
      cases k with
      | succ k =>
        rw [show 2*(k+1)=2*k+1+1 by omega,z_succ,
          show 2*k+1=1+2*k by omega,z_add] at u
        have h0 := Stock.of_W (t:=r+1) a f (by omega)
        have ne : ((l.W (r+1)).push 0).tail≠[] := by simp [Counter.tail]
        exact of_pump a (h0.zeros k) (tail_z ne _) u
      | zero =>
        change Span 1 _ ((l.W (r+1)).cfg (bump (fuel ks (park g T)))) at u
        have q := hp.coreW (r+1)
        have h0 := Stock.of_X (t:=r+1+1) a f' (by omega)
        cases ks with
        | nil =>
          rw [fuel,bump_park] at u
          have odd : (C-1)%2=1 := by have := a.even; have := a.pos; omega
          exact ⟨_,_,u.weaken (by omega),q,tail_X _ _,h0,
            fun _ => Settled.x f' odd (a.safe.up (by omega))⟩
        | cons i is =>
          rw [fuel,bump_fw] at u
          have d := triple_core q i (marked_fuel is (marked_park g T))
          exact of_pump a (h0.zeros i) (tail_z (tail_X m _) _) (u.trans d)

theorem at_end {s C v r h} (u : Landing s (fw 0 blank) C v r h)
    (a : Supply C v r h) : Recur s := by
  obtain ⟨l,m,e,g,ht,st,_⟩ := u
  obtain ⟨n,c,hn,hs,L',he,rfl⟩ := g (fw 0 blank)
  have f := pc_w2 0 L' _ _ blank he
  rw [Nat.mul_zero, List.replicate_zero, List.append_nil] at f
  have q := (Span.of_steps (steps_seq trans hs f)).trans (end_aw m ht)
  exact (st.end_inc a).pre (e.trans q)

theorem before_fuel {s k ks C v r h} (u : Landing s (fw k (fuel ks T0)) C v r h)
    (eq : 2*C=3*h) : Recur s := by
  obtain ⟨l,m,e,g,_,_,ready⟩ := u
  exact ((ready eq).walk g k ks).pre e

end Landing

theorem two_adjacent {l : Counter} {C v r h} (a : Supply C v r h)
    (f : Flat l.a l.p C v) : Recur (gate (l.X r) (park 0 T0)) := by
  obtain ⟨m,hp⟩ := pair_of_pos l (f.live a.pos)
  let T := cons false (cons true (cons false blank))
  have start : steps 7 (gate (l.X r) (park 0 T0)) =
      some ((l.X r).cfg (fw 0 T)) := yg_to_c_00 _ _ T
  obtain ⟨n,c,hn,hs,L',he,rfl⟩ := coreX l r (fw 0 T)
  have g := pc_w2 0 L' _ _ T he
  rw [Nat.mul_zero,List.replicate_zero,List.append_nil] at g
  have u := steps_seq trans start (steps_seq trans hs (steps_seq trans g (aw_h1_end_enc _ _)))
  obtain ⟨t,d,hr,hd,U,b,rfl⟩ := hp.coreW r (park 1 blank)
  have q := steps_seq trans u (steps_seq trans hd (pc_f_end_enc 1 U _ _ b))
  have e : Span 0 (gate (l.X r) (park 0 T0)) (((m.X (r+1)).z 2).cfg T0) := by
    simp only [cfg,z,cells_put,tail_put]
    exact (Span.of_steps q).weaken (by omega)
  exact ((Stock.of_X (t:=r+1) a (f.tick hp.tick) (by omega)).end_zero a).pre e

theorem return_one {l : Counter} {C v r h} (a : Supply C v r h)
    (f : Flat l.a l.p C v) (k ks) : Recur (gate (l.X r) (park k (fuel ks T0))) := by
  by_cases more : k≠0 ∨ ks≠[]
  · exact (Landing.arrive (g:=0) (T:=blank) a f more).at_end a
  · have hk : k=0 := by omega
    have hs : ks=[] := by by_cases hg : ks=[] <;> simp_all
    subst k ks
    exact two_adjacent a f

theorem return_two {l : Counter} {C v r h} (a : Supply C v r h)
    (f : Flat l.a l.p C v) (eq : 2*C=3*h) (k ks g ds) (ne : ks≠[]) :
    Recur (gate (l.X r) (park k (fuel ks (park g (fuel ds T0))))) :=
  (Landing.arrive a f (Or.inr ne)).before_fuel eq

end H115779.Bin
