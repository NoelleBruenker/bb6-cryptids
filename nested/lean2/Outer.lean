import Blocks
import MacroInv

/-!
## The ordinary right end and the initial frame

At the end marker the last sweep uses Q, which changes the final
digit and appends a zero. The resulting outer counter runs to its
next nest. The first frame comes from the concrete run from blank.
-/

namespace H115779.Bin
open TM Counter

theorem Power.scale {h} (ph : Power h) (r : Nat) : Power (h*2^r) := by
  obtain ⟨k,rfl⟩ := ph
  exact ⟨k+r, (Nat.pow_add ..).symm⟩

theorem Power.compare {h k} (ph : Power h) (pk : Power k) (lt : h < 2*k) : h ≤ k := by
  obtain ⟨i,rfl⟩ := ph
  exact pk.gap i lt

theorem paid_coords {a p c v h} (f : Flat a p c v) (pw : Power h)
    (lo : h≤v) (hi : v<2*h) (hc : c<2*h) : a=c ∧ p=v := by
  cases f with
  | paid => exact ⟨rfl,rfl⟩
  | short q =>
    have := pw.compare q (by omega)
    omega
  | long q =>
    have := pw.compare q.double.double (by omega)
    omega

/-- At the final word, the walker encounters blank tape after consuming
a word of size two. -/
theorem end_gate (l : Counter) {t : Nat} (ht : 0 < t) :
    Span 1 (gate (l.X t) T0) (((l.W t).inc.X 0).cfg T0) := by
  have g : steps 7 (gate (l.X t) T0) = some ((l.X t).cfg (fw 0 blank)) := by
    change steps 7 (Yg _ _ (cons false blank)) = _
    rw [cons_false_blank]
    exact yg_to_c_blank _ _
  obtain ⟨n,d,hn,hs,L',he,rfl⟩ := coreX l t (fw 0 blank)
  have f := pc_w2 0 L' _ _ blank he
  rw [Nat.mul_zero, List.replicate_zero, List.append_nil] at f
  have g1 := steps_seq trans g (steps_seq trans hs (steps_seq trans f (aw_blank _ _)))
  cases t with
  | zero => omega
  | succ t =>
    rw [W,o_succ] at g1 ⊢
    let m:=l.inc.inc.o t
    have q := q_sweep (raw m.cells) m.tail 1
    have e := steps_seq trans g1 (steps_seq trans q (p_to_c _ _))
    change Span 1 _ ((m.push 2 |>.push 0).cfg T0)
    simp only [cfg, cells, Counter.tail, List.append_assoc, List.singleton_append]
    exact (Span.of_steps e).weaken (by omega)

/-- The arithmetic performed by the final word, before carry accounting. -/
def qA (a p t : Nat) := 2*((2*(p ^^^ (a/2))+1)*2^t-1)
def qP (a p t : Nat) := (2*a*2^t) ^^^ ((2*(p ^^^ (a/2))+1)*2^t-1)

theorem q_bits (l : Counter) (t : Nat) :
    (l.W t).inc.a=qA l.a l.p t ∧ (l.W t).inc.p=qP l.a l.p t := by
  have h := l.W_bits t
  have e : (l.p ^^^ (l.a/2)) = l.b := by
    unfold p
    rw [Nat.xor_assoc, Nat.xor_self,Nat.xor_zero]
  unfold qA qP
  rw [e,a_inc,p_inc,h.1,← h.2,Nat.add_sub_cancel]
  exact ⟨rfl,rfl⟩

/-- Data at an outer nest. r counts trailing zero fuel digits. -/
structure Frame where
  j : Nat
  bs : List Block
  r : Nat
  deriving Repr, DecidableEq

namespace Frame

def pos (f : Frame) : Config := beginFrame f.j (digits f.bs f.r) T0

def first : Frame := ⟨2, [], 6⟩

theorem start : Span 1254 init first.pos := by
  obtain ⟨c,h,hr⟩ := reach_nest1
  have e : c = first.pos := hr
  exact ⟨_,Nat.le_refl _,h.trans (congrArg some e)⟩

end Frame
end H115779.Bin
