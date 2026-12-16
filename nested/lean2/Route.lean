import Digits
import MacroT2

/-!
## Returning to the countdown after a pair of sweeps

A location is either the ordinary right end, or an inner pass about
to read another fuel word. Both run the same countdown. A zero fuel
digit and the end marker have identical effects on the counter.
-/

namespace H115779.Bin
open TM Counter

/-- At least n raw machine transitions, ending in d. -/
def Span (n : Nat) (c d : Config) : Prop := ∃ k, n ≤ k ∧ steps k c = some d

namespace Span

theorem of_steps {n c d} (h : steps n c = some d) : Span n c d := ⟨_,Nat.le_refl _,h⟩
theorem refl (c) : Span 0 c c := of_steps rfl
theorem trans {n m c d e} (h : Span n c d) (g : Span m d e) : Span (n+m) c e := by
  obtain ⟨a,ha,sa⟩ := h
  obtain ⟨b,hb,sb⟩ := g
  exact ⟨a+b,by omega,steps_seq H115779.trans sa sb⟩
theorem weaken {m n c d} (h : Span n c d) (le : m ≤ n) : Span m c d := by
  obtain ⟨a,ha,sa⟩ := h
  exact ⟨a,by omega,sa⟩

end Span

/-- A word of size 3k+1. The end marker is park 0 blank. -/
def park (k : Nat) (R : Tape) := app [false,false,true,false] (rep k W6 R)

def skip (T : Tape) : Tape := TM.tail (TM.tail (TM.tail T))
def Marked (T : Tape) := T = app [false,false,true] (skip T)
def gate (l : Counter) (T : Tape) := Yg (raw l.cells) l.tail (skip T)

theorem marked_park (k : Nat) (R : Tape) : Marked (park k R) := rfl
theorem fw_eq (k : Nat) (R : Tape) :
    fw k R = app [false,false,true,false,true,false] (rep k W6 R) := by
  have e := rep_rotate k [true,false,true,false] W6 W6 rfl R
  change cons false (cons false (rep k W6 (app [true,false,true,false] R))) = _
  rw [← e]
  rfl

theorem marked_fw (k : Nat) (R : Tape) : Marked (fw k R) := by rw [fw_eq]; rfl

theorem marked_fuel (ks : List Nat) {R : Tape} (h : Marked R) : Marked (fuel ks R) := by
  cases ks with
  | nil => exact h
  | cons k ks => exact marked_fw _ _

theorem fuel_append (ks ms : List Nat) (R : Tape) : fuel (ks ++ ms) R = fuel ks (fuel ms R) := by
  induction ks with
  | nil => rfl
  | cons k ks ih => simp only [List.cons_append, fuel, ih]

theorem park_eq (k : Nat) {R : Tape} (h : Marked R) : park k R = ww1 k (skip R) := by
  unfold park
  have e := rep_rotate k [true,false] W6 W6 rfl R
  change cons false (cons false (app [true,false] (rep k W6 R))) = _
  rw [e]
  conv => lhs; rw [h]
  rfl

theorem pc_end {l m} (h : Core l m) : Span 1 (l.cfg T0) (m.cfg T0) := by
  obtain ⟨n,c,hn,hs,L',he,rfl⟩ := h T0
  have h1 := pc_f_end_enc 0 L' (raw m.cells) m.tail he
  rw [Nat.mul_zero, List.replicate_zero, List.append_nil] at h1
  exact ⟨_,by omega,steps_seq trans hs h1⟩

/-- On reading a fuel digit k, the X turn leaves the word 3k+1. -/
theorem enter_park (l : Counter) (t k : Nat) (R : Tape) :
    Span 1 (gate (l.X t) (fw k R)) ((l.W t).cfg (park k R)) := by
  rw [fw_eq]
  let V := rep k W6 R
  let T := app [false,false,true,false,true,true,false] V
  have g : steps 7 (gate (l.X t) (app [false,false,true,false,true,false] V)) =
      some ((l.X t).cfg T) := yg_to_c_010 _ _ V
  obtain ⟨n,c,hn,hs,L',he,rfl⟩ := coreX l t T
  have h1 := pc_to_xw L' _ _ (cons false V) he
  have h2 := xw_to_c (raw (l.W t).cells) (l.W t).tail (cons false V)
  exact ⟨_,by omega,steps_seq trans g (steps_seq trans hs (steps_seq trans h1 h2))⟩

theorem leave_park {l m} (h : Core l m) (k : Nat) {R : Tape} (hr : Marked R) :
    Span 1 (l.cfg (park k R)) (gate (m.z (2*k)) R) := by
  rw [park_eq k hr]
  obtain ⟨n,c,hn,hs,L',he,rfl⟩ := h (ww1 k (skip R))
  have g := pc_w1 k L' _ _ (skip R) he
  simp only [gate,z,cells_put,tail_put]
  exact ⟨_,by omega,steps_seq trans hs g⟩

theorem read_word {l m} (h : Pair l m) (t k : Nat) {R : Tape} (hr : Marked R) :
    Span 2 (gate (l.X t) (fw k R)) (gate ((m.X (t+1)).z (2*k)) R) :=
  (enter_park l t k R).trans (leave_park (h.coreW t) k hr)

/-- The counter can be stepped in either context. -/
inductive Loc
  | outer
  | inner (R : Tape) (marked : Marked R)

namespace Loc

def more : Loc → Loc
  | outer => outer
  | inner R _ => inner (fw 0 R) (marked_fw _ _)
def atC : Loc → Counter → Config
  | outer, l => l.cfg T0
  | inner R _, l => gate l R
def load : Nat → Loc → Loc
  | 0, e => e
  | n+1, e => (load n e).more

theorem outer_load (n : Nat) : load n outer = outer := by
  induction n with
  | zero => rfl
  | succ n ih => rw [load, ih]; rfl

theorem inner_load (n : Nat) (R : Tape) (hr : Marked R) :
    load n (inner R hr) = inner (fuel (List.replicate n 0) R) (marked_fuel _ hr) := by
  induction n with
  | zero => rfl
  | succ n ih => rw [load, ih, List.replicate_succ]; rfl

theorem one (loc : Loc) {l m} (h : Pair l m) (t : Nat) :
    Span 2 (loc.more.atC (l.X t)) (loc.atC (m.X (t+1))) := by
  cases loc with
  | outer => exact (pc_end (coreX l t)).trans (pc_end (h.coreW t))
  | inner R hr => exact read_word h t 0 hr

/-- Skip n ordinary pairs at the outer end, or across n zero fuel digits. -/
theorem many (loc : Loc) {l : Counter} {c v : Nat} (h : Flat l.a l.p c v)
    (t n : Nat) (le : n ≤ c) :
    ∃ m : Counter, Flat m.a m.p (c-n) v ∧
      Span (2*n) ((load n loc).atC (l.X t)) (loc.atC (m.X (t+n))) := by
  induction n generalizing l c t with
  | zero => exact ⟨_, h, Span.refl _⟩
  | succ n ih =>
    obtain ⟨m,hm⟩ := pair_of_pos l (h.live (by omega))
    have step := (load n loc).one hm t
    obtain ⟨o,ho,g⟩ := ih (l:=m) (c:=c-1) (h.tick hm.tick) (t+1) (by omega)
    rw [show c-(n+1)=c-1-n by omega, show t+(n+1)=t+1+n by omega,
      show 2*(n+1)=2+2*n by omega, load]
    exact ⟨o,ho,step.trans g⟩

end Loc

end H115779.Bin
