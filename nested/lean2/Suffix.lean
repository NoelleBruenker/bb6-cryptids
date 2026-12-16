import Stock

/-!
## Arbitrary pass through the remaining fuel

The final walk appends ones and pairs of zero digits. A W counter can
retain its form through any number of ones. The first pair of zeros
changes it to an X counter. After that the same budget estimate is
preserved by both operations.
-/
namespace H115779.Bin
open TM Counter

inductive Settled : Counter → Prop where
  | x {l : Counter} {c v t} (flat : Flat l.a l.p c v) (odd : c%2=1)
      (code : SafeCode v (c+t)) : Settled (l.X t)
  | w {l : Counter} {C v r h} (g : Stock l C v r) (s : Supply C v r h)
      (eq : 2*C=3*h) (t : Nat) : Settled (l.W t)

namespace Settled

theorem end_ok {l} (a : Settled l) : Recur (l.cfg T0) := by
  cases a with
  | x flat odd code => exact Recur.of_X flat code (by omega)
  | w g s eq t => exact g.end_W s eq t

theorem one {l} (a : Settled l) : Settled (l.push 1) := by
  cases a with
  | @x l c v t flat odd code =>
    rw [show (l.X t).push 1=l.X (t+1) by rw [Counter.X,Counter.X,o_succ]]
    exact .x flat odd (code.up (by omega))
  | @w l C v r h g s eq t =>
    rw [show (l.W t).push 1=l.W (t+1) by rw [W,W,o_succ]]
    exact .w g s eq _

theorem odd_shift (c t : Nat) : ((c+1)*2^(t+1)-1)%2=1 := by
  rw [Nat.pow_succ,←Nat.mul_assoc]
  have := Nat.mul_pos (show 0<c+1 by omega) (Nat.two_pow_pos t)
  omega

theorem zz {l} (a : Settled l) : Settled ((l.push 0).push 0) := by
  cases a with
  | @x l c v t flat odd code =>
    have f := flat_first flat t
    rw [odd] at f
    exact .x (t:=0) f (odd_shift c t) (code.emit_zero 0)
  | @w l C v r h g s eq t =>
    obtain ⟨b,q,u,hc,_⟩ := g.code s
    have e := (u.inc2.ones t).zero
    have p := Nat.mul_pos (show 0<2*b+1 by omega) (Nat.two_pow_pos t)
    rw [show 2*((2*b+1)*2^t-1)+1=(2*b+1)*2^(t+1)-1 by
      rw [Nat.pow_succ,←Nat.mul_assoc]; omega] at e
    have sc := (SafeCode.up hc (Nat.le_add_right _ t)).emit_zero (c:=2*b) (t:=t) 0
    simp only [emit,Nat.add_zero,Nat.pow_zero,Nat.mul_one] at sc
    exact .x (l:=(l.W t).push 0) (t:=0) e (odd_shift (2*b) t) sc

theorem zeros {l} (a : Settled l) (k) : Settled (l.z (2*k)) := by
  induction k with
  | zero => exact a
  | succ k ih =>
    rw [show 2*(k+1)=2*k+1+1 by omega,z_succ,z_succ]
    exact ih.zz

theorem fuel {l} (a : Settled l) (ks) : Settled (l.put (walkD ks)) := by
  induction ks generalizing l with
  | nil => exact a
  | cons k ks ih =>
    rw [walkD,put_append,put_append]
    exact ih (a.one.zeros k)

theorem walk {l m} (a : Settled m) (g : Core l m) (k ks) :
    Recur (l.cfg (fw k (H115779.fuel ks T0))) := by
  obtain ⟨n,c,hn,hs,L',he,rfl⟩ := g (fw k (H115779.fuel ks T0))
  have b := steps_seq trans hs (steps_seq trans (pc_w2 k L' _ _ (H115779.fuel ks T0) he)
    (aw_fuel ks _ _ T0))
  have u := (Span.of_steps b).trans (aw_end _ _)
  have f := (((a.zeros k).fuel ks).one).end_ok
  simp only [cfg,cells,cells_put,Counter.tail,tail_put,z] at f
  exact f.pre u

end Settled
end H115779.Bin
