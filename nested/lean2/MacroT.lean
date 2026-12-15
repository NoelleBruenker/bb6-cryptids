import MacroLeft
import HwEnd
import HwEnd2
import WinMacro
import HalfEnd
import QEnd

/-! # The macro model as a program, with a soundness theorem

A macro state `MT` is a kind (C, PC, Aw, Dp, Yg, Xw, P, Q), the leftmost block `1^r`, the digits and the finite tape
`T` right of the head (blank after it). `MT.Rep s c`: the machine configuration `c` is the one `s` stands for.
Each rule is a function `MT → Option (MT × Nat)` with a proof `Sound` that the machine goes from any configuration
the state stands for to one the result stands for, in the stated number of steps. -/

namespace H115779
open TM

inductive K | C | PC | Aw | Dp | Yg | Xw | P | Q
  deriving DecidableEq, Repr

structure MT where
  k : K
  r : Nat
  ds : List Nat
  T : List Bool
  deriving DecidableEq, Repr

def MT.Rep (s : MT) (c : Config) : Prop :=
  match s.k with
  | .C => c = Cw (raw s.r) s.ds (app s.T blank)
  | .PC => IsPC (raw s.r) s.ds (app s.T blank) c
  | .Aw => c = Aw (raw s.r) s.ds (app s.T blank)
  | .Dp => c = Dpw (raw s.r) s.ds (app s.T blank)
  | .Yg => c = Yg (raw s.r) s.ds (app s.T blank)
  | .Xw => c = Xw (raw s.r) s.ds (app s.T blank)
  | .P => c = P (raw s.r) s.ds
  | .Q => c = Q (raw s.r) s.ds

def Sound (f : MT → Option (MT × Nat)) : Prop :=
  ∀ s s' n c, f s = some (s', n) → s.Rep c → ∃ c', steps n c = some c' ∧ s'.Rep c'

/-! ## Matching a tape prefix -/

inductive Pt | b (x : Bool) | r (w : List Bool)

/-- Greedy count of leading copies of `w` (fuel bounds the count). -/
def greedy (w : List Bool) : Nat → List Bool → Nat × List Bool
  | 0, T => (0, T)
  | f + 1, T => if w ≠ [] ∧ w.isPrefixOf T = true then
      let p := greedy w f (T.drop w.length); (p.1 + 1, p.2) else (0, T)

def pmatch : List Pt → List Bool → Option (List Nat × List Bool)
  | [], T => some ([], T)
  | .b x :: ps, [] => if x then none else pmatch ps []
  | .b x :: ps, y :: T => if y = x then pmatch ps T else none
  | .r w :: ps, T => let p := greedy w T.length T; (pmatch ps p.2).map (fun q => (p.1 :: q.1, q.2))

def interp : List Pt → List Nat → Tape → Tape
  | [], _, X => X
  | .b x :: ps, ns, X => cons x (interp ps ns X)
  | .r w :: ps, n :: ns, X => rep n w (interp ps ns X)
  | .r _ :: ps, [], X => interp ps [] X

theorem prefix_split {w T : List Bool} (h : w.isPrefixOf T = true) : T = w ++ T.drop w.length := by
  obtain ⟨t, rfl⟩ := List.isPrefixOf_iff_prefix.mp h
  simp

theorem greedy_sound (w : List Bool) : ∀ (f : Nat) (T : List Bool),
    app T blank = rep (greedy w f T).1 w (app (greedy w f T).2 blank)
  | 0, T => rfl
  | f + 1, T => by
    unfold greedy
    split
    · rename_i h
      have ih := greedy_sound w f (T.drop w.length)
      show app T blank = rep ((greedy w f (T.drop w.length)).1 + 1) w (app (greedy w f (T.drop w.length)).2 blank)
      rw [rep_succ, ← ih, app_app, ← prefix_split h.2]
    · rfl

