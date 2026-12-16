import Outer

/-!
## Comparing a newly written frame with its parent

The parent has just processed n ordinary words and one positive word.
It appends one bit h followed by n+1 ones and some zeros to its code.
If h is zero the child will see an identical block. Otherwise the child's
last run of ones is strictly longer than the parent's, even if it merges
with the preceding run. This gives a 2-adic obstruction to equality.
-/

namespace H115779.Bin

theorem Traverse.append {c p bs m q ds a b}
    (h : Traverse c p bs m q) (g : Traverse m q ds a b) :
    Traverse c p (bs++ds) a b := by
  induction h with
  | nil => exact g
  | cons hl _ ih => exact .cons hl (ih g)

theorem Traverse.split {c p bs ds a b} (h : Traverse c p (bs++ds) a b) :
    ∃ m q, Traverse c p bs m q ∧ Traverse m q ds a b := by
  induction bs generalizing c p with
  | nil => exact ⟨_,_,.nil,h⟩
  | cons x bs ih =>
    cases h with
    | cons lt rest =>
      obtain ⟨m,q,hp,he⟩ := ih rest
      exact ⟨_,_,.cons lt hp,he⟩

theorem Traverse.last {c p bs n k a b} (h : Traverse c p (bs++[(n,k)]) a b) :
    ∃ m q, Traverse c p bs m q ∧ n < m ∧ a=nextC m n k ∧ b=nextP m q n k := by
  obtain ⟨m,q,hp,hr⟩ := h.split
  cases hr with
  | cons lt rest => cases rest; exact ⟨_,_,hp,lt,rfl,rfl⟩

theorem nextC_succ {c n : Nat} (lt : n<c) (k) :
    nextC c n k+1 = (c-n)*2^(n+1+k+1) :=
  Nat.sub_add_cancel (Nat.mul_pos (Nat.sub_pos_of_lt lt) (Nat.two_pow_pos _))

theorem nextC_odd {c n} (lt : n<c) (k) : nextC c n k % 2 = 1 := by
  have g := nextC_succ lt k
  rw [Nat.pow_succ,←Nat.mul_assoc] at g
  omega

theorem nextC_lt {x y n k : Nat} (l : n<x) (h : x<y) : nextC x n k < nextC y n k := by
  have g := Nat.mul_lt_mul_of_pos_right (show x-n<y-n by omega) (Nat.two_pow_pos (n+1+k+1))
  rw [←nextC_succ l,←nextC_succ (show n<y by omega)] at g
  omega

theorem nextC_ne {x y n k : Nat} (l : n<x) (g : n<y) (h : x≠y) : nextC x n k ≠ nextC y n k := by
  rcases Nat.lt_or_gt_of_ne h with e|e
  · exact Nat.ne_of_lt (nextC_lt l e)
  · exact Nat.ne_of_gt (nextC_lt g e)

/-- Only the longer final run matters, regardless of earlier carries. -/
theorem nextC_parity {x y n r k : Nat} (l : n<x) (g : r<y)
    (odd : (x-n)%2=1) (len : n<r) : nextC x n k ≠ nextC y r k := by
  intro eq
  have e := congrArg Nat.succ eq
  change nextC x n k+1 = nextC y r k+1 at e
  rw [nextC_succ l,nextC_succ g,
    show r+1+k+1=(r-n-1+1)+(n+1+k+1) by omega,Nat.pow_add 2 (r-n-1+1),←Nat.mul_assoc] at e
  have h := Nat.eq_of_mul_eq_mul_right (Nat.two_pow_pos (n+1+k+1)) e
  rw [Nat.pow_succ,←Nat.mul_assoc] at h
  omega

theorem bits_last (j bs n k) :
    bits j (bs++[(n,k)]) = ( (bits j bs+1)*2^(n+1)-1 )*2^(k+1) := by
  unfold bits
  rw [List.foldl_append]; rfl

theorem emit_zero {c v j bs n k} (h : bits j bs=2*v) (e : (c-n)%2=0) :
    bits j (bs++[(n,k)])=2*nextP c v n k := by
  rw [bits_last,h,nextP,e,emit,Nat.add_zero,Nat.pow_succ _ k,←Nat.mul_assoc,Nat.mul_comm _ 2]

/-- Buffering one extra 1 can be done without splitting the run. -/
theorem merge_ones (x u v : Nat) :
    ((x+1)*2^u-1+1)*2^v-1 = (x+1)*2^(u+v)-1 := by
  rw [Nat.sub_add_cancel (Nat.mul_pos (Nat.succ_pos x) (Nat.two_pow_pos _)),
    Nat.mul_assoc,Nat.pow_add]

