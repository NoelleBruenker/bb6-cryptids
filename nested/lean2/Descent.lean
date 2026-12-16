import Cascade

/-!
## Splitting a frame at its first inner call

Scanning either consumes all words or stops at a particular word.
The cut retains the intervening fuel and the complete unread suffix.
-/

namespace H115779.Bin
open TM Counter

/-- Decompose the fuel at the first nest, or certify full traversal. -/
theorem scan (x y : Nat) (bs : List Block) (r : Nat) :
    (∃ c v, Traverse x y bs c v ∧ r≤c) ∨
    (∃ ps c v k rem, Traverse x y ps c v ∧
       (∃ qs, bs=ps++qs) ∧ digits bs r = digits ps c ++ k :: rem ∧
       (rem=[] → (0<r → ps=bs ∧ r=c+1))) := by
  induction bs generalizing x y with
  | nil =>
    by_cases h : r ≤ x
    · exact Or.inl ⟨_,_,.nil,h⟩
    · right
      refine ⟨[],x,y,0,List.replicate (r-x-1) 0,.nil,⟨[],rfl⟩,?_,?_⟩
      · change List.replicate r 0 = List.replicate x 0 ++ 0 :: List.replicate (r-x-1) 0
        rw [←List.replicate_succ,List.replicate_append_replicate,show x+(r-x-1+1)=r by omega]
      · intro hr _
        have := congrArg List.length hr
        simp at this
        exact ⟨rfl,by omega⟩
  | cons d bs ih =>
    obtain ⟨n,k⟩ := d
    have e : digits ((n,k)::bs) r = word n k ++ digits bs r :=
      List.append_assoc ..
    by_cases h : n < x
    · rcases ih (nextC x n k) (nextP x y n k) with ⟨c,v,t,hc⟩ |
        ⟨ps,c,v,l,rem,t,⟨qs,he⟩,eq,last⟩
      · exact Or.inl ⟨_,_,.cons h t,hc⟩
      · right
        refine ⟨(n,k)::ps,c,v,l,rem,.cons h t,⟨qs,by rw [he]; rfl⟩,?_,?_⟩
        · rw [e,eq,show digits ((n,k)::ps) c=word n k ++ digits ps c from List.append_assoc ..,
            List.append_assoc]
        · intro hm hr
          obtain ⟨rfl,g⟩ := last hm hr
          exact ⟨rfl,g⟩
    · right
      have g : digits ((n,k)::bs) r =
          List.replicate x 0 ++ (List.replicate (n-x) 0 ++ (k+1)::digits bs r) := by
        rw [e,word,List.append_assoc,List.singleton_append,←List.append_assoc,
          List.replicate_append_replicate,show x+(n-x)=n by omega]
      have ne : digits bs r=[] → r=0 := by
        intro a
        have := congrArg List.length a
        simp [digits] at this
        omega
      cases a : n-x with
      | zero =>
        rw [a,List.replicate_zero,List.nil_append] at g
        exact ⟨[],x,y,k+1,digits bs r,.nil,⟨_,rfl⟩,g,fun h hr =>
          False.elim (Nat.ne_of_gt hr (ne h))⟩
      | succ m =>
        rw [a,List.replicate_succ,List.cons_append] at g
        exact ⟨[],x,y,0,_,.nil,⟨_,rfl⟩,g,by simp⟩

/-- The nonterminal outcome, with all unread words still attached. -/
structure Cut (f : Frame) (ps : List Block) (c v k : Nat) (rem : List Nat) : Prop where
  path : Traverse (capacity f.j-1) (base f.j) ps c v
  front : ∃ qs, f.bs=ps++qs
  fuelEq : digits f.bs f.r = digits ps c ++ k :: rem
  last : rem=[] → (0<f.r → ps=f.bs ∧ f.r=c+1)

def Frame.atTape (f : Frame) (T : Tape) := beginFrame f.j (digits f.bs f.r) T

theorem Cut.step {f ps c v k rem i ds} (h : Cut f ps c v k rem)
    (hj : 0<f.j) (code : bits i ds = 2*v) (T : Tape) :
    Span 1 (f.atTape T) (beginFrame i (digits ds c) (park k (fuel rem T))) := by
  have g : pack (i::digits ds c)+1=(2*v+1)*2^(c+1) := by rw [pack_digits,code]
  have z := inner_nest hj h.path g k (fuel rem T)
  rw [Frame.atTape,beginFrame,h.fuelEq,fuel_append]
  rw [beginFrame,fuel_append] at z
  exact z.weaken (by omega)

theorem Cut.more {f ps c v k rem} (h : Cut f ps c v k rem)
    (hf : Fresh f.j f.bs f.r) : rem ≠ [] := by
  intro eq
  obtain ⟨hp,hr⟩ := h.last eq hf.pos
  have t := h.path
  rw [hp] at t
  have := hf.before t (by omega)
  omega

theorem Frame.scan (f : Frame) :
    (∃ c v, Traverse (capacity f.j-1) (base f.j) f.bs c v ∧ f.r≤c) ∨
    ∃ ps c v k rem, Cut f ps c v k rem := by
  rcases Bin.scan (capacity f.j-1) (base f.j) f.bs f.r with h|⟨ps,c,v,k,rem,t,he,e,g⟩
  · exact Or.inl h
  · exact Or.inr ⟨_,_,_,_,_,⟨t,he,e,g⟩⟩

end H115779.Bin
