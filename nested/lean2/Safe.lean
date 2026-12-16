import Width

/-!
## An invariant at outer nests

If a frame consumes its own fuel without an internal call, the
remaining countdown must be strictly less than twice the binary
scale. This guarantees that its final carry has taken place. For a
frame with an internal call this condition is vacuous.
-/

namespace H115779.Bin
open TM Counter

def Budget (j : Nat) (bs : List Block) (r : Nat) : Prop :=
  ∀ c v, Traverse (capacity j-1) (base j) bs c v → c < r+2*width j bs

def Frame.Safe (f : Frame) : Prop := 0<f.j ∧ 0<f.r ∧ Budget f.j f.bs f.r

/-- At the outer end, the pending nest is given by the binary word
for v followed by a zero and r+1 ones. -/
def SafeCode (v r : Nat) : Prop :=
  ∃ j bs, 0<j ∧ bits j bs=2*v ∧ Budget j bs r

theorem SafeCode.up {v r r'} (h : SafeCode v r) (le : r≤r') : SafeCode v r' := by
  obtain ⟨j,bs,hj,he,g⟩ := h
  exact ⟨j,bs,hj,he,fun c p t => by have := g c p t; omega⟩

theorem SafeCode.range {v r h} (pw : Power h) (lo : h≤v) (hi : 2*v<3*h) (hr : 2*h≤r) :
    SafeCode v r := by
  obtain ⟨j,bs,hj,he,eq⟩ := bits_gap pw lo hi
  refine ⟨j,bs,hj,he,?_⟩
  intro c u t
  have := t.bounds
  omega

