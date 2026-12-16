import Route

/-!
## Exact output at a nest

A nest with raw length 6(j+1) and odd digits 2k+1 is represented by
the binary string 1 0^j 1 0^k₁ 1 ... 0^kₙ 1. Its leading one is part
of the encoding. In particular it can be decoded without knowing the
number of digits in advance.
-/

namespace H115779.Bin
open TM Counter

/-- Write a gap of k zeros and then a one. -/
def bitGap (x k : Nat) := x*2^(k+1)+1
def pack (ks : List Nat) := ks.foldl bitGap 1

theorem pack_last (ks : List Nat) (k : Nat) :
    pack (ks ++ [k]) = pack ks * 2^(k+1)+1 := by
  unfold pack; rw [List.foldl_append]; rfl

@[elab_as_elim] theorem fromRight {α : Type} {motive : List α → Prop}
    (nil : motive []) (append_singleton : ∀ l x, motive l → motive (l++[x]))
    (l : List α) : motive l := by
  suffices h : ∀ r : List α, motive r.reverse by simpa using h l.reverse
  intro r
  induction r with
  | nil => exact nil
  | cons x r ih => simpa only [List.reverse_cons] using append_singleton _ x ih

theorem pack_odd (ks : List Nat) : pack ks % 2 = 1 := by
  induction ks using fromRight with
  | nil => rfl
  | append_singleton ks k _ => rw [pack_last,Nat.pow_succ,← Nat.mul_assoc]; omega

theorem pack_more (ks : List Nat) (k : Nat) : 1 < pack (ks ++ [k]) := by
  have ha := pack_odd ks
  have h := Nat.mul_pos (show 0<pack ks by omega) (Nat.two_pow_pos (k+1))
  rw [pack_last]
  omega

theorem odd_shift {x y i j : Nat} (hx : x%2=1) (hy : y%2=1)
    (e : x*2^i=y*2^j) : x=y ∧ i=j := by
  induction i generalizing j with
  | zero =>
    cases j with
    | zero => simp at e; exact ⟨e,rfl⟩
    | succ j => rw [Nat.pow_zero,Nat.mul_one,Nat.pow_succ,← Nat.mul_assoc] at e; omega
  | succ i ih =>
    cases j with
    | zero => rw [Nat.pow_zero,Nat.mul_one,Nat.pow_succ,← Nat.mul_assoc] at e; omega
    | succ j =>
      simp only [Nat.pow_succ,← Nat.mul_assoc] at e
      have := ih (j:=j) (by omega)
      omega

theorem pack_inj {xs ys} (h : pack xs = pack ys) : xs=ys := by
  induction xs using fromRight generalizing ys with
  | nil =>
    induction ys using fromRight with
    | nil => rfl
    | append_singleton ys y _ =>
      have := pack_more ys y
      change 1 = _ at h
      omega
  | append_singleton xs x ih =>
    induction ys using fromRight with
    | nil =>
      have := pack_more xs x
      change _ = 1 at h
      omega
    | append_singleton ys y _ =>
      rw [pack_last,pack_last] at h
      obtain ⟨g,e⟩ := odd_shift (pack_odd xs) (pack_odd ys) (Nat.succ.inj h)
      rw [ih g,Nat.succ.inj e]

theorem pack_reps (xs : List Nat) (n : Nat) :
    pack (xs ++ List.replicate n 0)+1=(pack xs+1)*2^n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [List.replicate_succ', ← List.append_assoc, pack_last,Nat.pow_succ _ n,
      ← Nat.mul_assoc,← ih,Nat.pow_one]
    omega

namespace Counter

theorem b_odd (l : Counter) (k : Nat) :
    2*(l.push (2*k+1)).b+1=(2*l.b+1)*2^(k+1)+1 := by
  induction k with
  | zero => simp [b_one]; omega
  | succ k ih =>
    rw [show l.push (2*(k+1)+1)=(l.push (2*k+1)).inc.inc by simp only [inc]; congr 1,
      b_inc2,Nat.pow_succ _ (k+1), ← Nat.mul_assoc (2*l.b+1)]
    omega

theorem start_odd (k : Nat) : (start (2*k+1)).a = 0 ∧ (start (2*k+1)).b=2^k := by
  induction k with
  | zero => exact ⟨rfl,rfl⟩
  | succ k ih =>
    rw [show start (2*(k+1)+1)=(start (2*k+1)).inc.inc by simp only [inc]; congr 1,
      a_inc2,b_inc2,Nat.pow_succ]
    omega

