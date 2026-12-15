import MacroT

/-! # Symbolic tapes: affine counts, opaque tails, and a sound symbolic prefix matcher -/

namespace H115779
open TM

/-- `c0 + Σ cs[i] * t[i]`. -/
structure Aff where
  c0 : Nat
  cs : List Nat
  deriving DecidableEq, Repr

def dot : List Nat → List Nat → Nat
  | c :: cs, x :: xs => c * x + dot cs xs
  | _, _ => 0

def Aff.eval (e : Aff) (t : List Nat) : Nat := e.c0 + dot e.cs t

def addL : List Nat → List Nat → List Nat
  | a :: as, b :: bs => (a + b) :: addL as bs
  | [], bs => bs
  | as, [] => as

theorem dot_addL : ∀ (as bs t : List Nat), dot (addL as bs) t = dot as t + dot bs t
  | a :: as, b :: bs, x :: xs => by simp only [addL, dot, dot_addL as bs xs]; rw [Nat.add_mul]; omega
  | a :: as, b :: bs, [] => by simp [addL, dot]
  | [], bs, t => by simp [addL, dot]
  | a :: as, [], t => by simp [addL, dot]

def Aff.add (e f : Aff) : Aff := ⟨e.c0 + f.c0, addL e.cs f.cs⟩

theorem Aff.eval_add (e f : Aff) (t : List Nat) : (e.add f).eval t = e.eval t + f.eval t := by
  simp only [Aff.add, Aff.eval, dot_addL]; omega

def Aff.const (n : Nat) : Aff := ⟨n, []⟩

theorem dot_zeros : ∀ (cs t : List Nat), cs.all (· = 0) = true → dot cs t = 0
  | [], t, _ => by simp [dot]
  | c :: cs, [], _ => by simp [dot]
  | c :: cs, x :: xs, h => by
    simp only [List.all_cons, Bool.and_eq_true, decide_eq_true_eq] at h
    simp only [dot, h.1, Nat.zero_mul, Nat.zero_add]; exact dot_zeros cs xs h.2

inductive Seg | lit (w : List Bool) | rep (e : Aff) (w : List Bool)
  deriving DecidableEq, Repr

inductive STail | blank | var (i : Nat)
  deriving DecidableEq, Repr

structure Env where
  t : List Nat
  tv : List Tape

def STail.eval : STail → Env → Tape
  | .blank, _ => TM.blank
  | .var i, ρ => ρ.tv.getD i TM.blank

def evalSegs : List Seg → Env → Tape → Tape
  | [], _, X => X
  | .lit w :: ss, ρ, X => app w (evalSegs ss ρ X)
  | .rep e w :: ss, ρ, X => rep (e.eval ρ.t) w (evalSegs ss ρ X)

