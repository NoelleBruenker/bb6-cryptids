import Safe

/-!
## Returning without an internal call

A safe frame pays its carry before reaching the end marker. The
ordinary Q sweep exchanges the tracks. Its output therefore needs
one of two carry adjustments. Both give a safe next frame.
-/
namespace H115779.Bin
open TM Counter

def leadA (a p : Nat) := 4*(p ^^^ (a/2))+2
def leadP (a p : Nat) := 2*(a ^^^ (p ^^^ (a/2)))+1

theorem qA_scale (a p t : Nat) : qA a p t = leadA a p * 2^t - 2 := by
  let x := p ^^^ (a/2)
  change 2*((2*x+1)*2^t-1) = (4*x+2)*2^t-2
  rw [show 4*x+2=2*(2*x+1) by omega, Nat.mul_assoc]
  omega

theorem qP_scale (a p t : Nat) : qP a p t = leadP a p * 2^t - 1 := by
  induction t with
  | zero =>
    simp only [qP,leadP,Nat.pow_zero,Nat.mul_one,Nat.add_sub_cancel]
    rw [xor_low]
    simp
  | succ t ih =>
    let x := p ^^^ (a/2)
    have h : 0 < (2*x+1)*2^t := Nat.mul_pos (by omega) (Nat.two_pow_pos t)
    have le : 0 < (leadP a p)*2^t := Nat.mul_pos (by unfold leadP; omega) (Nat.two_pow_pos t)
    have he : (2*x+1)*2^(t+1)-1=2*((2*x+1)*2^t-1)+1 := by
      rw [Nat.pow_succ,←Nat.mul_assoc]; omega
    change (2*a*2^(t+1) ^^^ ((2*x+1)*2^(t+1)-1)) = _
    rw [he, Nat.pow_succ, ← Nat.mul_assoc, Nat.mul_comm _ 2, xor_low,
      show (2*((2*x+1)*2^t-1)+1)/2=(2*x+1)*2^t-1 by omega,
      show (2*((2*x+1)*2^t-1)+1)%2=1 by omega]
    change 2*qP a p t+1=_
    rw [ih,← Nat.mul_assoc]
    omega

/-- At scale h the outgoing counter begins between 4h and 8h,
before adding the common low digits. The other track begins below 4h.
The leading bit of this track decides which carry is needed. -/
theorem q_output {a p h : Nat} (pw : Power h) (lo : h≤p) (hi : p<2*h)
    (lt : a<2*h) {t : Nat} (ht : 0<t) :
    ∃ c v, Flat (qA a p t) (qP a p t) c v ∧ SafeCode v c ∧ 0<c := by
  let X := h*2^t
  have px : Power X := pw.scale t
  have hx := px.pos
  have hw : 2≤2^t := Nat.pow_le_pow_right (n:=2) (i:=1) (by decide) ht
  have lx := pw.xor_ge lo (show a/2<h by omega)
  have ux := pw.double.xor_lt hi (show a/2<2*h by omega)
  have uq := pw.double.xor_lt lt ux
  have la := Nat.mul_le_mul_right (2^t) (show 4*h+1 ≤ leadA a p by unfold leadA; omega)
  have ua := Nat.mul_le_mul_right (2^t) (show leadA a p ≤ 8*h by unfold leadA; omega)
  have up := Nat.mul_le_mul_right (2^t) (show leadP a p ≤ 4*h by unfold leadP; omega)
  rw [Nat.succ_mul,Nat.mul_assoc] at la
  rw [Nat.mul_assoc] at ua up
  have al : 4*X ≤ qA a p t := by rw [qA_scale]; unfold X; omega
  have au : qA a p t < 8*X := by rw [qA_scale]; unfold X; omega
  have pu : qP a p t < 4*X := by rw [qP_scale]; unfold X; omega
  by_cases e : 2*X ≤ qP a p t
  · have f := Flat.long (a:=qA a p t) (p:=qP a p t) px.double
      (by omega) (by omega) e (by omega)
    exact ⟨_,_,f,SafeCode.range px.double.double.double (by omega) (by omega)
      (by omega),by omega⟩
  · have f := Flat.short (a:=qA a p t) (p:=qP a p t) px.double.double
      (by omega) (by omega) (by omega)
    exact ⟨_,_,f,SafeCode.range px.double.double (by omega) (by omega)
      (by omega),by omega⟩

theorem Frame.direct {f : Frame} (safe : f.Safe) {c v}
    (path : Traverse (capacity f.j-1) (base f.j) f.bs c v) (endOk : f.r≤c) :
    Recur f.pos := by
  obtain ⟨hj,hr,g⟩ := safe
  obtain ⟨lo,hi,_⟩ := path.bounds
  have pw := width_power f.j f.bs
  have hc : c-f.r < 2*width f.j f.bs := by have := g c v path; omega
  obtain ⟨l,h,e⟩ := inner_end hj path endOk (show Marked T0 from rfl)
  obtain ⟨ea,ep⟩ := paid_coords h pw lo hi hc
  obtain ⟨x,y,hq,hc',hx⟩ := q_output pw lo hi hc hr
  have q : Flat (l.W f.r).inc.a (l.W f.r).inc.p x y := by
    rw [(q_bits _ _).1,(q_bits _ _).2,ea,ep]
    exact hq
  exact (Recur.of_X (l:=(l.W f.r).inc) (t:=0) q hc' hx).pre (e.trans (end_gate l hr))

end H115779.Bin
