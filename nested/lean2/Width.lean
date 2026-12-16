import Descent

/-!
## Binary scales

The scale is the place value of the leading bit, so a word at scale h
has value between h and 2h-1. Increasing the initial gap by one doubles
the scale and increases the available countdown by exactly three times
the old scale, independently of the payload.
-/
namespace H115779.Bin

def width (j : Nat) (bs : List Block) :=
  2 ^ (j + (bs.map (fun d => d.1+1+d.2+1)).sum)

theorem width_power (j bs) : Power (width j bs) := ⟨_,rfl⟩
theorem width_pos (j bs) : 0 < width j bs := (width_power _ _).pos

theorem width_last (j bs n k) :
    width j (bs++[(n,k)])=width j bs * 2^(n+1+k+1) := by
  simp only [width, List.map_append, List.map_singleton, List.sum_append,
    List.sum_singleton, ← Nat.add_assoc, Nat.pow_add]
  simp [Nat.mul_assoc]

theorem width_succ (j bs) : width (j+1) bs=2*width j bs := by
  unfold width
  rw [show ∀ m : Nat, j+1+m=(j+m)+1 by intro; omega,Nat.pow_succ,Nat.mul_comm]

theorem width_two {j : Nat} (hj : 0<j) (bs) : 2 ≤ width j bs := by
  obtain _|j := j
  · omega
  · rw [width_succ]; have := width_pos j bs; omega

theorem addBlock_bounds (x : Nat) (n k : Nat) :
    x*2^(n+1+k+1) ≤ addBlock x (n,k) ∧ addBlock x (n,k) < (x+1)*2^(n+1+k+1) := by
  have h := Nat.two_pow_pos (n+1)
  simp only [addBlock,show n+1+k+1=n+1+(k+1) by omega,Nat.pow_add _ (n+1),
    ←Nat.mul_assoc]
  constructor
  · apply Nat.mul_le_mul_right
    rw [Nat.succ_mul]
    omega
  · exact Nat.mul_lt_mul_of_pos_right (by rw [Nat.succ_mul]; omega) (Nat.two_pow_pos _)

theorem bits_range (j bs) : width j bs ≤ bits j bs ∧ bits j bs < 2*width j bs := by
  induction bs using fromRight with
  | nil =>
    change 2^j ≤ 2^j ∧ 2^j < 2*2^j
    have := Nat.two_pow_pos j
    omega
  | append_singleton bs d ih =>
    obtain ⟨n,k⟩ := d
    have e : bits j (bs++[(n,k)])=addBlock (bits j bs) (n,k) := bits_last ..
    rw [e,width_last,←Nat.mul_assoc]
    have g := addBlock_bounds (bits j bs) n k
    exact ⟨Nat.le_trans (Nat.mul_le_mul_right _ ih.1) g.1,
      Nat.lt_of_lt_of_le g.2 (Nat.mul_le_mul_right _ ih.2)⟩

theorem bits_zero (bs : List Block) :
    bs=[] ∨ 3*width 0 bs ≤ 2*bits 0 bs := by
  induction bs using fromRight with
  | nil => exact Or.inl rfl
  | append_singleton bs d ih =>
    obtain ⟨n,k⟩ := d
    right
    rw [width_last,←Nat.mul_assoc]
    rcases ih with rfl|e
    · rw [bits_last]
      change 3*1*2^(n+1+k+1) ≤ 2*(((1+1)*2^(n+1)-1)*2^(k+1))
      rw [show n+1+k+1=n+1+(k+1) by omega,Nat.pow_add _ (n+1),
        ←Nat.mul_assoc,←Nat.mul_assoc]
      apply Nat.mul_le_mul_right
      rw [Nat.pow_succ]; have := Nat.two_pow_pos n; omega
    · have h := Nat.mul_le_mul_right (2^(n+1+k+1)) e
      rw [Nat.mul_assoc 2] at h
      rw [show bits 0 (bs++[(n,k)])=addBlock (bits 0 bs) (n,k) from bits_last ..]
      exact Nat.le_trans h (Nat.mul_le_mul_left 2 (addBlock_bounds ..).1)

theorem nextP_bounds (x v n k) :
    v*2^(n+1+k+1) ≤ nextP x v n k ∧ nextP x v n k < (v+1)*2^(n+1+k+1) := by
  have g : 0<2^(n+1) := Nat.two_pow_pos _
  have ge := Nat.mul_le_mul_right (2^(n+1)) (show (x-n)%2 ≤ 1 by omega)
  rw [Nat.one_mul] at ge
  rw [nextP,emit,show n+1+k+1=1+(n+1)+k by omega,Nat.pow_add _ (1+(n+1)),
    Nat.pow_add _ 1,Nat.pow_one,←Nat.mul_assoc,←Nat.mul_assoc (v+1)]
  rw [← Nat.mul_assoc v,← Nat.mul_assoc (v+1),Nat.add_mul _ 1,Nat.add_mul _ ((x-n)%2),
    Nat.mul_comm 2 v]
  constructor
  · apply Nat.mul_le_mul_right
    rw [Nat.one_mul]; omega
  · apply Nat.mul_lt_mul_of_pos_right _ (Nat.two_pow_pos _)
    rw [Nat.add_mul v 1 2,Nat.one_mul 2,Nat.add_mul (v*2) 2,Nat.one_mul]
    omega