theorem pmatch_sound : ∀ (ps : List Pt) (T : List Bool) (ns : List Nat) (R : List Bool),
    pmatch ps T = some (ns, R) → app T blank = interp ps ns (app R blank)
  | [], T, ns, R, h => by simp [pmatch] at h; obtain ⟨rfl, rfl⟩ := h; rfl
  | .b x :: ps, [], ns, R, h => by
    simp only [pmatch] at h
    split at h
    · cases h
    · rename_i hx
      have := pmatch_sound ps [] ns R h
      simp at hx; subst hx
      show blank = cons false (interp ps ns (app R blank))
      rw [← this]; exact cons_false_blank.symm
  | .b x :: ps, y :: T, ns, R, h => by
    simp only [pmatch] at h
    split at h
    · rename_i hy; subst hy
      show cons y (app T blank) = cons y (interp ps ns (app R blank))
      rw [pmatch_sound ps T ns R h]
    · cases h
  | .r w :: ps, T, ns, R, h => by
    simp only [pmatch] at h
    cases hm : pmatch ps (greedy w T.length T).2 with
    | none => rw [hm] at h; cases h
    | some q =>
      rw [hm] at h; simp at h; obtain ⟨rfl, rfl⟩ := h
      show app T blank = rep (greedy w T.length T).1 w (interp ps q.1 (app q.2 blank))
      rw [← pmatch_sound ps _ q.1 q.2 hm]
      exact greedy_sound w T.length T

/-! ## Constant patterns -/

def B0 : Pt := .b false
def B1 : Pt := .b true
def bits (w : List Bool) : List Pt := w.map .b

theorem interp_bits (w : List Bool) (ps : List Pt) (ns : List Nat) (X : Tape) :
    interp (bits w ++ ps) ns X = app w (interp ps ns X) := by
  induction w with
  | nil => rfl
  | cons a w ih => simp only [bits, List.map_cons, List.cons_append] at *; show cons a _ = _; rw [ih]; rfl

theorem split_last : ∀ (l : List Nat) (d : Nat), l.getLast? = some d → l = l.dropLast ++ [d]
  | [], d, h => by simp at h
  | [a], d, h => by simp at h; simp [h]
  | a :: b :: l, d, h => by
    have ih := split_last (b :: l) d (by simpa [List.getLast?_cons_cons] using h)
    rw [List.dropLast_cons_cons, List.cons_append, ← ih]

/-! ## Rules -/

def rule (k : K) (ps : List Pt) (f : MT → List Nat → List Bool → Option (MT × Nat)) (s : MT) : Option (MT × Nat) :=
  if s.k = k then match pmatch ps s.T with | some (ns, R) => f s ns R | none => none else none

theorem rule_sound (k : K) (ps : List Pt) (f : MT → List Nat → List Bool → Option (MT × Nat))
    (hf : ∀ s ns R s' n c, s.k = k → app s.T blank = interp ps ns (app R blank) → f s ns R = some (s', n) →
      s.Rep c → ∃ c', steps n c = some c' ∧ s'.Rep c') : Sound (rule k ps f) := by
  intro s s' n c h hr
  unfold rule at h
  split at h
  · rename_i hk
    cases hm : pmatch ps s.T with
    | none => rw [hm] at h; cases h
    | some q => rw [hm] at h; exact hf s q.1 q.2 s' n c hk (pmatch_sound _ _ _ _ hm) h hr
  · cases h

theorem app_lit (w R : List Bool) : app (w ++ R) blank = app w (app R blank) := (app_app w R blank).symm

/-- Dp facing `0` → C facing `0 0 1 0`. -/
def rDpC : MT → Option (MT × Nat) :=
  rule .Dp [B0] fun s _ R => some (⟨.C, s.r, s.ds, [false, false, true, false] ++ R⟩, 6)

theorem rDpC_sound : Sound rDpC := rule_sound _ _ _ (by
  intro s ns R s' n c hk hT hf hr
  simp only [Option.some.injEq, Prod.mk.injEq] at hf; obtain ⟨rfl, rfl⟩ := hf
  simp only [MT.Rep, hk] at hr; subst hr
  refine ⟨_, ?_, rfl⟩
  rw [hT, app_lit]; exact dp_to_c _ _ _)

/-- Dp facing `1 0` → Yg facing `0` (window step 12). -/
def rDpY : MT → Option (MT × Nat) :=
  rule .Dp [B1, B0] fun s _ R => some (⟨.Yg, s.r, s.ds, false :: R⟩, 1)