theorem start_even (k : Nat) : (start (2*k)).a=2^k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [show start (2*(k+1))=(start (2*k)).inc.inc by simp only [inc]; congr 1,
      a_inc2,ih,Nat.pow_succ,Nat.mul_comm]

/-- At a zero of a, the other track gives the full nested frame. -/
theorem unpack (l : Counter) (h : l.a=0) :
    ∃ j ks, l.cells=6*j+6 ∧ l.tail=odds ks ∧ 2*l.b+1=pack (j::ks) := by
  induction l with
  | start d =>
    by_cases hd : d%2=0
    · rw [show d=2*(d/2) by omega,start_even] at h
      have := Nat.two_pow_pos (d/2)
      omega
    · let j:=d/2
      have e : d=2*j+1 := by unfold j; omega
      refine ⟨j, [], ?_, rfl, ?_⟩
      · simp only [cells]; omega
      · rw [e, (start_odd j).2]
        change _ = 1*2^(j+1)+1
        rw [Nat.one_mul,Nat.pow_succ,Nat.mul_comm]
  | push l d ih =>
    by_cases hd : d%2=0
    · rw [show d=2*(d/2) by omega] at h
      have := (even_regular l (d/2)).1
      omega
    · let k:=d/2
      have e : d=2*k+1 := by unfold k; omega
      rw [e,a_odd] at h
      have ha : l.a=0 := by
        by_cases hp : 0 < l.a
        · have := Nat.mul_pos (Nat.two_pow_pos k) (show 0<2*l.a by omega)
          omega
        · omega
      obtain ⟨j,ks,hc,ht,hb⟩ := ih ha
      refine ⟨j,ks++[k],hc,?_,?_⟩
      · rw [tail,ht,e]; simp [odds]
      · rw [e,b_odd,hb,← List.cons_append,pack_last]

theorem W_bits (l : Counter) (t : Nat) :
    (l.W t).a=2*l.a*2^t ∧ (l.W t).b+1=(2*l.b+1)*2^t := by
  induction t with
  | zero => simp [W,o,a_inc2,b_inc2]
  | succ t ih =>
    change ((l.inc.inc.o (t+1)).a = _ ∧ (l.inc.inc.o (t+1)).b + 1 = _)
    rw [o_succ, a_one, b_one, Nat.pow_succ, ← Nat.mul_assoc, ← Nat.mul_assoc]
    unfold W at ih
    omega

theorem W_pack {l : Counter} (ha : l.a=0) {j t : Nat} {ks : List Nat}
    (code : pack (j::ks)+1=(2*l.p+1)*2^(t+1)) :
    (l.W t).cells=6*j+6 ∧ (l.W t).tail=odds ks := by
  have hw := l.W_bits t
  obtain ⟨j',ks',hc,ht,hb⟩ := (l.W t).unpack (by rw [hw.1,ha]; simp)
  have he : l.p = l.b := by simp [p,ha]
  rw [he,Nat.pow_succ,← Nat.mul_assoc,←hw.2] at code
  have g : pack (j'::ks') = pack (j::ks) := by omega
  obtain ⟨rfl,rfl⟩ := List.cons.inj (pack_inj g)
  exact ⟨hc,ht⟩

end Counter

def beginFrame (j : Nat) (ks : List Nat) (R : Tape) :=
  gate ((seed j).X 0) (fuel ks R)

theorem nest {l : Counter} {j : Nat} {ks : List Nat} (hc : l.cells=6*j+6)
    (ht : l.tail=odds ks) {R : Tape} (hr : Marked R) :
    Span 1 (l.cfg R) (beginFrame j ks R) := by
  have h := marked_fuel ks hr
  rw [fuel_modR] at h
  have g := c_nest j ks R _ h
  unfold beginFrame gate cfg
  rw [hc,ht,fuel_modR]
  have e : (seed j).X 0 = (start 0).z (2*j+1) := by rw [z_succ]; rfl
  rw [e]
  simp only [z, cells_put, cells, tail_put, Counter.tail, List.nil_append]
  exact ⟨_,by omega,g⟩

theorem W_nest {l : Counter} {j t : Nat} {ks : List Nat} (ha : l.a=0)
    (code : pack (j::ks)+1=(2*l.p+1)*2^(t+1)) {R : Tape} (hr : Marked R) :
    Span 1 ((l.W t).cfg R) (beginFrame j ks R) :=
  nest (W_pack ha code).1 (W_pack ha code).2 hr

end H115779.Bin
