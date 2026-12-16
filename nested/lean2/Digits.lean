import Flat

/-!
## Writing fresh digits

Grouping u pairs of sweeps (the last followed by 2k+2 zeros) appends
one parity bit, u ones and k zeros to the effective binary code.
-/

namespace H115779.Bin
open Counter

def seed (j : Nat) := (start 0).z (2*j)
def base (j : Nat) := 2^j
def capacity (j : Nat) := 3*2^j

theorem seed_bits (j : Nat) : (seed j).a + 1 = 2^(j+1) ∧ (seed j).p = 0 := by
  induction j with
  | zero => exact ⟨rfl,rfl⟩
  | succ j ih =>
    rw [show seed (j+1) = ((seed j).push 0).push 0 by
      unfold seed; rw [show 2*(j+1)=2*j+1+1 by omega, z_succ, z_succ],
      a_zz, p_zz, Nat.pow_succ _ (j+1)]
    rw [Nat.pow_succ] at ih
    rw [Nat.pow_succ]
    omega

/-- The gap is positive at the first nest and remains positive.
The initial extra carry thus has a uniform expression. -/
theorem seed_flat {j : Nat} (hj : 0<j) :
    Flat (seed j).a (seed j).p (capacity j-1) (base j) := by
  obtain _|j := j
  · omega
  · have h := seed_bits (j+1)
    have h2 := Nat.two_pow_pos j
    simp only [capacity, base, Nat.pow_succ] at h ⊢
    rw [show 3*(2^j*2)-1=(seed (j+1)).a+2^(j+1) by rw [Nat.pow_succ]; omega,
        show 2^j*2=(seed (j+1)).p+2^(j+1) by rw [Nat.pow_succ]; omega]
    exact .short ⟨j+1,rfl⟩ (by rw [Nat.pow_succ]; omega)
      (by rw [Nat.pow_succ]; omega) (by rw [Nat.pow_succ]; omega)

def emit (v e u k : Nat) := ((2*v+e+1)*2^u-1)*2^k

private theorem dbl_sub {x : Nat} (h : 0 < x) : x*2-1=2*(x-1)+1 := by omega

namespace Counter

theorem az_expand (l : Counter) (t : Nat) :
    ((l.X (t+1)).push 0).a = 2 * ((l.X t).push 0).a + 1 := by
  rw [X, o_succ, a_zero, b_one, X, a_zero]

theorem pz_expand (l : Counter) (t : Nat) :
    ((l.X (t+1)).push 0).p = 2 * ((l.X t).push 0).p + 1 := by
  rw [X, o_succ, p_zero, a_one, b_one, xor_low, X, p_zero]
  simp [show ∀ b : Nat, (2*b+1)/2=b by intro; omega,
        show ∀ b : Nat, (2*b+1)%2=1 by intro; omega]

theorem X_append (l : Counter) (t k : Nat) :
    (l.X t).z (2*(k+1)) = ((l.X t).z (2*k+1)).X 0 := by
  rw [show 2*(k+1)=2*k+1+1 by omega, z_succ]
  rfl

theorem flat_first {l : Counter} {c v : Nat} (h : Flat l.a l.p c v) (t : Nat) :
    Flat ((l.X t).push 0).a ((l.X t).push 0).p
      ((c+1)*2^(t+1)-1) (emit v (1-c%2) t 0) := by
  induction t with
  | zero =>
    change Flat ((l.push 0).push 0).a ((l.push 0).push 0).p _ _
    rw [a_zz,p_zz,h.align]
    simp only [emit, Nat.pow_zero, Nat.mul_one,Nat.add_sub_cancel]
    rw [show (c+1)*2-1=2*c+1 by omega]
    exact h.extend (by decide) (by omega)
  | succ t ih =>
    rw [az_expand,pz_expand,Nat.pow_succ _ (t+1),
        show (c+1)*(2^(t+1)*2)-1 = 2*((c+1)*2^(t+1)-1)+1 by
          have := Nat.mul_pos (Nat.succ_pos c) (Nat.two_pow_pos (t+1))
          rw [← Nat.mul_assoc]; exact dbl_sub this,
        show emit v (1-c%2) (t+1) 0 = 2 * emit v (1-c%2) t 0 + 1 by
          unfold emit
          simp only [Nat.pow_zero,Nat.mul_one,Nat.pow_succ,← Nat.mul_assoc]
          have := Nat.mul_pos (Nat.succ_pos (2*v+(1-c%2))) (Nat.two_pow_pos t)
          exact dbl_sub this]
    exact ih.extend (by decide) (by decide)

theorem flat_fill {l : Counter} {c v : Nat} (h : Flat l.a l.p c v) (t k : Nat) :
    Flat ((l.X t).z (2*k+1)).a ((l.X t).z (2*k+1)).p
      ((c+1)*2^(t+k+1)-1) (emit v (1-c%2) t k) := by
  induction k with
  | zero => exact flat_first h t
  | succ k ih =>
    have odd : ((l.X t).z (2*k+1)).a%2=1 := by rw [z_succ,a_zero]; omega
    rw [show 2*(k+1)+1=2*k+1+1+1 by omega, z_succ, z_succ, a_zz, p_zz, odd,
      show t+(k+1)+1=t+k+1+1 by omega, Nat.pow_succ _ (t+k+1),
      show (c+1)*(2^(t+k+1)*2)-1=2*((c+1)*2^(t+k+1)-1)+1 by
        have := Nat.mul_pos (Nat.succ_pos c) (Nat.two_pow_pos (t+k+1))
        rw [← Nat.mul_assoc]; exact dbl_sub this,
      show emit v (1-c%2) t (k+1)=2*emit v (1-c%2) t k + (1-1) by
        unfold emit; rw [Nat.pow_succ _ k, ← Nat.mul_assoc, Nat.mul_comm _ 2]; rfl]
    exact ih.extend (by decide) (by decide)

end Counter
end H115779.Bin