theorem rDpY_sound : Sound rDpY := rule_sound _ _ _ (by
  intro s ns R s' n c hk hT hf hr
  simp only [Option.some.injEq, Prod.mk.injEq] at hf; obtain ⟨rfl, rfl⟩ := hf
  simp only [MT.Rep, hk] at hr; subst hr
  refine ⟨_, ?_, rfl⟩
  rw [hT]; exact dp_win12 _ _ _)

/-- Xw facing `1` → C facing `0 0 1`. -/
def rXwC : MT → Option (MT × Nat) :=
  rule .Xw [B1] fun s _ R => some (⟨.C, s.r, s.ds, [false, false, true] ++ R⟩, 5)

theorem rXwC_sound : Sound rXwC := rule_sound _ _ _ (by
  intro s ns R s' n c hk hT hf hr
  simp only [Option.some.injEq, Prod.mk.injEq] at hf; obtain ⟨rfl, rfl⟩ := hf
  simp only [MT.Rep, hk] at hr; subst hr
  refine ⟨_, ?_, rfl⟩
  rw [hT, app_lit]; exact xw_to_c _ _ _)

/-- Xw facing `0 1` → Aw facing `1` (window step 2). -/
def rXw01 : MT → Option (MT × Nat) :=
  rule .Xw [B0, B1] fun s _ R => some (⟨.Aw, s.r, s.ds, true :: R⟩, 1)

theorem rXw01_sound : Sound rXw01 := rule_sound _ _ _ (by
  intro s ns R s' n c hk hT hf hr
  simp only [Option.some.injEq, Prod.mk.injEq] at hf; obtain ⟨rfl, rfl⟩ := hf
  simp only [MT.Rep, hk] at hr; subst hr
  refine ⟨_, ?_, rfl⟩
  rw [hT]; exact xw_win2 _ _ _)

/-- Xw facing `0 0` → Aw facing `0` (window step 11). -/
def rXw00 : MT → Option (MT × Nat) :=
  rule .Xw [B0, B0] fun s _ R => some (⟨.Aw, s.r, s.ds, false :: R⟩, 1)

theorem rXw00_sound : Sound rXw00 := rule_sound _ _ _ (by
  intro s ns R s' n c hk hT hf hr
  simp only [Option.some.injEq, Prod.mk.injEq] at hf; obtain ⟨rfl, rfl⟩ := hf
  simp only [MT.Rep, hk] at hr; subst hr
  refine ⟨_, ?_, rfl⟩
  rw [hT]; exact xw_win11 _ _ _)

/-- Yg facing `0 0` → C facing `0 0 1 0 1 0`. -/
def rYg00 : MT → Option (MT × Nat) :=
  rule .Yg [B0, B0] fun s _ R => some (⟨.C, s.r, s.ds, [false, false, true, false, true, false] ++ R⟩, 7)

theorem rYg00_sound : Sound rYg00 := rule_sound _ _ _ (by
  intro s ns R s' n c hk hT hf hr
  simp only [Option.some.injEq, Prod.mk.injEq] at hf; obtain ⟨rfl, rfl⟩ := hf
  simp only [MT.Rep, hk] at hr; subst hr
  refine ⟨_, ?_, rfl⟩
  rw [hT, app_lit]; exact yg_to_c_00 _ _ _)

/-- Yg facing `0 1 0` → C facing `X = 0 0 1 0 1 1 0`. -/
def rYg010 : MT → Option (MT × Nat) :=
  rule .Yg [B0, B1, B0] fun s _ R => some (⟨.C, s.r, s.ds, [false, false, true, false, true, true, false] ++ R⟩, 7)

theorem rYg010_sound : Sound rYg010 := rule_sound _ _ _ (by
  intro s ns R s' n c hk hT hf hr
  simp only [Option.some.injEq, Prod.mk.injEq] at hf; obtain ⟨rfl, rfl⟩ := hf
  simp only [MT.Rep, hk] at hr; subst hr
  refine ⟨_, ?_, rfl⟩
  rw [hT, app_lit]; exact yg_to_c_010 _ _ _)

/-- Yg facing `0` → Dp facing `0 1` (window step 0). -/
def rYg0 : MT → Option (MT × Nat) :=
  rule .Yg [B0] fun s _ R => some (⟨.Dp, s.r, s.ds, false :: true :: R⟩, 1)

