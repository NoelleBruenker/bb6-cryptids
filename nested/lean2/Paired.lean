import Tracks

/-!
## Exact two-sweep program

The left counter X(l,t) ends in a zero and t ones. The first core
turns it into W(l,t). The second either nests, or returns to X(l',t+1).
Pair l l' is a small inductive program for l'. These lemmas keep the
unread tape arbitrary. They do not assume any behavior of its walker.
-/

namespace H115779.Bin
open TM

namespace Counter

def X (l : Counter) (t : Nat) := (l.push 0).o t
def W (l : Counter) (t : Nat) := l.inc.inc.o t
def cfg (l : Counter) (T : Tape) := Cw (raw l.cells) l.tail T
def pc (l : Counter) (T : Tape) := IsPC (raw l.cells) l.tail T

def Core (l m : Counter) : Prop :=
  ∀ T, ∃ n c, 0 < n ∧ steps n (l.cfg T) = some c ∧ m.pc T c

inductive Pair : Counter → Counter → Prop where
  | even (l : Counter) (k : Nat) : Pair (l.push (2*k)) (l.inc.z (2*k))
  | carry (k : Nat) : Pair (start (2*k)) ((start 0).z (2*k+2))
  | first (k : Nat) : Pair ((start 0).push (2*k+1)) ((start 0).z (2*k+3))
  | pass {l m} (k : Nat) (ne : l ≠ start 0) (h : Pair l m) :
      Pair (l.push (2*k+1)) (m.inc.z (2*k+1))

/-- The suffix written on the right pass through the indicated odd digits. -/
def scatter (ks : List Nat) := ks.flatMap fun k => List.replicate (2*k) 0 ++ [1]

theorem stepD_eq (E : List Nat) (d : Nat) (ks : List Nat) :
    stepD E d ks = E ++ [d+1] ++ scatter ks := by
  induction ks generalizing E d with
  | nil => simp [stepD,scatter]
  | cons k ks ih => simp [stepD, ih, scatter, List.append_assoc]

theorem rawD_eq (ks : List Nat) : rawD ks = scatter ks := by
  cases ks with
  | nil => rfl
  | cons k ks => simp [rawD,stepD_eq,scatter,List.append_assoc]

theorem core_zero (l : Counter) (ks : List Nat) :
    Core ((l.push 0).put (odds ks)) (l.inc.inc.put (scatter ks)) := by
  intro T
  cases l with
  | start d =>
    obtain ⟨c,h,e⟩ := c_lend_zero (3*(d+1)) ks T
    rw [rawD_eq] at e
    simp only [cfg, pc, cells_put, tail_put, cells, tail, inc, List.nil_append,
      show 3*(d+1+1+1)=3*(d+1)+6 by omega]
    exact ⟨_, c, by omega, h, e⟩
  | push l d =>
    obtain ⟨c,h,e⟩ := c_zero (raw l.cells) l.tail d ks T
    rw [stepD_eq] at e
    simp only [cfg, pc, cells_put, tail_put, cells, tail, inc, List.append_assoc,
      List.singleton_append] at h e ⊢
    exact ⟨_, c, by omega, h, e⟩

theorem core_even (l : Counter) (i : Nat) (ks : List Nat) :
    Core ((l.push (2*i+2)).put (odds ks)) (((l.inc.z (2*i+1)).push 1).put (scatter ks)) := by
  intro T
  cases l with
  | start d =>
    obtain ⟨c,h,e⟩ := c_lend_even (3*(d+1)) i ks T
    rw [stepD_eq] at e
    simp only [cfg, pc, z, cells_put, tail_put, cells, tail, inc, List.nil_append,
      show 3*(d+1+1)=3*(d+1)+3 by omega]
    exact ⟨_, c, by omega, h, e⟩
  | push l d =>
    obtain ⟨c,h,e⟩ := c_even (raw l.cells) l.tail d i ks T
    rw [stepD_eq] at e
    simp only [cfg, pc, z, cells_put, tail_put, cells, tail, inc, List.append_assoc,
      List.singleton_append] at h e ⊢
    exact ⟨_, c, by omega, h, e⟩

theorem core_carry (i : Nat) (ks : List Nat) :
    Core ((start (2*i+2)).put (odds ks))
      ((((start 0).z (2*i+3)).push 1).put (scatter ks)) := by
  intro T
  obtain ⟨c,h,e⟩ := c_carry9 i ks T
  rw [stepD_eq] at e
  simp only [cfg, pc, z, cells_put, tail_put, cells, tail, List.nil_append,
    show 3*(2*i+2+1)=6*i+9 by omega]
  exact ⟨_, c, by omega, h, e⟩

theorem core_first (i : Nat) (ks : List Nat) :
    Core (((start 0).push (2*i+1)).put (odds ks))
      ((((start 0).z (2*i+2)).push 1).put (scatter ks)) := by
  intro T
  obtain ⟨c,h,e⟩ := c_carry3 i ks T
  rw [stepD_eq] at e
  simp only [cfg, pc, z, cells_put, tail_put, cells, tail, List.nil_append, List.singleton_append]
  exact ⟨_, c, by omega, h, e⟩

theorem Pair.unshifted {l m} (h : Pair l m) (ne : l ≠ start 0) (ks : List Nat) :
    Core (l.put (odds ks)) (m.inc.put (scatter ks)) := by
  induction h generalizing ks with
  | even l k =>
    cases k with
    | zero => exact core_zero l ks
    | succ k =>
      rw [show 2*(k+1)=2*k+1+1 by omega, z_succ]
      exact core_even l k ks
  | carry k =>
    cases k with
    | zero => exact False.elim (ne rfl)
    | succ k =>
      rw [show 2*(k+1)=2*k+2 by omega, z_succ _ (2*k+2+1)]
      exact core_carry k ks
  | first k =>
    rw [z_succ _ (2*k+2)]
    exact core_first k ks
  | pass k ne' _ ih =>
    rw [z_succ _ (2*k)]
    have h := ih ne' (k::ks)
    simp only [odds, List.map_cons, put_cons, scatter, List.flatMap_cons, put_append, put_nil] at h
    exact h

theorem Pair.shifted {l m} (h : Pair l m) (ks : List Nat) :
    Core (l.inc.inc.put (odds ks)) (((m.push 0).push 1).put (scatter ks)) := by
  cases h with
  | even l k =>
    have h := core_even l k ks
    rw [z_succ] at h
    exact h
  | carry k =>
    have h := core_carry k ks
    rw [z_succ _ (2*k+2)] at h
    exact h
  | first k =>
    have h := core_first (k+1) ks
    rw [show 2*(k+1)+2=2*k+3+1 by omega, z_succ] at h
    simp only [inc, show 2*k+1+1+1=2*(k+1)+1 by omega]
    exact h
  | pass k ne h =>
    have g := h.unshifted ne ((k+1)::ks)
    simp only [odds, List.map_cons, put_cons, scatter, List.flatMap_cons, put_append, put_nil] at g
    simp only [inc, show 2*k+1+1+1=2*(k+1)+1 by omega]
    rw [← z_succ]
    exact g

theorem odds_zero (t : Nat) : odds (List.replicate t 0) = List.replicate t 1 := by
  simp [odds]
theorem scatter_zero (t : Nat) : scatter (List.replicate t 0) = List.replicate t 1 := by
  induction t with
  | zero => rfl
  | succ t ih =>
    simp [List.replicate_succ, scatter] at ih ⊢
    exact ih

theorem coreX (l : Counter) (t : Nat) : Core (l.X t) (l.W t) := by
  have h := core_zero l (List.replicate t 0)
  rw [odds_zero, scatter_zero] at h
  exact h

theorem Pair.coreW {l m} (h : Pair l m) (t : Nat) : Core (l.W t) (m.X (t+1)) := by
  have g := h.shifted (List.replicate t 0)
  rw [odds_zero, scatter_zero] at g
  simp only [X,o,List.replicate_succ,put_cons]
  exact g

end Counter
end H115779.Bin