/-- A zero added to the final gap doubles the scale and the
capacity. The same property holds if this is the initial gap. -/
theorem SafeCode.double {v r} (h : SafeCode v r) : SafeCode (2*v) (2*r+1) := by
  obtain ⟨j,bs,hj,he,g⟩ := h
  induction bs using fromRight with
  | nil =>
    change 2^j=2*v at he
    refine ⟨j+1,[],by omega,?_,?_⟩
    · change 2^(j+1)=_
      rw [Nat.pow_succ,he,Nat.mul_comm]
    · intro c p t
      cases t
      have := g _ _ .nil
      rw [width_succ]
      simp only [capacity,Nat.pow_succ] at this ⊢
      omega
  | append_singleton bs d ih =>
    clear ih
    obtain ⟨n,k⟩ := d
    refine ⟨j,bs++[(n,k+1)],hj,?_,?_⟩
    · rw [bits_last,Nat.pow_succ _ (k+1),←Nat.mul_assoc,←bits_last,he,Nat.mul_comm]
    · intro c p t
      obtain ⟨a,b,t',lt,rfl,_⟩ := t.last
      have e := g _ _ (t'.append (.cons (k:=k) lt .nil))
      rw [width_last,nextC,show n+1+(k+1)+1=n+1+k+1+1 by omega,Nat.pow_succ _ (n+1+k+1),
        ←Nat.mul_assoc (a-n),←Nat.mul_assoc (width j bs)]
      rw [width_last,nextC] at e
      omega

/-- Extend an outer code by a zero, t ones and k zeros. The zero
may touch a pre-existing gap. -/
theorem SafeCode.emit_zero {v c t} (h : SafeCode v (c+t)) (k : Nat) :
    SafeCode (emit v 0 t k) ((c+1)*2^(t+k+1)-1) := by
  cases t with
  | zero =>
    simp only [emit,Nat.add_zero,Nat.pow_zero,Nat.mul_one,Nat.add_sub_cancel,Nat.zero_add]
    induction k with
    | zero =>
      simp only [Nat.pow_zero,Nat.mul_one]
      rw [show (c+1)*2-1=2*c+1 by omega]
      exact h.double
    | succ k ih =>
      rw [Nat.pow_succ _ k,←Nat.mul_assoc,Nat.mul_comm _ 2,
        Nat.pow_succ _ (k+1),←Nat.mul_assoc (c+1),
        show (c+1)*2^(k+1)*2-1=2*((c+1)*2^(k+1)-1)+1 by
          have := Nat.mul_pos (show 0<c+1 by omega) (Nat.two_pow_pos (k+1)); omega]
      exact ih.double
  | succ t =>
    obtain ⟨j,bs,hj,e,g⟩ := h
    refine ⟨j,bs++[(t,k)],hj,?_,?_⟩
    · rw [bits_last,e,emit,Nat.add_zero,Nat.pow_succ _ k,←Nat.mul_assoc,Nat.mul_comm _ 2]
    · intro a b path
      obtain ⟨x,y,u,lt,rfl,_⟩ := path.last
      have := g x y u
      have he := Nat.mul_lt_mul_of_pos_right
        (show x-t<c+1+2*width j bs by omega) (Nat.two_pow_pos (t+1+k+1))
      rw [Nat.add_mul (c+1),Nat.mul_assoc 2,←nextC_succ lt] at he
      rw [width_last]
      omega

/-- Reach another safe outer frame in at least one transition. -/
def Recur (s : Config) : Prop :=
  ∃ f : Frame, f.Safe ∧ Span 1 s f.pos

theorem Recur.pre {s d n} (g : Recur d) (e : Span n s d) : Recur s := by
  obtain ⟨f,h,u⟩ := g
  exact ⟨f,h,(e.trans u).weaken (by omega)⟩

theorem Recur.of_X {l : Counter} {c v t} (h : Flat l.a l.p c v)
    (code : SafeCode v (c+t)) (pos : 0<c+t) : Recur ((l.X t).cfg T0) := by
  obtain ⟨j,bs,hj,e,g⟩ := code
  have u : pack (j::digits bs (c+t))+1=(2*v+1)*2^(t+c+1) := by
    rw [pack_digits,e,Nat.add_comm t c]
  exact ⟨⟨j,bs,c+t⟩,⟨hj,pos,g⟩,(outer_run (l:=l) h t u).weaken (by omega)⟩

theorem Recur.of_W {l : Counter} {c v t} (h : Flat l.a l.p c v)
    (code : SafeCode v (c+t)) (pos : 0<c+t) : Recur ((l.W t).cfg T0) := by
  by_cases hc : 0<c
  · obtain ⟨m,hp⟩ := pair_of_pos l (h.live hc)
    have eq : c-1+(t+1)=c+t := by omega
    exact (Recur.of_X (l:=m) (t:=t+1) (h.tick hp.tick) (eq.symm ▸ code)
      (by omega)).pre (pc_end (hp.coreW t))
  · have : c=0 := by omega
    subst c
    obtain ⟨ha,e⟩ := h.finish
    rw [Nat.zero_add] at code pos
    obtain ⟨j,bs,hj,he,g⟩ := code
    have u : pack (j::digits bs t)+1=(2*l.p+1)*2^(t+1) := by rw [pack_digits,he,e]
    exact ⟨⟨j,bs,t⟩,⟨hj,pos,g⟩,W_nest ha u (show Marked T0 from rfl)⟩

theorem first_safe : Frame.first.Safe := by
  refine ⟨by decide,by decide,?_⟩
  change Budget 2 [] 6
  intro c v t
  cases t
  decide

theorem never_of_recur (h : ∀ f : Frame, f.Safe → Recur f.pos) : ¬ HaltsFromBlank := by
  obtain ⟨k,_,hs⟩ := Frame.start
  apply not_halts_of_cfg_inv (fun c => ∃ f : Frame, f.Safe ∧ c=f.pos)
    k Frame.first.pos hs ⟨.first,first_safe,rfl⟩
  rintro c ⟨f,hf,rfl⟩
  obtain ⟨g,hg,n,le,e⟩ := h f hf
  exact ⟨n,g.pos,le,e,g,hg,rfl⟩

end H115779.Bin
