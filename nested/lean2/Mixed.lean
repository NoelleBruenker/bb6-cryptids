import Reserve

/-!
## A change of coordinates for the return path

The sweep through an enlarged fuel word doubles both tracks and
adds matched pairs of bits. The exclusive-or of the tracks therefore
just shifts. Mixed keeps the possible carry in the same Flat relation
as before, and tracks one additional low bit.
-/
namespace H115779.Bin
open Counter

def cross (l : Counter) := l.a ^^^ l.b

structure Mixed (l : Counter) (b q : Nat) : Prop where
  high : Flat l.b (cross l/2) b (q/2)
  low : cross l%2=q%2

theorem xor_dbl (a b : Nat) : (2*a ^^^ (2*b))=2*(a ^^^ b) := by
  rw [xor_low,show (2*b)/2=b by omega,show (2*b)%2=0 by omega,Nat.add_zero]

theorem xor_both (a b : Nat) : ((2*a+1) ^^^ (2*b+1))=2*(a ^^^ b) := by
  rw [xor_high,show (2*b+1)/2=b by omega,show (2*b+1)%2=1 by omega]
  rfl

namespace Mixed

theorem out {l b q} (s : Mixed l b q) : Flat (2*l.b) (cross l) (2*b) q := by
  have g := s.high.extend (e:=0) (d:=cross l%2) (by decide) (by omega)
  rw [Nat.add_zero,Nat.add_zero,show 2*(cross l/2)+cross l%2=cross l by omega,
      s.low,show 2*(q/2)+q%2=q by omega] at g
  exact g

theorem inc {l b q} (s : Mixed l b q) : Flat l.inc.a l.inc.p (2*b) q := by
  rw [a_inc,p_inc]
  exact s.out

theorem zero {l b q} (s : Mixed l b q) :
    Flat (l.push 0).a (l.push 0).p (2*b+1) q := by
  have g := s.high.extend (e:=1) (d:=cross l%2) (by decide) (by omega)
  rw [show 2*(cross l/2)+cross l%2=cross l by omega,
      s.low,show 2*(q/2)+q%2=q by omega] at g
  rw [a_zero,p_zero]
  exact g

theorem step {l m : Counter} {b q e d : Nat} (s : Mixed l b q) (he : e≤1) (hd : d≤1)
    (hb : m.b=2*l.b+e) (hq : cross m=2*cross l+d) :
    Mixed m (2*b+e) (2*q+d) := by
  constructor
  · have g := s.high.extend (e:=e) (d:=cross l%2) he (by omega)
    rw [show 2*(cross l/2)+cross l%2=cross l by omega,
        s.low,show 2*(q/2)+q%2=q by omega] at g
    rw [hb,hq,show (2*cross l+d)/2=cross l by omega,show (2*q+d)/2=q by omega]
    exact g
  · rw [hq]; omega

theorem inc2 {l b q} (s : Mixed l b q) : Mixed l.inc.inc (2*b) (2*q) := by
  apply s.step (e:=0) (d:=0) (by decide) (by decide)
  · exact b_inc2 _
  · rw [cross,a_inc2,b_inc2,xor_dbl]; rfl

theorem zz {l b q} (s : Mixed l b q) : Mixed ((l.push 0).push 0) (2*b+1) (2*q) := by
  apply s.step (e:=1) (d:=0) (by decide) (by decide)
  · exact b_zz _
  · rw [cross,a_zz,b_zz,xor_both]; rfl

theorem one {l b q} (s : Mixed l b q) : Mixed (l.push 1) (2*b+1) (2*q+1) := by
  apply s.step (by decide) (by decide)
  · exact b_one _
  · rw [cross,a_one,b_one,xor_low,show (2*l.b+1)/2=l.b by omega,show (2*l.b+1)%2=1 by omega]
    rfl

theorem ones {l b q} (s : Mixed l b q) (t : Nat) :
    Mixed (l.o t) ((b+1)*2^t-1) ((q+1)*2^t-1) := by
  induction t with
  | zero => simp [o,s]
  | succ t ih =>
    have g := ih.one
    rw [o_succ,Nat.pow_succ,←Nat.mul_assoc,←Nat.mul_assoc (q+1)]
    have := Nat.mul_pos (show 0<b+1 by omega) (Nat.two_pow_pos t)
    have := Nat.mul_pos (show 0<q+1 by omega) (Nat.two_pow_pos t)
    rw [show (b+1)*2^t*2-1=2*((b+1)*2^t-1)+1 by omega,
        show (q+1)*2^t*2-1=2*((q+1)*2^t-1)+1 by omega]
    exact g

theorem of_X {l : Counter} {c v} (h : Flat l.a l.p c v) (odd : c%2=1) (t : Nat) :
    Mixed (l.X t) ((c+1)*2^t-1) ((2*v+1)*2^t-1) := by
  have he : cross (l.push 0)=2*l.p := by
    rw [cross,a_zero,b_zero,xor_high,h.align,odd,p]
    rfl
  have g : Mixed (l.push 0) c (2*v) := by
    constructor
    · rw [he,b_zero,show 2*l.p/2=l.p by omega,show 2*v/2=v by omega]; exact h
    · rw [he]; omega
  exact g.ones t

theorem of_W {l : Counter} {c v} (h : Flat l.a l.p c v) (even : c%2=0) (t : Nat) :
    Mixed ((l.W t).push 0) (c*2^(t+1)) ((2*v+1)*2^(t+1)-1) := by
  induction t with
  | zero =>
    have e : cross ((l.W 0).push 0)=4*l.p+1 := by
      change cross (l.inc.inc.push 0)=_
      rw [cross,a_zero,b_zero,a_inc2,b_inc2,xor_high,
        show 2*l.a/2=l.a by omega,show (2*l.a)%2=0 by omega,
        xor_low,h.align,even,p]
      omega
    constructor
    · rw [e,show (4*l.p+1)/2=2*l.p by omega,Nat.pow_one,
        show ((2*v+1)*2-1)/2=2*v by omega,Nat.mul_comm c]
      change Flat l.inc.inc.a _ _ _
      rw [a_inc2]
      exact h.extend (e:=0) (d:=0) (by decide) (by decide)
    · rw [e,Nat.pow_one]; omega
  | succ t ih =>
    have g : Mixed ((l.W (t+1)).push 0) (2*(c*2^(t+1))) (2*((2*v+1)*2^(t+1)-1)+1) := by
      apply ih.step (e:=0) (d:=1) (by decide) (by decide)
      · rw [W,o_succ,b_zero,a_one,b_zero]; rfl
      · rw [W,o_succ,cross,cross,a_zero,b_zero,a_one,b_one,a_zero,b_zero]
        rw [xor_high,show ∀ x : Nat, 2*x/2=x by intro; omega,
          show ∀ x : Nat, 2*x%2=0 by intro; omega]; rfl
    have := Nat.mul_pos (show 0<2*v+1 by omega) (Nat.two_pow_pos (t+1))
    rw [Nat.pow_succ _ (t+1),←Nat.mul_assoc,←Nat.mul_assoc (2*v+1),
        Nat.mul_comm (c*_),
        show (2*v+1)*2^(t+1)*2-1=2*((2*v+1)*2^(t+1)-1)+1 by omega]
    exact g

end Mixed
end H115779.Bin