theorem rYg0_sound : Sound rYg0 := rule_sound _ _ _ (by
  intro s ns R s' n c hk hT hf hr
  simp only [Option.some.injEq, Prod.mk.injEq] at hf; obtain ⟨rfl, rfl⟩ := hf
  simp only [MT.Rep, hk] at hr; subst hr
  refine ⟨_, ?_, rfl⟩
  rw [hT]; exact yg_win0 _ _ _)

/-- P → C facing `0 0 1 0`. -/
def rPC : MT → Option (MT × Nat) :=
  rule .P [] fun s _ _ => some (⟨.C, s.r, s.ds, [false, false, true, false]⟩, 8)

theorem rPC_sound : Sound rPC := rule_sound _ _ _ (by
  intro s ns R s' n c hk hT hf hr
  simp only [Option.some.injEq, Prod.mk.injEq] at hf; obtain ⟨rfl, rfl⟩ := hf
  simp only [MT.Rep, hk] at hr; subst hr
  exact ⟨_, p_to_c _ _, rfl⟩)

/-- Q, last digit `d` → P with `d+1, 0`. -/
def rQP : MT → Option (MT × Nat) :=
  rule .Q [] fun s _ _ => match s.ds.getLast? with
    | some d => some (⟨.P, s.r, s.ds.dropLast ++ [d + 1, 0], []⟩, 25)
    | none => none

theorem rQP_sound : Sound rQP := rule_sound _ _ _ (by
  intro s ns R s' n c hk hT hf hr
  split at hf
  · rename_i d hd
    simp only [Option.some.injEq, Prod.mk.injEq] at hf; obtain ⟨rfl, rfl⟩ := hf
    simp only [MT.Rep, hk] at hr; subst hr
    have e : s.ds = s.ds.dropLast ++ [d] := split_last _ d hd
    refine ⟨_, ?_, rfl⟩
    rw [e, q_sweep]; simp
  · cases hf)

/-! ## Phase C -/

/-- Scan the digits from the right (given reversed): `inl ks` if all are odd, else `inr (prefix, stop digit, ks)`. -/
def scan : List Nat → List Nat → Sum (List Nat) (List Nat × Nat × List Nat)
  | [], acc => .inl acc
  | d :: rest, acc => if d % 2 = 1 then scan rest (d / 2 :: acc) else .inr (rest.reverse, d, acc)

theorem scan_inl : ∀ (rev acc ks : List Nat), scan rev acc = .inl ks → rev.reverse ++ odds acc = odds ks
  | [], acc, ks, h => by simp [scan] at h; subst h; simp
  | d :: rest, acc, ks, h => by
    simp only [scan] at h
    split at h
    · have := scan_inl rest (d / 2 :: acc) ks h
      rw [← this, show odds (d / 2 :: acc) = (2 * (d / 2) + 1) :: odds acc from rfl,
        show 2 * (d / 2) + 1 = d by omega]; simp
    · cases h

theorem scan_inr : ∀ (rev acc pre ks : List Nat) (b : Nat), scan rev acc = .inr (pre, b, ks) →
    rev.reverse ++ odds acc = pre ++ [b] ++ odds ks ∧ b % 2 = 0
  | [], acc, pre, ks, b, h => by simp [scan] at h
  | d :: rest, acc, pre, ks, b, h => by
    simp only [scan] at h
    split at h
    · have := scan_inr rest (d / 2 :: acc) pre ks b h
      rw [← this.1, show odds (d / 2 :: acc) = (2 * (d / 2) + 1) :: odds acc from rfl,
        show 2 * (d / 2) + 1 = d by omega]; exact ⟨by simp, this.2⟩
    · simp at h; obtain ⟨h1, h2, h3⟩ := h; subst h1 h2 h3
      exact ⟨by simp, by omega⟩

theorem scan_ds_inl {ds ks : List Nat} (h : scan ds.reverse [] = .inl ks) : ds = odds ks := by
  have := scan_inl _ _ _ h; simpa [odds] using this

theorem scan_ds_inr {ds pre ks : List Nat} {b : Nat} (h : scan ds.reverse [] = .inr (pre, b, ks)) :
    ds = pre ++ [b] ++ odds ks ∧ b % 2 = 0 := by
  have := scan_inr _ _ _ _ _ h; simpa [odds] using this

