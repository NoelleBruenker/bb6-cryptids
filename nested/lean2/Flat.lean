import Countdown

/-!
## Accounting for carries before they occur

The effective counter (c,P) has one fewer exceptional case than (a,p).
Between writes of new digits, every pair just subtracts 1 from c.
A carry may be paid for in advance. Even runs of appended zeros preserve
this accounting, so one can plan a complete sequence of fuel words
without finding the time of each carry separately.
-/

namespace H115779.Bin

/-- h is a power of two. It measures the position of the left edge. -/
def Power (h : Nat) := ∃ k : Nat, h = 2^k

theorem Power.pos {h} (hh : Power h) : 0 < h := by
  obtain ⟨k,rfl⟩ := hh
  exact Nat.two_pow_pos k

theorem Power.double {h} (hh : Power h) : Power (2*h) := by
  obtain ⟨k,rfl⟩ := hh
  exact ⟨k+1, by rw [Nat.pow_succ,Nat.mul_comm]⟩

theorem Power.gap {h} (hh : Power h) (k : Nat) (lt : 2^k < 2*h) : 2^k ≤ h := by
  obtain ⟨j,rfl⟩ := hh
  by_cases e : k ≤ j
  · exact Nat.pow_le_pow_right (by decide) e
  · have g := Nat.pow_le_pow_right (n:=2) (by decide) (show j+1 ≤ k by omega)
    rw [Nat.pow_succ] at g
    omega

/-- With h the last power of two to be crossed, these are respectively
after both carries, before a small carry and before a large carry.
The large case uses 2*h as the leading power. -/
inductive Flat : Nat → Nat → Nat → Nat → Prop where
  | paid {a p h} (pw : Power h) (t : a < 2*h) (s : h ≤ p) : Flat a p a p
  | short {a p h} (pw : Power h) (lo : h ≤ a) (hi : a < 2*h) (s : 2*p+2 ≤ h) :
      Flat a p (a+h) (p+h)
  | long {a p h} (pw : Power h) (lo : 2*h ≤ a) (hi : a < 4*h) (l : h ≤ p) (u : p < 2*h) :
      Flat a p (a+10*h) (p+3*h)

theorem Flat.align {a p c v} (h : Flat a p c v) : a%2 = c%2 := by
  cases h with
  | paid => rfl
  | long => omega
  | @short h pw lo hi s =>
    obtain ⟨_|k,rfl⟩ := pw
    · simp at s
    · rw [Nat.pow_succ]; omega

theorem Flat.finish {a p v} (h : Flat a p 0 v) : a = 0 ∧ p = v := by
  generalize he : 0 = c at h
  cases h <;> omega

theorem Flat.live {a p c v} (h : Flat a p c v) (hc : 0<c) : 0<a := by
  cases h <;> omega

theorem Tick.regular {a p a' p'} (t : Tick a p a' p') (h : Regular a p) :
    a' = a-1 ∧ p' = p := by
  cases t with
  | sub => exact ⟨rfl,rfl⟩
  | small k e =>
    have := h.2 (k+1) rfl
    rw [Nat.pow_succ] at this
    omega
  | large k l e => have := h.2 k rfl; omega

theorem Tick.short {a p a' p'} (t : Tick a p a' p') (pw : Power a) (s : 2*p+2 ≤ a) :
    a' = 2*a-1 ∧ p' = p+a := by
  cases t with
  | sub h =>
    obtain ⟨k,rfl⟩ := pw
    have := h.2 k rfl
    omega
  | small => exact ⟨rfl,rfl⟩
  | large => omega

theorem Tick.long {a p a' p'} (t : Tick a p a' p') (pw : Power a) (s : a/2 ≤ p) (u : p<a) :
    a' = 4*a-1 ∧ p' = p-a/2 := by
  cases t with
  | sub h =>
    obtain ⟨k,rfl⟩ := pw
    have := h.2 k rfl
    omega
  | small k e => rw [Nat.pow_succ] at s; omega
  | large => exact ⟨rfl,rfl⟩

theorem Flat.tick {a p c v a' p'} (f : Flat a p c v) (t : Tick a p a' p') :
    Flat a' p' (c-1) v := by
  have ha := t.pos
  cases f with
  | paid pw hi s =>
    obtain ⟨rfl,rfl⟩ := t.regular ⟨ha,fun k e => by
      have := pw.gap k (by omega)
      omega⟩
    exact .paid pw (by omega) s
  | @short h pw lo hi s =>
    by_cases e : a=h
    · subst h
      obtain ⟨rfl,rfl⟩ := t.short pw s
      rw [show a+a-1=2*a-1 by omega]
      exact .paid pw (by omega) (by omega)
    · have r : Regular a p := by
        refine ⟨ha,?_⟩
        intro k hk
        have := pw.gap k (by omega)
        omega
      obtain ⟨rfl,rfl⟩ := t.regular r
      rw [show a+h-1=a-1+h by omega]
      exact .short pw (by omega) (by omega) s
  | @long h pw lo hi l u =>
    by_cases e : a=2*h
    · subst a
      obtain ⟨ea,ep⟩ := t.long pw.double (by omega) u
      rw [ea,ep,show 2*h+10*h-1=4*(2*h)-1+2*(2*h) by omega,
        show p+3*h=p-2*h/2+2*(2*h) by omega]
      exact .short pw.double.double (by omega) (by omega) (by omega)
    · have r : Regular a p := by
        refine ⟨ha,?_⟩
        intro k hk
        have := pw.double.gap k (by omega)
        omega
      obtain ⟨rfl,rfl⟩ := t.regular r
      rw [show a+10*h-1=a-1+10*h by omega]
      exact .long pw (by omega) (by omega) l u

/-- Doubling both coordinates, with arbitrary low bits. -/
theorem Flat.extend {a p c v} (f : Flat a p c v) {e d : Nat} (he : e≤1) (hd : d≤1) :
    Flat (2*a+e) (2*p+d) (2*c+e) (2*v+d) := by
  cases f with
  | paid pw hi s => exact .paid pw.double (by omega) (by omega)
  | @short h pw lo hi s =>
    rw [show 2*(a+h)+e=2*a+e+2*h by omega, show 2*(p+h)+d=2*p+d+2*h by omega]
    exact .short pw.double (by omega) (by omega) (by omega)
  | @long h pw lo hi l u =>
    rw [show 2*(a+10*h)+e=2*a+e+10*(2*h) by omega, show 2*(p+3*h)+d=2*p+d+3*(2*h) by omega]
    exact .long pw.double (by omega) (by omega) (by omega) (by omega)

end H115779.Bin
