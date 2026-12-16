import Mixed
import Pump

/-!
## What survives a return through a park

The leading bits are fixed by the child frame. The matched bit pairs
added while returning can be arbitrary. The inequalities include all
of them, regardless of how much fuel was left in the parent.
-/
namespace H115779.Bin
open Counter

def Stock (l : Counter) (C v r : Nat) : Prop :=
  ∃ T L b : Nat, r+1≤T ∧ Mixed l b (((2*v+1)*2^T-1)*2^L) ∧
    (C-1)*2^(T+L) ≤ b ∧ b < (C+1)*2^(T+L)

namespace Stock

theorem of_X {l : Counter} {C v r h} (s : Supply C v r h) (g : Flat l.a l.p (C-1) v)
    {t} (ht : r+1 ≤ t) : Stock (l.X t) C v r := by
  have hp := s.pos
  have he := s.even
  have a := Mixed.of_X g (by omega) t
  rw [Nat.sub_add_cancel hp] at a
  refine ⟨t,0,C*2^t-1,ht,?_,?_⟩
  · rw [Nat.pow_zero,Nat.mul_one]; exact a
  · rw [Nat.add_zero,Nat.sub_mul,Nat.succ_mul C,Nat.one_mul]
    have := Nat.two_pow_pos t
    omega

theorem of_W {l : Counter} {C v r h} (s : Supply C v r h) (g : Flat l.a l.p C v)
    {t} (ht : r ≤ t) : Stock ((l.W t).push 0) C v r := by
  refine ⟨t+1,0,C*2^(t+1),by omega,?_,?_⟩
  · rw [Nat.pow_zero,Nat.mul_one]; exact Mixed.of_W g s.even t
  · rw [Nat.add_zero,Nat.sub_mul,Nat.succ_mul C,Nat.one_mul]
    have := Nat.two_pow_pos (t+1)
    omega

theorem step {l m C v r} (g : Stock l C v r) (d : Nat) (hd : d≤1)
    (f : ∀ b q, Mixed l b q → Mixed m (2*b+d) (2*q)) : Stock m C v r := by
  obtain ⟨T,L,b,ht,h,lo,hi⟩ := g
  refine ⟨T,L+1,2*b+d,ht,?_,?_⟩
  · rw [Nat.pow_succ _ L,←Nat.mul_assoc,Nat.mul_comm _ 2]; exact f _ _ h
  · rw [←Nat.add_assoc,Nat.pow_succ _ (T+L),←Nat.mul_assoc,←Nat.mul_assoc (C+1)]
    omega

theorem inc2 {l C v r} (g : Stock l C v r) : Stock l.inc.inc C v r :=
  g.step 0 (by decide) (fun _ _ h => h.inc2)

theorem zeros {l C v r} (g : Stock l C v r) (k) : Stock (l.z (2*k)) C v r := by
  induction k with
  | zero => exact g
  | succ k ih =>
    rw [show 2*(k+1)=2*k+1+1 by omega,z_succ,z_succ]
    exact ih.step 1 (by decide) (fun _ _ h => h.zz)

theorem pump_run {l C v r} (g : Stock l C v r) (ks) : Stock (pump l ks) C v r := by
  induction ks generalizing l with
  | nil => exact g
  | cons k ks ih => exact ih (g.inc2.zeros k)

theorem code {l C v r h} (g : Stock l C v r) (s : Supply C v r h) :
    ∃ b q, Mixed l b q ∧ SafeCode q (2*b) ∧ 0<b := by
  obtain ⟨T,L,b,ht,u,lo,_⟩ := g
  have hp := s.pos
  have he := s.even
  have pos := Nat.mul_pos (show 0<C-1 by omega) (Nat.two_pow_pos (T+L))
  refine ⟨b,_,u,s.extend (L:=L) ht ?_,by omega⟩
  rw [Nat.pow_succ _ (T+L),←Nat.mul_assoc]
  omega

theorem end_inc {l C v r h} (g : Stock l C v r) (s : Supply C v r h) :
    Recur ((l.inc.X 0).cfg T0) := by
  obtain ⟨b,q,u,hc,hp⟩ := g.code s
  exact Recur.of_X (l:=l.inc) (t:=0) u.inc hc (by omega)

theorem end_zero {l C v r h} (g : Stock l C v r) (s : Supply C v r h) :
    Recur (((l.push 0).X 0).cfg T0) := by
  obtain ⟨b,q,u,hc,hp⟩ := g.code s
  exact Recur.of_X (l:=l.push 0) (t:=0) u.zero (hc.up (by omega)) (by omega)

/-- In the two-call case, the two lead bits determine which carry
will occur if the return does not append any zero digits. -/
theorem deep {l C v r h} (g : Stock l C v r) (s : Supply C v r h) (eq : 2*C=3*h) :
    ∃ X, Power X ∧ 2*X≤l.a ∧ l.a<4*X ∧ l.p<X := by
  obtain ⟨T,L,b,ht,u,lo,hi⟩ := g
  obtain ⟨pw,two,lv,uv⟩ := s.bounds
  let X := h*2^(T+L)
  have px : Power X := pw.scale _
  have lB : X ≤ b := Nat.le_trans (Nat.mul_le_mul_right _ (show h≤C-1 by omega)) lo
  have uB : b < 2*X := by
    unfold X
    rw [←Nat.mul_assoc]
    exact Nat.lt_of_lt_of_le hi (Nat.mul_le_mul_right _ (by omega))
  let q := ((2*v+1)*2^T-1)*2^L
  have lq : 2*X≤q := by
    unfold X q
    rw [Nat.pow_add 2 T,←Nat.mul_assoc h,←Nat.mul_assoc 2,←Nat.mul_assoc 2]
    apply Nat.mul_le_mul_right
    have := Nat.mul_le_mul_right (2^T) (show 2*h≤2*v by omega)
    rw [Nat.succ_mul (2*v)]
    have := Nat.two_pow_pos T
    omega
  have uq : q<4*X := by
    unfold X q
    rw [Nat.pow_add 2 T,←Nat.mul_assoc h,←Nat.mul_assoc 4,←Nat.mul_assoc 4]
    apply Nat.mul_lt_mul_of_pos_right _ (Nat.two_pow_pos L)
    have := Nat.mul_lt_mul_of_pos_right (show 2*v+1<4*h by omega) (Nat.two_pow_pos T)
    omega
  obtain ⟨eb,ec⟩ := paid_coords u.high px
    (show X≤q/2 by omega) (show q/2<2*X by omega) uB
  have el : cross l%2=q%2 := u.low
  have ec' : cross l/2=q/2 := ec
  have ea : l.a=q ^^^ b := by
    rw [← show cross l=q by omega,←eb,cross,Nat.xor_assoc,Nat.xor_self,Nat.xor_zero]
  have la := px.double.xor_ge lq uB
  have ua := px.double.double.xor_lt (x:=q) (y:=b) (by omega) (by omega)
  refine ⟨X,px,by omega,by omega,?_⟩
  unfold p
  exact px.xor_both (by omega) (by omega) (by omega) (by omega)

theorem end_W {l C v r h} (g : Stock l C v r) (s : Supply C v r h) (eq : 2*C=3*h)
    (t : Nat) : Recur ((l.W t).cfg T0) := by
  obtain ⟨X,pw,lo,hi,hp⟩ := g.deep s eq
  have f := Flat.short (a:=l.a) (p:=l.p) pw.double lo (by omega) (by omega)
  exact Recur.of_W (l:=l) (t:=t) f (SafeCode.range pw.double (by omega) (by omega)
    (by omega)) (by have := pw.pos; omega)

end Stock
end H115779.Bin
