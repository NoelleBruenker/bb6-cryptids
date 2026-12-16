import Paired

/-!
## A countdown with two carry rules

For an ordinary pair of turns, a decreases by one and p does not
change. The other cases occur when a is a power of two and p < a.
The equations use the prefix l of X(l,t) or W(l,t).
-/

namespace H115779.Bin
open Counter

/-- A nonzero countdown can be doubled without a carry unless its
leading edge consists of a single boundary. -/
def Regular (a p : Nat) : Prop := 0 < a ∧ ∀ k : Nat, a = 2^k → a ≤ p

inductive Tick : Nat → Nat → Nat → Nat → Prop where
  | sub {a p : Nat} (h : Regular a p) : Tick a p (a-1) p
  | small {p : Nat} (k : Nat) (h : p < 2^k) :
      Tick (2^(k+1)) p (2*2^(k+1)-1) (p+2^(k+1))
  | large {p : Nat} (k : Nat) (h : 2^k / 2 ≤ p) (e : p < 2^k) :
      Tick (2^k) p (4*2^k-1) (p-2^k/2)

theorem Tick.pos {a p c q} (h : Tick a p c q) : 0 < a := by
  cases h with
  | sub h => exact h.1
  | small | large => exact Nat.two_pow_pos _

theorem Regular.double {a p : Nat} (h : Regular a p) (d : Nat) : Regular (2*a) (2*p+d) := by
  refine ⟨by have := h.1; omega, ?_⟩
  rintro (_|k) hk
  · simp only [Nat.pow_zero] at hk; omega
  · rw [Nat.pow_succ] at hk
    have := h.2 k (by omega)
    omega

theorem tick_congr {a p c q a' p' c' q' : Nat} (h : Tick a p c q)
    (e : a=a') (f : p=p') (g : c=c') (i : q=q') : Tick a' p' c' q' := e ▸ f ▸ g ▸ i ▸ h

theorem Tick.double {a p c q} (h : Tick a p c q) (e : a = 1 → p ≠ 0)
    (d : Nat) (hd : d ≤ 1) : Tick (2*a) (2*p+d) (2*c+1) (2*q+d) := by
  cases h with
  | sub hr =>
    have := hr.1
    rw [show 2*(a-1)+1=2*a-1 by omega]
    exact .sub (hr.double d)
  | small k hup =>
    have g := Tick.small (p := 2*p+d) (k+1) (by rw [Nat.pow_succ]; omega)
    have := Nat.two_pow_pos (k+1)
    rw [Nat.pow_succ _ (k+1)] at g
    exact tick_congr g (by omega) rfl (by omega) (by omega)
  | @large p k hlo hup =>
    cases k with
    | zero => simp at e hup; omega
    | succ k =>
      have g := Tick.large (p := 2*p+d) (k+1+1)
        (by simp only [Nat.pow_succ] at hlo ⊢; omega)
        (by rw [Nat.pow_succ]; omega)
      have := Nat.two_pow_pos k
      simp only [Nat.pow_succ] at g hlo hup ⊢
      exact tick_congr g (by omega) rfl (by omega) (by omega)

theorem Tick.complements {a p c q} (h : Tick a p c q) (e : a = 1 → p ≠ 0) : a%2 = 1-c%2 ∧ c%2 = 1-a%2 := by
  cases h with
  | sub hr => have := hr.1; omega
  | small k => rw [Nat.pow_succ]; have := Nat.two_pow_pos k; omega
  | large k =>
    cases k with
    | zero => simp at e; omega
    | succ k => rw [Nat.pow_succ]; have := Nat.two_pow_pos k; omega

namespace Counter

theorem single {l : Counter} (ha : l.a=1) (hp : l.p=0) : l = start 0 := by
  unfold p at hp
  rw [ha] at hp
  have hb : l.b = 0 := by simpa using hp
  cases l with
  | start d =>
    cases d with
    | zero => rfl
    | succ d =>
      change (start d).inc.a = 1 at ha
      rw [a_inc] at ha
      omega
  | push l d =>
    cases d with
    | zero =>
      rw [b_zero] at hb
      rw [a_zero] at ha
      have := l.tracks_ne
      omega
    | succ d =>
      change (l.push d).inc.a = 1 at ha
      rw [a_inc] at ha
      omega

theorem even_regular (l : Counter) (k : Nat) :
    Regular (l.push (2*k)).a (l.push (2*k)).p := by
  induction k with
  | zero =>
    simp only [Nat.mul_zero, a_zero, p_zero]
    refine ⟨by omega, ?_⟩
    rintro (_|n) h
    · simp only [Nat.pow_zero] at h
      rw [show l.b=0 by omega, Nat.xor_zero]
      have := l.tracks_ne
      omega
    · rw [Nat.pow_succ] at h; omega
  | succ k ih =>
    rw [show l.push (2*(k+1)) = (l.push (2*k)).inc.inc by simp only [inc]; congr 1,
      a_inc2,p_inc2]
    exact ih.double _

