import WinLocal
import MacroMisc

/-! # The 15 local window steps re-read as macro steps

`Aw L ds R` is phase PC with digits `ds ++ [1]` (`aw_isPC`), so every rule that starts `L 1 A>` is stated once, for
PC with last digit `d+1`; it leaves the digits `S ++ [d]` and a short literal tail. Checked by Lean's kernel. -/

namespace H115779
open TM

theorem aw_isPC (L : Tape) (ds : List Nat) (R : Tape) : IsPC L (ds ++ [1]) R (Aw L ds R) :=
  ⟨cons false (enc ds L), by rw [enc_snoc]; rfl, rfl⟩

theorem pc_last (L L' : Tape) (S : List Nat) (d : Nat)
    (h : app [true, true, true, true, true] L' = enc (S ++ [d + 1]) L) :
    t3 L' = cons true (enc (S ++ [d]) L) := by
  rw [enc_snoc, show 3 * (d + 1) + 2 = 5 + 3 * d by omega, app_ones_add] at h
  have h5 := congrArg (fun t => tail (tail (tail (tail (tail t))))) h
  have e : L' = app (ones (3 * d)) (cons false (enc S L)) := h5
  rw [e, enc_snoc, show 3 * d + 2 = 2 + 3 * d by omega, app_ones_add]; rfl

theorem pc_grow (L L' : Tape) (S : List Nat) (e : Nat)
    (h : app [true, true, true, true, true] L' = enc (S ++ [e]) L) :
    app [true, true, true, true, true] (t3 L') = enc (S ++ [e + 1]) L := by
  rw [enc_snoc, show 3 * (e + 1) + 2 = 3 + (3 * e + 2) by omega, app_ones_add, ← enc_snoc, ← h]; rfl

/-- win 0: Yg facing `0` is Dp facing `0 1`. -/
theorem yg_win0 (L : Tape) (ds : List Nat) (R : Tape) :
    steps 1 (Yg L ds (cons false (R))) = some (Dpw L ds (cons false (cons true (R)))) := win_local_0 _ R

/-- win 2: Xw facing `0 1` is Aw facing `1`. -/
theorem xw_win2 (L : Tape) (ds : List Nat) (R : Tape) :
    steps 1 (Xw L ds (cons false (cons true (R)))) = some (Aw L ds (cons true (R))) := win_local_2 _ R

/-- win 11: Xw facing `0 0` is Aw facing `0`. -/
theorem xw_win11 (L : Tape) (ds : List Nat) (R : Tape) :
    steps 1 (Xw L ds (cons false (cons false (R)))) = some (Aw L ds (cons false (R))) := win_local_11 _ R

/-- win 12: Dp facing `1 0` is Yg facing `0`. -/
theorem dp_win12 (L : Tape) (ds : List Nat) (R : Tape) :
    steps 1 (Dpw L ds (cons true (cons false (R)))) = some (Yg L ds (cons false (R))) := win_local_12 _ R

/-- win 5: PC facing `0 1 0 0`: the last digit grows by one, still PC. -/
theorem pc_win5 (L : Tape) (S : List Nat) (e : Nat) (R : Tape) (c : Config) (hc : IsPC L (S ++ [e]) (cons false (cons true (cons false (cons false (R))))) c) :
    ∃ c', steps 3 c = some c' ∧ IsPC L (S ++ [e + 1]) (cons false (R)) c' := by
  obtain ⟨L', h, rfl⟩ := hc
  exact ⟨_, win_local_5 _ R, t3 L', pc_grow L L' S e h, rfl⟩

/-- win 8: PC facing `0 1 0 1`: the last digit grows by one, still PC. -/
theorem pc_win8 (L : Tape) (S : List Nat) (e : Nat) (R : Tape) (c : Config) (hc : IsPC L (S ++ [e]) (cons false (cons true (cons false (cons true (R))))) c) :
    ∃ c', steps 3 c = some c' ∧ IsPC L (S ++ [e + 1]) (cons true (R)) c' := by
  obtain ⟨L', h, rfl⟩ := hc
  exact ⟨_, win_local_8 _ R, t3 L', pc_grow L L' S e h, rfl⟩

/-- win 1: PC with last digit `d+1` facing `0 0 1 1`. -/
theorem pc_win1 (L : Tape) (S : List Nat) (d : Nat) (R : Tape) (c : Config) (hc : IsPC L (S ++ [d + 1]) (cons false (cons false (cons true (cons true (R))))) c) :
    steps 13 c = some (Cw L (S ++ [d]) (cons true (cons false (cons true (cons false (R)))))) := by
  obtain ⟨L', h, rfl⟩ := hc
  rw [pc_last L L' S d h]
  rw [Cw]
  exact win_local_1 _ R

/-- win 3: PC with last digit `d+1` facing `1 1 0`. -/
theorem pc_win3 (L : Tape) (S : List Nat) (d : Nat) (R : Tape) (c : Config) (hc : IsPC L (S ++ [d + 1]) (cons true (cons true (cons false (R)))) c) :
    steps 4 c = some (Xw L (S ++ [d]) (cons false (R))) := by
  obtain ⟨L', h, rfl⟩ := hc
  rw [pc_last L L' S d h]
  rw [Xw]
  exact win_local_3 _ R

/-- win 4: PC with last digit `d+1` facing `1 0 1 0 0 0 0`. -/
theorem pc_win4 (L : Tape) (S : List Nat) (d : Nat) (R : Tape) (c : Config) (hc : IsPC L (S ++ [d + 1]) (cons true (cons false (cons true (cons false (cons false (cons false (cons false (R)))))))) c) :
    steps 8 c = some (Dpw L ((S ++ [d]) ++ [0]) (cons false (R))) := by
  obtain ⟨L', h, rfl⟩ := hc
  rw [pc_last L L' S d h]
  rw [Dpw, enc_append (S ++ [d]) [0] L]
  exact win_local_4 (enc (S ++ [d]) L) R

/-- win 6: PC with last digit `d+1` facing `1 0 0 0`. -/
theorem pc_win6 (L : Tape) (S : List Nat) (d : Nat) (R : Tape) (c : Config) (hc : IsPC L (S ++ [d + 1]) (cons true (cons false (cons false (cons false (R))))) c) :
    steps 5 c = some (Dpw L (S ++ [d]) (cons false (R))) := by
  obtain ⟨L', h, rfl⟩ := hc
  rw [pc_last L L' S d h]
  rw [Dpw]
  exact win_local_6 _ R

/-- win 7: PC with last digit `d+1` facing `1 0 1 0 0 0 1`. -/
theorem pc_win7 (L : Tape) (S : List Nat) (d : Nat) (R : Tape) (c : Config) (hc : IsPC L (S ++ [d + 1]) (cons true (cons false (cons true (cons false (cons false (cons false (cons true (R)))))))) c) :
    steps 8 c = some (Dpw L ((S ++ [d]) ++ [0]) (cons true (R))) := by
  obtain ⟨L', h, rfl⟩ := hc
  rw [pc_last L L' S d h]
  rw [Dpw, enc_append (S ++ [d]) [0] L]
  exact win_local_7 (enc (S ++ [d]) L) R

/-- win 9: PC with last digit `d+1` facing `1 0 1 0 0 1 0 1 0`. -/
theorem pc_win9 (L : Tape) (S : List Nat) (d : Nat) (R : Tape) (c : Config) (hc : IsPC L (S ++ [d + 1]) (cons true (cons false (cons true (cons false (cons false (cons true (cons false (cons true (cons false (R)))))))))) c) :
    steps 10 c = some (Xw L ((S ++ [d]) ++ [0, 0]) (cons false (R))) := by
  obtain ⟨L', h, rfl⟩ := hc
  rw [pc_last L L' S d h]
  rw [Xw, enc_append (S ++ [d]) [0, 0] L]
  exact win_local_9 (enc (S ++ [d]) L) R

/-- win 10: PC with last digit `d+1` facing `1 0 1 0 0 1 0 0 0 1`. -/
theorem pc_win10 (L : Tape) (S : List Nat) (d : Nat) (R : Tape) (c : Config) (hc : IsPC L (S ++ [d + 1]) (cons true (cons false (cons true (cons false (cons false (cons true (cons false (cons false (cons false (cons true (R))))))))))) c) :
    steps 11 c = some (Dpw L ((S ++ [d]) ++ [0, 0]) (cons true (R))) := by
  obtain ⟨L', h, rfl⟩ := hc
  rw [pc_last L L' S d h]
  rw [Dpw, enc_append (S ++ [d]) [0, 0] L]
  exact win_local_10 (enc (S ++ [d]) L) R

/-- win 13: PC with last digit `d+1` facing `1 0 1 0 1 0`. -/
theorem pc_win13 (L : Tape) (S : List Nat) (d : Nat) (R : Tape) (c : Config) (hc : IsPC L (S ++ [d + 1]) (cons true (cons false (cons true (cons false (cons true (cons false (R))))))) c) :
    steps 7 c = some (Xw L ((S ++ [d]) ++ [0]) (cons false (R))) := by
  obtain ⟨L', h, rfl⟩ := hc
  rw [pc_last L L' S d h]
  rw [Xw, enc_append (S ++ [d]) [0] L]
  exact win_local_13 (enc (S ++ [d]) L) R

/-- win 14: PC with last digit `d+1` facing `1 0 0 1`. -/
theorem pc_win14 (L : Tape) (S : List Nat) (d : Nat) (R : Tape) (c : Config) (hc : IsPC L (S ++ [d + 1]) (cons true (cons false (cons false (cons true (R))))) c) :
    steps 5 c = some (Dpw L (S ++ [d]) (cons true (R))) := by
  obtain ⟨L', h, rfl⟩ := hc
  rw [pc_last L L' S d h]
  rw [Dpw]
  exact win_local_14 _ R

end H115779