/-- C, stop digit `b` (even) with digits before it. -/
def rCin (s : MT) : Option (MT × Nat) :=
  if s.k = .C then
    match scan s.ds.reverse [] with
    | .inr (pre, b, ks) =>
      match pre.getLast? with
      | some a =>
        if b = 0 then some (⟨.PC, s.r, stepD pre.dropLast (a + 1) ks, s.T⟩, 9 + lcost ks + rcost ks)
        else some (⟨.PC, s.r, stepD (pre.dropLast ++ [a + 1] ++ List.replicate (2 * ((b - 2) / 2) + 1) 0) 0 ks, s.T⟩,
          9 + 10 * (2 * ((b - 2) / 2) + 2) + lcost ks + rcost ks)
      | none => none
    | .inl _ => none
  else none

theorem rCin_sound : Sound rCin := by
  intro s s' n c h hr
  unfold rCin at h
  split at h
  · rename_i hk
    simp only [MT.Rep, hk] at hr; subst hr
    split at h
    · rename_i pre b ks hs
      obtain ⟨hd, hb⟩ := scan_ds_inr hs
      split at h
      · rename_i a ha
        have hp := split_last pre a ha
        split at h
        · rename_i hb0
          simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h
          have e : s.ds = pre.dropLast ++ [a, 0] ++ odds ks := by rw [hd, hp, hb0]; simp
          rw [e]; exact c_zero _ _ _ _ _
        · rename_i hb0
          simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h
          have e : s.ds = pre.dropLast ++ [a, 2 * ((b - 2) / 2) + 2] ++ odds ks := by
            rw [hd, hp, show 2 * ((b - 2) / 2) + 2 = b by omega]; simp
          rw [e]; exact c_even _ _ _ _ _ _
      · cases h
    · cases h
  · cases h

/-- C, stop digit `b` is the first digit: the leftmost block grows. -/
def rCle (s : MT) : Option (MT × Nat) :=
  if s.k = .C then
    match scan s.ds.reverse [] with
    | .inr ([], b, ks) =>
        if b = 0 then some (⟨.PC, s.r + 6, rawD ks, s.T⟩, 9 + lcost ks + rcost ks)
        else some (⟨.PC, s.r + 3, stepD (List.replicate (2 * ((b - 2) / 2) + 1) 0) 0 ks, s.T⟩,
          9 + 10 * (2 * ((b - 2) / 2) + 2) + lcost ks + rcost ks)
    | _ => none
  else none

theorem rCle_sound : Sound rCle := by
  intro s s' n c h hr
  unfold rCle at h
  split at h
  · rename_i hk
    simp only [MT.Rep, hk] at hr; subst hr
    split at h
    · rename_i b ks hs
      obtain ⟨hd, hb⟩ := scan_ds_inr hs
      split at h
      · rename_i hb0
        simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h
        have e : s.ds = [0] ++ odds ks := by rw [hd, hb0]; simp
        rw [e]; exact c_lend_zero _ _ _
      · rename_i hb0
        simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h
        have e : s.ds = [2 * ((b - 2) / 2) + 2] ++ odds ks := by
          rw [hd, show 2 * ((b - 2) / 2) + 2 = b by omega]; simp
        rw [e]; exact c_lend_even _ _ _ _
    · cases h
  · cases h

/-- C, all digits odd, leftmost block `1^3` or `1^(6j+9)`: carry. -/
def rCcarry (s : MT) : Option (MT × Nat) :=
  if s.k = .C then
    match scan s.ds.reverse [] with
    | .inl (k :: ks) =>
        if s.r = 3 then some (⟨.PC, 3, stepD (List.replicate (2 * k + 2) 0) 0 ks, s.T⟩, lcost (k :: ks) + (8 * k + 37) + rcost ks)
        else if s.r % 6 = 3 ∧ 9 ≤ s.r then
          some (⟨.PC, 3, stepD (List.replicate (2 * ((s.r - 9) / 6) + 3) 0) 0 (k :: ks), s.T⟩,
            lcost (k :: ks) + (20 * ((s.r - 9) / 6) + 91) + rcost (k :: ks))
        else none
    | .inl [] =>
        if s.r % 6 = 3 ∧ 9 ≤ s.r then
          some (⟨.PC, 3, stepD (List.replicate (2 * ((s.r - 9) / 6) + 3) 0) 0 [], s.T⟩,
            lcost [] + (20 * ((s.r - 9) / 6) + 91) + rcost [])
        else none
    | _ => none
  else none

