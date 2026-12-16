import Direct
import Landing

/-!
# Nonhalting of machine H115779

    1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---

At each outer frame the initial gap is positive. If all the frame's
fuel is consumed, the residual counter is below twice its scale.
There are three possibilities for the next return.

* No internal call. The end sweep gives a safe new frame directly.
* One call. The child has even internal runs. It cannot reach the park
  with a zero counter, and the budget estimate survives its return.
* Two calls. The grandchild copies its parent's processed blocks, with
  one more leading zero. It has exactly three times the old scale left
  at the park and can cross the remaining fuel without further calls.
-/

namespace H115779.Bin
open TM Counter

/-- Second internal call. This is the bottom of the descent. -/
theorem Cut.second {f ps c v k rem} (cut : Cut f ps c v k rem)
    (hf : Fresh f.j f.bs f.r) (g ds) :
    Recur (f.atTape (park g (fuel ds T0))) := by
  obtain ⟨qs,eq⟩ := cut.front
  have he := hf.even
  rw [eq] at he
  have t := cut.path
  have odd := t.odd (cap_odd hf.head)
  obtain ⟨code,x,y,u,lt⟩ := t.copy hf.head he.left
  have s := Supply.of_path (show 0<f.j+1 by omega) he.left u odd lt
  have gap := t.shift u
  have bal : 2*(x-c)=3*width (f.j+1) ps := by rw [width_succ]; omega
  let T := park g (fuel ds T0)
  have e := cut.step hf.head code T
  obtain ⟨l,h,a⟩ := inner_end (Nat.succ_pos f.j) u (Nat.le_of_lt lt) (marked_park k (fuel rem T))
  exact (return_two s h bal k rem g ds (cut.more hf)).pre (e.trans a)

/-- First internal call. Either the child consumes all its words
or it makes exactly one more call. -/
theorem Cut.first {f ps c v k rem} (cut : Cut f ps c v k rem) (hj : 0<f.j) : Recur f.pos := by
  have t := cut.path
  obtain ⟨j,bs,code,hf⟩ := t.child hj
  let g : Frame := ⟨j,bs,c⟩
  have e := cut.step hj code T0
  rcases g.scan with ⟨x,y,u,le⟩|⟨qs,x,y,m,ds,w⟩
  · have lt := hf.after u le
    have s := Supply.of_path hf.head hf.even u hf.odd lt
    obtain ⟨l,h,a⟩ := inner_end hf.head u le (marked_park k (fuel rem T0))
    exact (return_one s h k rem).pre (e.trans a)
  · exact (w.second hf k rem).pre e

theorem Frame.recur (f : Frame) (safe : f.Safe) : Recur f.pos := by
  rcases f.scan with ⟨c,v,t,le⟩|⟨ps,c,v,k,ks,h⟩
  · exact Frame.direct safe t le
  · exact h.first safe.1

end H115779.Bin

/-- The six-state machine H115779 does not halt from blank tape. -/
theorem H115779.nonhalting : ¬ H115779.HaltsFromBlank :=
  H115779.Bin.never_of_recur H115779.Bin.Frame.recur

namespace H115779

/-- A direct formulation in ordinary tape cells. After every natural
number of steps from the all-zero tape the head has a configuration.
If it is in F, the bit under the head is zero. -/
theorem runs_forever (n : Nat) :
    ∃ c : TM.Cfg St,
      TM.steps trans n ⟨fun _ => false, fun _ => false, .A⟩ = some c ∧
      (c.st = .F → c.r 0 = false) := by
  cases e : TM.fsteps trans n (TM.FCfg.blank .A) with
  | none => exact False.elim (nonhalting (TM.halts_of_fsteps_none trans e))
  | some d =>
    have h := TM.blank_reaches trans e
    refine ⟨_,h,?_⟩
    intro hf
    cases b : d.toCfg.r 0 with
    | false => rfl
    | true =>
      apply False.elim
      apply nonhalting
      refine ⟨n,d.toCfg,h,?_⟩
      rw [TM.step,hf,b]
      rfl

end H115779

#print axioms H115779.nonhalting
#print axioms H115779.runs_forever
