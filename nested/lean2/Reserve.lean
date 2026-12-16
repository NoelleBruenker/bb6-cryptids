import Safe

/-!
## Accounting at the end of a child frame

Suppose the child had scale h and consumed r trailing zeros, with
C pairs of sweeps remaining. Its internal runs are even. Its code v
therefore describes the same blocks with one extra leading zero.

If the walker adds a block of at least r+1 ones and some zeros to
that code, the new budget is bounded by the old one plus 3h minus
the added ones, all multiplied by the same scale factor. This is the
cancellation that lets us handle arbitrarily early internal calls.
-/

namespace H115779.Bin

structure Supply (C v r h : Nat) : Prop where
  pos : 0<C
  even : C%2=0
  src : ∃ j bs, 0<j ∧ EvenRuns bs ∧ width j bs=h ∧
    Traverse (capacity j-1) (base j) bs (C+r) v

namespace Supply

theorem of_path {j bs c v r} (hj : 0<j) (he : EvenRuns bs)
    (t : Traverse (capacity j-1) (base j) bs c v) (hr : r%2=1) (lt : r<c) :
    Supply (c-r) v r (width j bs) := by
  have := t.odd (cap_odd hj)
  refine ⟨by omega,by omega,j,bs,hj,he,rfl,?_⟩
  rw [Nat.sub_add_cancel (by omega)]
  exact t

theorem bounds {C v r h} (s : Supply C v r h) :
    Power h ∧ 2≤h ∧ h≤v ∧ v<2*h := by
  obtain ⟨j,bs,hj,_,rfl,t⟩ := s.src
  have g := t.bounds
  exact ⟨width_power _ _,width_two hj _,g.1,g.2.1⟩

theorem safe {C v r h} (s : Supply C v r h) : SafeCode v (C+r) := by
  obtain ⟨j,bs,hj,he,rfl,t⟩ := s.src
  refine ⟨j+1,bs,by omega,(t.copy hj he).1,?_⟩
  intro c p u
  rw [width_succ,t.shift u]
  have := width_pos j bs
  omega

theorem extend {C v r h T L b : Nat} (s : Supply C v r h) (le : r+1≤T)
    (hb : (C-1)*2^(T+L+1)≤b) :
    SafeCode (((2*v+1)*2^T-1)*2^L) b := by
  obtain ⟨j,bs,hj,he,rfl,t⟩ := s.src
  refine ⟨j+1,bs++[(T-1,L)],by omega,?_,?_⟩
  · rw [bits_last,(t.copy hj he).1,Nat.sub_add_cancel (show 1≤T by omega),
      Nat.pow_succ _ L,←Nat.mul_assoc,Nat.mul_comm _ 2]
  · intro c p u
    obtain ⟨x,y,g,lt,rfl,_⟩ := u.last
    have := t.shift g
    have two := width_two hj bs
    have e := Nat.mul_le_mul_right (2^(T+L+1))
      (show x-(T-1) ≤ C-1 + 2*(2*width j bs) by omega)
    rw [Nat.add_mul (C-1),Nat.mul_assoc 2] at e
    have a := nextC_succ lt L
    rw [Nat.sub_add_cancel (show 1≤T by omega)] at a
    rw [width_last,width_succ,Nat.sub_add_cancel (show 1≤T by omega)]
    omega

end Supply
end H115779.Bin