theorem rCcarry_sound : Sound rCcarry := by
  intro s s' n c h hr
  unfold rCcarry at h
  split at h
  · rename_i hk
    simp only [MT.Rep, hk] at hr; subst hr
    split at h
    · rename_i k ks hs
      have hd := scan_ds_inl hs
      split at h
      · rename_i h3
        simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h
        rw [hd, show raw s.r = raw 3 by rw [h3]]
        exact c_carry3 k ks (app s.T blank)
      · split at h
        · rename_i h9
          simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h
          obtain ⟨j, hj⟩ : ∃ j, s.r = 6 * j + 9 := ⟨(s.r - 9) / 6, by omega⟩
          rw [show (s.r - 9) / 6 = j by omega, hd, show raw s.r = raw (6 * j + 9) by rw [hj]]
          exact c_carry9 j _ _
        · cases h
    · rename_i hs
      have hd := scan_ds_inl hs
      split at h
      · rename_i h9
        simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h
        obtain ⟨j, hj⟩ : ∃ j, s.r = 6 * j + 9 := ⟨(s.r - 9) / 6, by omega⟩
        rw [show (s.r - 9) / 6 = j by omega, hd, show raw s.r = raw (6 * j + 9) by rw [hj]]
        exact c_carry9 j _ _
      · cases h
    · cases h
  · cases h

/-- `repL n w` is `w` written `n` times. -/
def repL : Nat → List Bool → List Bool
  | 0, _ => []
  | n + 1, w => w ++ repL n w

theorem app_repL (n : Nat) (w : List Bool) (X : Tape) : app (repL n w) X = rep n w X := by
  induction n with
  | zero => rfl
  | succ n ih => rw [repL, ← app_app, ih, rep_succ]

def modRL : List Nat → List Bool → List Bool
  | [], T => T
  | k :: ks, T => false :: false :: (repL (3 * k + 2) [true, false] ++ modRL ks T)

theorem app_modRL : ∀ (ks : List Nat) (T : List Bool), app (modRL ks T) blank = modR ks (app T blank)
  | [], T => rfl
  | k :: ks, T => by
    show cons false (cons false (app (repL (3 * k + 2) [true, false] ++ modRL ks T) blank)) = _
    rw [← app_app, app_repL, app_modRL ks T]; rfl

/-- C, all digits odd, leftmost block `1^(6j+6)`, and `0 0 1` ahead after the odd digits become words: a nest. -/
def rCnest (s : MT) : Option (MT × Nat) :=
  if s.k = .C ∧ s.r % 6 = 0 ∧ 6 ≤ s.r then
    match scan s.ds.reverse [] with
    | .inl ks =>
      match pmatch [B0, B0, B1] (modRL ks s.T) with
      | some (_, R) => some (⟨.Yg, 3, List.replicate (2 * ((s.r - 6) / 6) + 1) 0, R⟩, lcost ks + (20 * ((s.r - 6) / 6) + 26))
      | none => none
    | _ => none
  else none

theorem rCnest_sound : Sound rCnest := by
  intro s s' n c h hr
  unfold rCnest at h
  split at h
  · rename_i hk
    simp only [MT.Rep, hk.1] at hr; subst hr
    split at h
    · rename_i ks hs
      have hd := scan_ds_inl hs
      split at h
      · rename_i ns R hm
        simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h
        have hT := pmatch_sound _ _ _ _ hm
        rw [app_modRL] at hT
        refine ⟨_, ?_, rfl⟩
        obtain ⟨j, hj⟩ : ∃ j, s.r = 6 * j + 6 := ⟨(s.r - 6) / 6, by omega⟩
        rw [show (s.r - 6) / 6 = j by omega, hd, show raw s.r = raw (6 * j + 6) by rw [hj]]
        exact c_nest j ks _ _ hT
      · cases h
    · cases h
  · cases h

end H115779
