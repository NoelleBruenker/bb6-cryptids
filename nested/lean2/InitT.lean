import MacroRunT

/-! # From blank tape to the first nest, on the macro program

After 43 steps from blank tape the machine is in phase C with leftmost block `1^3`, digits `[0]` and `0 0 1` ahead.
From there 27 steps of the macro program (1,211 machine steps) reach the first nest: phase Y with leftmost block
`1^3` and digits `[0,0,0,0,0]`. -/

namespace H115779
open TM

def s43 : MT := ⟨.C, 3, [0], [false, false, true]⟩

theorem reach_s43 : ∃ c, steps 43 init = some c ∧ s43.Rep c := by
  have h := blank_reaches trans (n := 43) (q := .A)
    (c := ⟨[true, true, false, true, true, true], [false, false, false, true, false], .D⟩) (by decide +kernel)
  refine ⟨_, h, ?_⟩
  show (⟨app [true, true, false, true, true, true] blank, app [false, false, false, true, false] blank, .D⟩ : Config) =
    ⟨enc [0] (raw 3), cons false (app [false, false, true] blank), .D⟩
  have e : app [false, false, false, true, false] blank = cons false (app [false, false, true] blank) := by
    show cons false (cons false (cons false (cons true (cons false blank)))) = _
    rw [cons_false_blank]; rfl
  rw [e]; rfl

def sNest1 : MT := ⟨.Yg, 3, [0, 0, 0, 0, 0],
  [false, true, false, false, false, true, false, true, false, false, false, true, false, true, false, false,
   false, true, false, true, false, false, false, true, false, true, false, false, false, true, false, true,
   false, false, false, true, false]⟩

theorem run_nest1 : mrun 27 s43 = some (sNest1, 1211) := by decide +kernel

/-- **The first nest** is reached from blank tape after 1,254 steps. -/
theorem reach_nest1 : ∃ c, steps (43 + 1211) init = some c ∧ sNest1.Rep c := by
  obtain ⟨c, h1, r1⟩ := reach_s43
  obtain ⟨c', h2, r2⟩ := mrun_sound 27 s43 sNest1 1211 c run_nest1 r1
  exact ⟨c', steps_seq trans h1 h2, r2⟩

end H115779