theorem emit_one {c v n k : Nat} (e : (c-n)%2=1) :
    2*nextP c v n k = ((v+1)*2^(n+1+1)-1)*2^(k+1) := by
  rw [nextP,e,emit,show 2*v+1+1=(v+1)*2 by omega,Nat.mul_assoc (v+1),
    Nat.mul_comm 2 (2^(n+1)),←Nat.pow_succ, Nat.pow_succ _ k,
    ← Nat.mul_assoc _ (2^k), Nat.mul_comm _ 2]

/-- All runs of ones have even length. Here (n,k) means n+1 ones
and k+1 zeros. -/
def EvenRuns (bs : List Block) : Prop := ∀ n k, (n,k) ∈ bs → n%2=1

theorem even_nil : EvenRuns [] := by simp [EvenRuns]

theorem EvenRuns.snoc {bs n k} (h : EvenRuns bs) (hn : n%2=1) : EvenRuns (bs++[(n,k)]) := by
  intro m r hm
  rcases List.mem_append.mp hm with hm|hm
  · exact h m r hm
  · simp only [List.mem_singleton,Prod.mk.injEq] at hm
    exact hm.1.symm ▸ hn

theorem EvenRuns.left {bs ds} (h : EvenRuns (bs++ds)) : EvenRuns bs :=
  fun n k hn => h n k (List.mem_append.mpr (Or.inl hn))

/-- The arithmetic obstruction at the end of the newly generated fuel. -/
def Apart (j : Nat) (bs : List Block) (r : Nat) : Prop :=
  ∀ c v, Traverse (capacity j-1) (base j) bs c v → c ≠ r

theorem Apart.copy {j bs c n k} (h : Apart j bs c) (lt : n<c) :
    Apart j (bs++[(n,k)]) (nextC c n k) := by
  intro b q g
  obtain ⟨x,y,hp,hx,rfl,_⟩ := g.last
  exact nextC_ne hx lt (h x y hp)

theorem Apart.change {j bs c n k r} (lt : n<c) (odd : (c-n)%2=1) (len : n<r) :
    Apart j (bs++[(r,k)]) (nextC c n k) := by
  intro b q g
  obtain ⟨x,y,_,hx,rfl,_⟩ := g.last
  exact (nextC_parity lt hx odd len).symm

/-- If the parity bit is 1, either it joins two runs (previous
gap of size one), or it shortens the preceding gap by one. -/
theorem decorate_one {j bs v c n k} (pos : 2≤j ∨ bs≠[])
    (hj : 0<j) (h : bits j bs=2*v) (lt : n<c) (odd : (c-n)%2=1) :
    ∃ j' ds r, 0<j' ∧ bits j' (ds++[(r,k)])=2*nextP c v n k ∧ n<r ∧
      (EvenRuns bs → c%2=1 → EvenRuns (ds++[(r,k)])) := by
  rw [emit_one odd]
  induction bs using fromRight with
  | nil =>
    have gj : 2 ≤ j := pos.resolve_right (by simp)
    have e : 2^(j-1)=v := by
      change 2^j=2*v at h
      have g : 2^j=2^(j-1)*2 := by rw [←Nat.pow_succ, show Nat.succ (j-1)=j by omega]
      omega
    refine ⟨j-1, [], n+1, by omega, ?_, by omega, ?_⟩
    · rw [bits_last, show bits (j-1) []=v from e]
    · intro _ hc; exact even_nil.snoc (by omega)
  | append_singleton ds d ih =>
    clear ih
    obtain ⟨r,l⟩ := d
    rw [bits_last, Nat.pow_succ _ l,← Nat.mul_assoc] at h
    have e : ( (bits j ds+1)*2^(r+1)-1 )*2^l=v := by omega
    cases l with
    | succ l =>
      refine ⟨j, ds++[(r,l)], n+1, hj, ?_,by omega,?_⟩
      · rw [bits_last,bits_last,e]
      · intro he hc
        have h1 := he r (l+1) (by simp)
        exact (he.left.snoc h1).snoc (by omega)
    | zero =>
      rw [Nat.pow_zero,Nat.mul_one] at e
      refine ⟨j,ds,r+1+(n+1),hj,?_,by omega,?_⟩
      · rw [bits_last,←e,merge_ones,show r+1+(n+1)+1=r+1+(n+1+1) by omega]
      · intro he hc
        have h1 := he r 0 (by simp)
        exact he.left.snoc (by omega)

theorem cap_odd {j : Nat} (hj : 0<j) : (capacity j-1)%2=1 := by
  obtain _|j := j
  · omega
  · rw [capacity,Nat.pow_succ]
    have := Nat.two_pow_pos j
    omega

