import Packing

/-!
## One block at a time

A block (n,k) stands for n zero fuel digits followed by k+1. Hence
all sizes are allowed, and a final string of zeros is handled separately.
The parameter c is the number of pairs remaining before a nest.
-/

namespace H115779.Bin
open TM Counter

abbrev Block := Nat × Nat

def word (n k : Nat) := List.replicate n 0 ++ [k+1]
def words (bs : List Block) : List Nat := bs.flatMap fun b => word b.1 b.2

def nextC (c n k : Nat) := (c-n)*2^(n+1+k+1)-1
def nextP (c v n k : Nat) := emit v ((c-n)%2) (n+1) k

/-- A successful traversal of a list of complete blocks. -/
inductive Traverse : Nat → Nat → List Block → Nat → Nat → Prop
  | nil {c v} : Traverse c v [] c v
  | cons {c v n k bs a b} (lt : n < c)
      (rest : Traverse (nextC c n k) (nextP c v n k) bs a b) :
      Traverse c v ((n,k)::bs) a b

/-- A whole block, with arbitrary unread continuation. -/
theorem one_block {l : Counter} {c v n k} (h : Flat l.a l.p c v) (lt : n<c)
    {R : Tape} (hr : Marked R) :
    ∃ m : Counter, Flat m.a m.p (nextC c n k) (nextP c v n k) ∧
      Span (2*(n+1)) (gate (l.X 0) (fuel (word n k) R)) (gate (m.X 0) R) := by
  obtain ⟨q,hq,g⟩ := Loc.many (.inner (fw (k+1) R) (marked_fw _ _)) h 0 n (by omega)
  rw [Loc.inner_load, Nat.zero_add] at g
  obtain ⟨q',hpair⟩ := pair_of_pos q (hq.live (by omega))
  have hs := read_word hpair n (k+1) hr
  rw [X_append] at hs
  have hg := flat_fill (hq.tick hpair.tick) (n+1) k
  rw [show (c-n-1)+1=c-n by omega, show 1-(c-n-1)%2=(c-n)%2 by omega] at hg
  refine ⟨_,hg,?_⟩
  rw [word, fuel_append, show fuel [k+1] R=fw (k+1) R from rfl, Nat.mul_add]
  exact g.trans hs

theorem Traverse.run {c v bs a b} (prog : Traverse c v bs a b) {l : Counter}
    (h : Flat l.a l.p c v) {R : Tape} (hr : Marked R) :
    ∃ m : Counter, Flat m.a m.p a b ∧
      Span (2*(words bs).length) (gate (l.X 0) (fuel (words bs) R)) (gate (m.X 0) R) := by
  induction prog generalizing l with
  | nil => exact ⟨l,h,Span.refl _⟩
  | @cons c v n k bs a b lt _ ih =>
    obtain ⟨q,hq,g⟩ := one_block (k:=k) h lt (marked_fuel (words bs) hr)
    obtain ⟨m,hm,f⟩ := ih (l:=q) hq
    refine ⟨m,hm,?_⟩
    rw [show words ((n,k)::bs) = word n k ++ words bs from rfl, fuel_append,
      List.length_append, show (word n k).length=n+1 by simp [word], Nat.mul_add]
    exact g.trans f

def addBlock (x : Nat) (nk : Block) := ((x+1)*2^(nk.1+1)-1)*2^(nk.2+1)
def bits (j : Nat) (bs : List Block) := bs.foldl addBlock (2^j)
def digits (bs : List Block) (r : Nat) := words bs ++ List.replicate r 0