theorem tick_even (l : Counter) (k : Nat) :
    Tick (l.push (2*k)).a (l.push (2*k)).p (l.inc.z (2*k)).a (l.inc.z (2*k)).p := by
  induction k with
  | zero =>
    have h := Tick.sub (even_regular l 0)
    simp only [Nat.mul_zero, a_zero, p_zero, Nat.add_sub_cancel] at h
    simp only [Nat.mul_zero, z, List.replicate_zero, put_nil, a_inc, p_inc, a_zero, p_zero]
    exact h
  | succ k ih =>
    have hn (ha : (l.push (2*k)).a=1) (hp : (l.push (2*k)).p=0) : False := by
      cases single ha hp
    rw [show 2*(k+1)=2*k+1+1 by omega, show l.push (2*k+1+1)=(l.push (2*k)).inc.inc from rfl,
      z_succ, z_succ, a_inc2, p_inc2, a_zz, p_zz, ← (ih.complements hn).1]
    exact ih.double hn _ (by omega)

theorem tick_carry (k : Nat) :
    Tick (start (2*k)).a (start (2*k)).p ((start 0).z (2*k+2)).a ((start 0).z (2*k+2)).p := by
  cases k with
  | zero => exact Tick.large (p:=0) 0 (by decide) (by decide)
  | succ k =>
    induction k with
    | zero => exact Tick.large (p:=1) 1 (by decide) (by decide)
    | succ k ih =>
      have hn (ha : (start (2*(k+1))).a=1) (hp : (start (2*(k+1))).p=0) : False := by
        have := single ha hp
        simp at this
      rw [show start (2*(k+1+1))=(start (2*(k+1))).inc.inc by simp only [inc]; congr 1,
        show 2*(k+1+1)+2=2*(k+1)+2+1+1 by omega,
        z_succ, z_succ, a_inc2, p_inc2, a_zz, p_zz, ← (ih.complements hn).1]
      exact ih.double hn _ (by omega)

theorem tick_first (k : Nat) :
    Tick ((start 0).push (2*k+1)).a ((start 0).push (2*k+1)).p
      ((start 0).z (2*k+3)).a ((start 0).z (2*k+3)).p := by
  induction k with
  | zero => exact Tick.small (p:=0) 0 (by decide)
  | succ k ih =>
    have hn (ha : ((start 0).push (2*k+1)).a=1) (hp : ((start 0).push (2*k+1)).p=0) : False := by
      cases single ha hp
    rw [show (start 0).push (2*(k+1)+1) = ((start 0).push (2*k+1)).inc.inc by
      simp only [inc]; congr 1, show 2*(k+1)+3=2*k+3+1+1 by omega,
      z_succ, z_succ, a_inc2, p_inc2, a_zz, p_zz, ← (ih.complements hn).1]
    exact ih.double hn _ (by omega)

theorem tick_pass {l m : Counter} (ne : l ≠ start 0) (h : Tick l.a l.p m.a m.p) (k : Nat) :
    Tick (l.push (2*k+1)).a (l.push (2*k+1)).p (m.inc.z (2*k+1)).a (m.inc.z (2*k+1)).p := by
  induction k with
  | zero =>
    have hn (ha : l.a=1) (hp : l.p=0) : False := ne (single ha hp)
    change Tick (l.push 1).a (l.push 1).p (m.inc.push 0).a (m.inc.push 0).p
    rw [a_one, p_one, a_zero, b_inc, p_zero, a_inc, b_inc, xor_low, ← (h.complements hn).2]
    exact h.double hn _ (by omega)
  | succ k ih =>
    have hn (ha : (l.push (2*k+1)).a=1) (hp : (l.push (2*k+1)).p=0) : False := by
      cases single ha hp
    rw [show 2*(k+1)+1=2*k+1+1+1 by omega, show l.push (2*k+1+1+1)=(l.push (2*k+1)).inc.inc from rfl,
      z_succ, z_succ, a_inc2, p_inc2, a_zz, p_zz, ← (ih.complements hn).1]
    exact ih.double hn _ (by omega)

theorem Pair.tick {l m : Counter} (h : Pair l m) : Tick l.a l.p m.a m.p := by
  induction h with
  | even l k => exact tick_even l k
  | carry k => exact tick_carry k
  | first k => exact tick_first k
  | pass k ne _ ih => exact tick_pass ne ih k

/-- Every positive a takes a pair of core steps. -/
theorem pair_of_pos (l : Counter) (ha : 0 < l.a) : ∃ m, Pair l m := by
  induction l with
  | start d =>
    by_cases h : d%2 = 0
    · rw [show d = 2*(d/2) by omega]
      exact ⟨_, .carry _⟩
    · rw [show d = 2*(d/2)+1 by omega] at ha
      have z (k : Nat) : (start (2*k+1)).a = 0 := by
        induction k with
        | zero => rfl
        | succ k ih =>
          rw [show start (2*(k+1)+1)=(start (2*k+1)).inc.inc by simp only [inc]; congr 1,
            a_inc2, ih]
      rw [z] at ha
      omega
  | push l d ih =>
    by_cases h : d%2 = 0
    · rw [show d = 2*(d/2) by omega]
      exact ⟨_, .even _ _⟩
    · rw [show d = 2*(d/2)+1 by omega] at ha ⊢
      by_cases hl : l = start 0
      · subst l; exact ⟨_, .first _⟩
      rw [a_odd] at ha
      obtain ⟨m,hm⟩ := ih (by
        by_cases hn : l.a = 0
        · simp [hn] at ha
        · omega)
      exact ⟨_, .pass _ hl hm⟩

end Counter
end H115779.Bin