theorem Traverse.bounds {j bs c v} (h : Traverse (capacity j-1) (base j) bs c v) :
    width j bs ≤ v ∧ v < 2*width j bs ∧ c+1 ≤ 3*width j bs := by
  induction bs using fromRight generalizing c v with
  | nil =>
    cases h
    rw [capacity,base]
    change 2^j ≤ 2^j ∧ 2^j < 2*2^j ∧ 3*2^j-1+1 ≤ 3*2^j
    have := Nat.two_pow_pos j; omega
  | append_singleton bs d ih =>
    obtain ⟨n,k⟩ := d
    obtain ⟨a,b,t,lt,rfl,rfl⟩ := h.last
    obtain ⟨lo,hi,hx⟩ := ih t
    obtain ⟨l,u⟩ := nextP_bounds a b n k
    rw [width_last,nextC_succ lt,←Nat.mul_assoc,←Nat.mul_assoc]
    exact ⟨Nat.le_trans (Nat.mul_le_mul_right _ lo) l,
      Nat.lt_of_lt_of_le u (Nat.mul_le_mul_right _ hi),Nat.mul_le_mul_right _ (by omega)⟩

theorem Traverse.shift {j bs c v x y} (h : Traverse (capacity j-1) (base j) bs c v)
    (g : Traverse (capacity (j+1)-1) (base (j+1)) bs x y) :
    x=c+3*width j bs := by
  induction bs using fromRight generalizing c v x y with
  | nil =>
    cases h; cases g
    simp only [capacity,Nat.pow_succ]
    change 3*(2^j*2)-1=3*2^j-1+3*2^j
    have := Nat.two_pow_pos j
    omega
  | append_singleton bs d ih =>
    obtain ⟨n,k⟩ := d
    obtain ⟨a,b,t,lt,rfl,_⟩ := h.last
    obtain ⟨l,m,s,gt,rfl,_⟩ := g.last
    have := ih t s
    have e := nextC_succ gt k
    rw [show l-n=a-n+3*width j bs by omega,Nat.add_mul,←nextC_succ lt,Nat.mul_assoc 3] at e
    rw [width_last]
    omega

/-- Every positive integer is an odd number times a power of two. -/
theorem split_twos (x : Nat) (hx : 0<x) : ∃ w k : Nat, w%2=1 ∧ x=w*2^k := by
  induction x using Nat.strongRecOn with
  | ind x ih =>
    by_cases h : x%2=1
    · exact ⟨x,0,h,by simp⟩
    obtain ⟨w,k,odd,e⟩ := ih (x/2) (by omega) (by omega)
    exact ⟨w,k+1,odd,by rw [Nat.pow_succ,←Nat.mul_assoc]; omega⟩

theorem pack_total (x : Nat) (hx : x%2=1) : ∃ ks, pack ks=x := by
  induction x using Nat.strongRecOn with
  | ind x ih =>
    by_cases h : x=1
    · exact ⟨[],h.symm⟩
    obtain ⟨w,k,odd,e⟩ := split_twos (x/2) (by omega)
    have le : w≤w*2^k := Nat.le_mul_of_pos_right _ (Nat.two_pow_pos _)
    obtain ⟨ks,f⟩ := ih w (by omega) odd
    exact ⟨ks++[k],by rw [pack_last,f,Nat.pow_succ,←Nat.mul_assoc]; omega⟩

/-- A word ending in a zero can always be parsed into blocks. -/
theorem bits_total (v : Nat) (hv : 0<v) : ∃ j bs, bits j bs=2*v := by
  obtain ⟨ks,h⟩ := pack_total (4*v+1) (by omega)
  cases ks with
  | nil => change 1=4*v+1 at h; omega
  | cons j ks =>
    obtain ⟨bs,r,rfl⟩ := digits_total ks
    have e := pack_digits j bs r
    rw [h] at e
    cases r with
    | zero =>
      rw [Nat.pow_one] at e
      exact ⟨j,bs,by omega⟩
    | succ r =>
      rw [Nat.pow_succ,Nat.pow_succ,←Nat.mul_assoc,←Nat.mul_assoc] at e
      omega

theorem Power.unique {h k} (ph : Power h) (pk : Power k) (s : h<2*k) (t : k<2*h) :
    h=k := Nat.le_antisymm (ph.compare pk s) (pk.compare ph t)

theorem bits_gap {v h} (pw : Power h) (lo : h≤v) (hi : 2*v<3*h) :
    ∃ j bs, 0<j ∧ bits j bs=2*v ∧ width j bs=2*h := by
  have hp := pw.pos
  obtain ⟨j,bs,he⟩ := bits_total v (by omega)
  have := bits_range j bs
  have eq := (width_power j bs).unique pw.double (by omega) (by omega)
  refine ⟨j,bs,?_,he,eq⟩
  cases j with
  | zero =>
    rcases bits_zero bs with rfl|g
    · change 1=2*v at he; omega
    · omega
  | succ j => omega

theorem Power.xor_lt {h x y : Nat} (pw : Power h) (hx : x<h) (hy : y<h) :
    x ^^^ y < h := by
  obtain ⟨k,rfl⟩ := pw
  exact Nat.xor_lt_two_pow hx hy

theorem Power.xor_ge {h x y : Nat} (pw : Power h) (hx : h≤x) (hy : y<h) :
    h ≤ x ^^^ y := by
  by_cases e : x ^^^ y < h
  · have := pw.xor_lt e hy
    rw [Nat.xor_assoc,Nat.xor_self,Nat.xor_zero] at this
    omega
  · omega

theorem Power.xor_both {h x y : Nat} (pw : Power h) (hx : h≤x) (gx : x<2*h)
    (hy : h≤y) (gy : y<2*h) : x ^^^ y < h := by
  obtain ⟨k,rfl⟩ := pw
  have ex : x/2^k=1 := Nat.div_eq_of_lt_le (by omega) (by omega)
  have ey : y/2^k=1 := Nat.div_eq_of_lt_le (by omega) (by omega)
  apply (Nat.div_eq_zero_iff_lt (Nat.two_pow_pos k)).mp
  rw [Nat.xor_div_two_pow,ex,ey,Nat.xor_self]

end H115779.Bin