/-- Decompose every finite list, including lists with no positive word. -/
theorem digits_total (ks : List Nat) : ∃ bs r, ks=digits bs r := by
  induction ks using fromRight with
  | nil => exact ⟨[],0,rfl⟩
  | append_singleton ks k ih =>
    obtain ⟨bs,r,rfl⟩ := ih
    cases k with
    | zero =>
      refine ⟨bs,r+1,?_⟩
      rw [digits,digits,List.replicate_succ',List.append_assoc]
    | succ k =>
      refine ⟨bs++[(r,k)],0,?_⟩
      simp [digits,words,word,List.append_assoc]

theorem pack_block (xs : List Nat) (x : Nat) (e : pack xs=2*x+1) (n k : Nat) :
    pack (xs ++ word n k) = 2*addBlock x (n,k)+1 := by
  have r := pack_reps xs n
  rw [e, show 2*x+1+1=(x+1)*2 by omega, Nat.mul_assoc,Nat.mul_comm 2 (2^n),
    ← Nat.pow_succ] at r
  rw [word,← List.append_assoc,pack_last]
  simp only [addBlock]
  rw [show (x+1)*2^(n+1)-1=pack (xs++List.replicate n 0) by rw [← r, Nat.add_sub_cancel],
      Nat.pow_succ _ (k+1), ← Nat.mul_assoc, Nat.mul_comm _ 2]

theorem pack_body (j : Nat) (bs : List Block) : pack (j::words bs)=2*bits j bs+1 := by
  induction bs using fromRight with
  | nil =>
    change 1*2^(j+1)+1 = 2*2^j+1
    rw [Nat.one_mul,Nat.pow_succ,Nat.mul_comm]
  | append_singleton bs b ih =>
    obtain ⟨n,k⟩ := b
    rw [show words (bs ++ [(n,k)])=words bs ++ word n k by simp [words],
      ← List.cons_append, bits, List.foldl_append]
    exact pack_block _ _ ih n k

theorem pack_digits (j : Nat) (bs : List Block) (r : Nat) :
    pack (j::digits bs r)+1=(bits j bs+1)*2^(r+1) := by
  rw [digits,← List.cons_append,pack_reps,pack_body,
    show 2*bits j bs+1+1=(bits j bs+1)*2 by omega,Nat.mul_assoc,
    Nat.mul_comm 2 (2^r),←Nat.pow_succ]

/-- At the outer end, the same flat countdown gives the entire next frame. -/
theorem outer_run {l : Counter} {c v} (h : Flat l.a l.p c v) (t : Nat)
    {j : Nat} {ks} (code : pack (j::ks)+1=(2*v+1)*2^(t+c+1)) :
    Span (2*c+2) ((l.X t).cfg T0) (beginFrame j ks T0) := by
  obtain ⟨m,hm,g⟩ := Loc.many .outer h t c (Nat.le_refl _)
  rw [Loc.outer_load] at g
  rw [Nat.sub_self] at hm
  obtain ⟨ha,hp⟩ := hm.finish
  rw [←hp] at code
  have hs := (pc_end (coreX m (t+c))).trans (W_nest ha code (show Marked T0 from rfl))
  exact g.trans hs

/-- Once a block prefix is read, the next nest lands exactly c
zero fuel digits further on, with the next word parked. -/
theorem inner_nest {j bs c v} (hj : 0<j)
    (prog : Traverse (capacity j-1) (base j) bs c v)
    {j' : Nat} {ks} (code : pack (j'::ks)+1=(2*v+1)*2^(c+1)) (k : Nat) (R : Tape) :
    Span (2*(words bs).length + (2*c+2))
      (beginFrame j (digits bs c ++ [k]) R) (beginFrame j' ks (park k R)) := by
  obtain ⟨l,h,g⟩ := prog.run (seed_flat hj)
    (marked_fuel (List.replicate c 0) (marked_fw k R))
  obtain ⟨m,hm,f⟩ := Loc.many (.inner (fw k R) (marked_fw _ _)) h 0 c (Nat.le_refl _)
  rw [Loc.inner_load, Nat.zero_add] at f
  rw [Nat.sub_self] at hm
  obtain ⟨ha,hp⟩ := hm.finish
  rw [←hp] at code
  have hs := (enter_park m c k R).trans (W_nest ha code (marked_park k R))
  rw [beginFrame,digits,fuel_append,fuel_append]
  exact g.trans (f.trans hs)

/-- If r further plain words fit, the actual counters at the park
are exactly the ones related to the remaining countdown. -/
theorem inner_end {j bs c v r} (hj : 0<j)
    (prog : Traverse (capacity j-1) (base j) bs c v) (le : r≤c)
    {R : Tape} (hr : Marked R) :
    ∃ l : Counter, Flat l.a l.p (c-r) v ∧
      Span (2*(words bs).length+2*r)
        (beginFrame j (digits bs r) R) (gate (l.X r) R) := by
  obtain ⟨l,h,g⟩ := prog.run (seed_flat hj) (marked_fuel (List.replicate r 0) hr)
  obtain ⟨m,hm,f⟩ := Loc.many (.inner R hr) h 0 r le
  rw [Loc.inner_load, Nat.zero_add] at f
  refine ⟨m,hm,?_⟩
  rw [beginFrame,digits,fuel_append]
  exact g.trans f

end H115779.Bin