/-- Greedy symbolic count of leading copies of `w` (not necessarily maximal: soundness does not need it). -/
def sgreedy (w : List Bool) : Nat → List Seg → Aff × List Seg
  | 0, ss => (Aff.const 0, ss)
  | _ + 1, [] => (Aff.const 0, [])
  | f + 1, .rep e w' :: ss => if w' = w then let p := sgreedy w f ss; (e.add p.1, p.2) else (Aff.const 0, .rep e w' :: ss)
  | f + 1, .lit v :: ss =>
    if v = [] then sgreedy w f ss
    else if w ≠ [] ∧ w.isPrefixOf v = true then
      let p := sgreedy w f (.lit (v.drop w.length) :: ss); (p.1.add (Aff.const 1), p.2)
    else (Aff.const 0, .lit v :: ss)

theorem sgreedy_sound (w : List Bool) : ∀ (f : Nat) (ss : List Seg) (ρ : Env) (X : Tape),
    evalSegs ss ρ X = rep ((sgreedy w f ss).1.eval ρ.t) w (evalSegs (sgreedy w f ss).2 ρ X)
  | 0, ss, ρ, X => by simp [sgreedy, Aff.const, Aff.eval, dot]
  | _ + 1, [], ρ, X => by simp [sgreedy, Aff.const, Aff.eval, dot]
  | f + 1, .rep e w' :: ss, ρ, X => by
    simp only [sgreedy]
    split
    · rename_i h; subst w'
      simp only [Aff.eval_add, evalSegs]
      rw [sgreedy_sound w f ss ρ X, rep_add]
    · simp [Aff.const, Aff.eval, dot]
  | f + 1, .lit v :: ss, ρ, X => by
    simp only [sgreedy]
    split
    · rename_i h; subst h; simp only [evalSegs, app_nil]; exact sgreedy_sound w f ss ρ X
    · split
      · rename_i h
        simp only [Aff.eval_add]
        have ih := sgreedy_sound w f (.lit (v.drop w.length) :: ss) ρ X
        simp only [evalSegs] at ih ⊢
        rw [show (Aff.const 1).eval ρ.t = 1 from by simp [Aff.const, Aff.eval, dot], Nat.add_comm, rep_add]
        show app v _ = rep 1 w _
        conv => lhs; rw [prefix_split h.2]
        rw [← app_app, ih]; rfl
      · simp [Aff.const, Aff.eval, dot]

/-- Symbolic matching of a pattern against explicit segments followed by a tail.
`none` means: not decided here (the caller may split the parameters or expand the tail). -/
def smatch : Nat → List Pt → List Seg → STail → Option (List Aff × List Seg)
  | 0, _, _, _ => none
  | _ + 1, [], ss, _ => some ([], ss)
  | f + 1, .b x :: ps, [], tl => match tl with
    | .blank => if x then none else smatch f ps [] .blank
    | .var _ => none
  | f + 1, .b x :: ps, .lit [] :: ss, tl => smatch f (.b x :: ps) ss tl
  | f + 1, .b x :: ps, .lit (y :: w) :: ss, tl => if y = x then smatch f ps (.lit w :: ss) tl else none
  | f + 1, .b x :: ps, .rep e w :: ss, tl =>
    if 1 ≤ e.c0 then smatch f (.b x :: ps) (.lit w :: .rep ⟨e.c0 - 1, e.cs⟩ w :: ss) tl
    else if e.cs.all (· = 0) then smatch f (.b x :: ps) ss tl else none
  | f + 1, .r w :: ps, ss, tl =>
    let p := sgreedy w (ss.length + 64) ss
    (smatch f ps p.2 tl).map (fun q => (p.1 :: q.1, q.2))

theorem smatch_sound : ∀ (f : Nat) (ps : List Pt) (ss : List Seg) (tl : STail) (ns : List Aff) (rest : List Seg)
    (ρ : Env), smatch f ps ss tl = some (ns, rest) →
    evalSegs ss ρ (tl.eval ρ) = interp ps (ns.map (·.eval ρ.t)) (evalSegs rest ρ (tl.eval ρ))
  | 0, _, _, _, _, _, _, h => by simp [smatch] at h
  | _ + 1, [], ss, tl, ns, rest, ρ, h => by
    simp only [smatch, Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h; rfl
  | f + 1, .b x :: ps, [], tl, ns, rest, ρ, h => by
    cases tl with
    | blank =>
      simp only [smatch] at h
      split at h
      · cases h
      · rename_i hx; simp at hx; subst hx
        have ih := smatch_sound f ps [] .blank ns rest ρ h
        simp only [evalSegs, STail.eval] at ih ⊢
        show blank = cons false _
        rw [← ih, cons_false_blank]
    | var i => simp [smatch] at h
  | f + 1, .b x :: ps, .lit [] :: ss, tl, ns, rest, ρ, h => by
    simp only [smatch] at h
    have ih := smatch_sound f (.b x :: ps) ss tl ns rest ρ h
    simp only [evalSegs, app_nil]; exact ih
  | f + 1, .b x :: ps, .lit (y :: w) :: ss, tl, ns, rest, ρ, h => by
    simp only [smatch] at h
    split at h
    · rename_i hy; subst hy
      have ih := smatch_sound f ps (.lit w :: ss) tl ns rest ρ h
      simp only [evalSegs, app_cons] at ih ⊢
      show cons y _ = cons y _
      rw [ih]
    · cases h
  | f + 1, .b x :: ps, .rep e w :: ss, tl, ns, rest, ρ, h => by
    simp only [smatch] at h
    split at h
    · rename_i he
      have ih := smatch_sound f (.b x :: ps) (.lit w :: .rep ⟨e.c0 - 1, e.cs⟩ w :: ss) tl ns rest ρ h
      simp only [evalSegs] at ih ⊢
      rw [← ih]
      have : e.eval ρ.t = (Aff.eval ⟨e.c0 - 1, e.cs⟩ ρ.t) + 1 := by simp only [Aff.eval]; omega
      rw [this, rep_succ]
    · split at h
      · rename_i _ hz
        have ih := smatch_sound f (.b x :: ps) ss tl ns rest ρ h
        simp only [evalSegs] at ih ⊢
        have : e.eval ρ.t = 0 := by simp only [Aff.eval, dot_zeros e.cs ρ.t hz]; omega
        rw [this]; exact ih
      · cases h
  | f + 1, .r w :: ps, ss, tl, ns, rest, ρ, h => by
    simp only [smatch] at h
    cases hm : smatch f ps (sgreedy w (ss.length + 64) ss).2 tl with
    | none => rw [hm] at h; cases h
    | some q =>
      rw [hm] at h; simp only [Option.map_some, Option.some.injEq] at h
      obtain ⟨rfl, rfl⟩ := h
      have ih := smatch_sound f ps _ tl q.1 q.2 ρ hm
      simp only [List.map_cons, interp]
      rw [sgreedy_sound w (ss.length + 64) ss ρ, ih]

end H115779
