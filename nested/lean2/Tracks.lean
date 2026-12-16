import MacroLeft

/-!
## Binary coordinates for a sweep

Use the first digit d to denote a raw block of 3(d+1) ones. All other
digits have the usual meaning in Sweep.lean. Count positions in triples
of cells and mark every block boundary, including the leftmost end.
Starting at the right boundary, form two little-endian bit strings from
the marks at distances 1,3,5,... and 2,4,6,... . Write a and b for their
values. The useful coordinates are a and p = b XOR (a / 2).

At an X turn we factor off a zero followed by t ones. On the prefix
left over, ordinary pairs of sweeps count a down and preserve p.
-/

namespace H115779.Bin

/-- A nonempty counter, built from left to right. -/
inductive Counter
  | start (d : Nat)
  | push (l : Counter) (d : Nat)
  deriving DecidableEq, Repr

namespace Counter

def cells : Counter → Nat
  | start d => 3 * (d+1)
  | push l _ => l.cells

def tail : Counter → List Nat
  | start _ => []
  | push l d => l.tail ++ [d]

def inc : Counter → Counter
  | start d => start (d+1)
  | push l d => push l (d+1)

def put (l : Counter) (ds : List Nat) := ds.foldl push l

abbrev z (l : Counter) (n : Nat) := l.put (List.replicate n 0)
abbrev o (l : Counter) (n : Nat) := l.put (List.replicate n 1)

@[simp] theorem put_nil (l : Counter) : l.put [] = l := rfl
@[simp] theorem put_cons (l : Counter) (d ds) : l.put (d :: ds) = (l.push d).put ds := rfl
theorem put_append (l : Counter) (xs ys) : l.put (xs ++ ys) = (l.put xs).put ys :=
  List.foldl_append
@[simp] theorem cells_put (l : Counter) (ds) : (l.put ds).cells = l.cells := by
  induction ds generalizing l with
  | nil => rfl
  | cons d ds ih => exact ih (l.push d)
@[simp] theorem tail_put (l : Counter) (ds) : (l.put ds).tail = l.tail ++ ds := by
  induction ds generalizing l with
  | nil => simp
  | cons d ds ih => simp only [put_cons, ih, tail, List.append_assoc, List.singleton_append]

theorem z_succ (l : Counter) (n) : l.z (n+1) = (l.z n).push 0 := by
  unfold z
  rw [List.replicate_succ', put_append]
  rfl
theorem o_succ (l : Counter) (n) : l.o (n+1) = (l.o n).push 1 := by
  unfold o
  rw [List.replicate_succ', put_append]
  rfl
theorem z_add (l : Counter) (m n) : l.z (m+n) = (l.z m).z n := by
  induction n with
  | zero => rfl
  | succ n ih => rw [← Nat.add_assoc, z_succ, ih, z_succ]

/-- Moving the right boundary one unit. -/
def shift (x : Nat × Nat) : Nat × Nat := (2*x.2,x.1)

def mark (x : Nat × Nat) : Nat → Nat × Nat
  | 0 => (2*x.2+1,x.1)
  | d+1 => shift (mark x d)

def tracks : Counter → Nat × Nat
  | start d => mark (0,0) d
  | push l d => mark l.tracks d

def a (l : Counter) := l.tracks.1
def b (l : Counter) := l.tracks.2
def p (l : Counter) := l.b ^^^ (l.a / 2)

theorem a_inc (l : Counter) : l.inc.a = 2*l.b := by cases l <;> rfl
theorem b_inc (l : Counter) : l.inc.b = l.a := by cases l <;> rfl
theorem a_zero (l : Counter) : (l.push 0).a = 2*l.b+1 := rfl
theorem b_zero (l : Counter) : (l.push 0).b = l.a := rfl
theorem a_one (l : Counter) : (l.push 1).a = 2*l.a := rfl
theorem b_one (l : Counter) : (l.push 1).b = 2*l.b+1 := rfl
theorem a_inc2 (l : Counter) : l.inc.inc.a = 2*l.a := by rw [a_inc,b_inc]
theorem b_inc2 (l : Counter) : l.inc.inc.b = 2*l.b := by rw [b_inc,a_inc]
theorem a_zz (l : Counter) : ((l.push 0).push 0).a = 2*l.a+1 := rfl
theorem b_zz (l : Counter) : ((l.push 0).push 0).b = 2*l.b+1 := rfl

theorem tracks_ne (l : Counter) : 0 < l.a ∨ 0 < l.b := by
  have aux (x : Nat × Nat) (d : Nat) : 0 < (mark x d).1 ∨ 0 < (mark x d).2 := by
    induction d with
    | zero => exact Or.inl (Nat.succ_pos _)
    | succ d ih =>
      simp only [mark,shift]
      omega
  cases l with
  | start d => exact aux _ d
  | push l d => exact aux _ d

theorem xor_low (x y : Nat) :
    2*x ^^^ y = 2 * (x ^^^ (y/2)) + y%2 := by
  have h : (2*x ^^^ y) / 2 = x ^^^ (y/2) := by
    rw [Nat.xor_div_two, show 2*x/2 = x by omega]
  have e : (2*x ^^^ y)%2=1 ↔ y%2=1 := by rw [Nat.xor_mod_two_eq_one]; omega
  omega

theorem xor_high (x y : Nat) :
    (2*x+1) ^^^ y = 2 * (x ^^^ (y/2)) + (1-y%2) := by
  have h : ((2*x+1) ^^^ y) / 2 = x ^^^ (y/2) := by
    rw [Nat.xor_div_two, show (2*x+1)/2 = x by omega]
  have e : ((2*x+1) ^^^ y)%2=1 ↔ y%2=0 := by rw [Nat.xor_mod_two_eq_one]; omega
  omega

theorem p_inc2 (l : Counter) : l.inc.inc.p = 2*l.p+l.a%2 := by
  unfold p
  rw [a_inc2,b_inc2,show 2*l.a/2=l.a by omega, xor_low]

theorem p_zz (l : Counter) : ((l.push 0).push 0).p = 2*l.p+(1-l.a%2) := by
  unfold p
  rw [a_zz,b_zz,show (2*l.a+1)/2=l.a by omega, xor_high]

theorem p_one (l : Counter) : (l.push 1).p = 2*l.p+(1-l.a%2) := by
  unfold p
  rw [a_one,b_one,show 2*l.a/2=l.a by omega, xor_high]

theorem p_zero (l : Counter) : (l.push 0).p = l.a ^^^ l.b := by
  unfold p
  rw [a_zero,b_zero,show (2*l.b+1)/2 = l.b by omega]
theorem p_inc (l : Counter) : l.inc.p = l.a ^^^ l.b := by
  unfold p
  rw [a_inc,b_inc,show 2*l.b/2 = l.b by omega]

theorem a_odd (l : Counter) (k : Nat) : (l.push (2*k+1)).a = 2^k * (2*l.a) := by
  induction k with
  | zero => simp [a_one]
  | succ k ih =>
    rw [show l.push (2*(k+1)+1) = (l.push (2*k+1)).inc.inc by
      simp only [inc]; congr 1, a_inc2, ih, Nat.pow_succ, Nat.mul_right_comm, Nat.mul_comm _ 2]

end Counter
end H115779.Bin