theorem cap_grow (j : Nat) : capacity j-1 < capacity (j+1)-1 := by
  simp only [capacity,Nat.pow_succ]
  have := Nat.two_pow_pos j
  omega

theorem Traverse.odd {a b ds c v} (h : Traverse a b ds c v)
    (ha : a%2=1) : c%2=1 := by
  induction h with
  | nil => exact ha
  | cons hl _ ih => exact ih (nextC_odd hl _)

theorem Traverse.bigger {a b ds c v x} (h : Traverse a b ds c v)
    (ha : a<x) (y : Nat) : ∃ q p, Traverse x y ds q p ∧ c<q := by
  induction h generalizing x y with
  | nil => exact ⟨_,_,.nil,ha⟩
  | @cons a b n k bs c v hl _ ih =>
    obtain ⟨q,p,t,lt⟩ := ih (nextC_lt (k:=k) hl ha) (nextP x y n k)
    exact ⟨q,p,.cons (by omega) t,lt⟩

/-- Predicates on the frame just produced at an inner nest. -/
structure Fresh (j : Nat) (bs : List Block) (r : Nat) : Prop where
  head : 0 < j
  more : 2 ≤ j ∨ bs ≠ []
  apart : Apart j bs r
  odd : r%2=1
  even : EvenRuns bs

theorem Fresh.pos {j bs r} (h : Fresh j bs r) : 0 < r := by
  have := h.odd
  omega

/-- At the next nest the last run has c+1 ones. The child can run
out of fuel before it counts down, or nest earlier, but the two events
cannot coincide. -/
theorem Traverse.child {j bs c v}
    (h : Traverse (capacity j-1) (base j) bs c v) (hj : 0<j) :
    ∃ i ds, bits i ds = 2*v ∧ Fresh i ds c := by
  induction bs using fromRight generalizing c v with
  | nil =>
    cases h
    refine ⟨j+1, [], ?_, ⟨by omega, Or.inl (by omega), ?_, cap_odd hj, even_nil⟩⟩
    · change 2^(j+1)=_
      rw [base,Nat.pow_succ,Nat.mul_comm]
    · intro c v t
      cases t
      exact Nat.ne_of_gt (cap_grow j)
  | append_singleton bs d ih =>
    obtain ⟨n,k⟩ := d
    obtain ⟨a,b,t,lt,rfl,rfl⟩ := h.last
    obtain ⟨i,ds,he,hf⟩ := ih t
    have := hf.odd
    by_cases e : (a-n)%2=0
    · exact ⟨i,ds++[(n,k)],emit_zero he e,
        ⟨hf.head, Or.inr (by simp), hf.apart.copy lt, nextC_odd lt k, hf.even.snoc (by omega)⟩⟩
    · have odd : (a-n)%2=1 := by omega
      obtain ⟨l,fs,r,hl,hr,len,g⟩ := decorate_one (k:=k) hf.more hf.head he lt odd
      exact ⟨l,fs++[(r,k)],hr,⟨hl,Or.inr (by simp),Apart.change lt odd len,
        nextC_odd lt k,g hf.even hf.odd⟩⟩

/-- Once every internal run is even, the next child just copies the
processed blocks with one extra leading zero. -/
theorem Traverse.copy {j bs c v} (h : Traverse (capacity j-1) (base j) bs c v)
    (hj : 0<j) (he : EvenRuns bs) :
    bits (j+1) bs=2*v ∧ ∃ q p, Traverse (capacity (j+1)-1) (base (j+1)) bs q p ∧ c<q := by
  refine ⟨?_,h.bigger (cap_grow j) _⟩
  induction bs using fromRight generalizing c v with
  | nil =>
    cases h
    change 2^(j+1)=_
    rw [base,Nat.pow_succ,Nat.mul_comm]
  | append_singleton bs d ih =>
    obtain ⟨n,k⟩ := d
    obtain ⟨a,b,t,lt,rfl,rfl⟩ := h.last
    have := t.odd (cap_odd hj)
    have := he n k (by simp)
    exact emit_zero (ih t he.left) (by omega)

theorem Fresh.after {j bs r c v} (h : Fresh j bs r)
    (t : Traverse (capacity j-1) (base j) bs c v) (g : r ≤ c) :
    r < c := by
  have := h.apart c v t
  omega

/-- A fresh frame that nests while reading its trailing zeros
leaves at least one full word before the park. -/
theorem Fresh.before {j bs r c v} (h : Fresh j bs r)
    (t : Traverse (capacity j-1) (base j) bs c v) (g : c < r) :
    c+1 < r := by
  have := t.odd (cap_odd h.head)
  have := h.odd
  omega

end H115779.Bin
