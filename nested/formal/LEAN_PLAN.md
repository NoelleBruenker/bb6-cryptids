# Full Lean proof of non-halting for M1 = 1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD--- : plan and status

## Done (kernel-checked, no native_decide; `lean/check_macro.sh`, LEAN_CACHE=off rebuild passes)
- Every macro step the Python checks use is a Lean theorem (AUDIT.md: all rows L).
- `MacroT.lean`, `MacroT2.lean`: the macro model as a program. `MT` = kind, r, digits, finite tape ahead.
  `MT.Rep s c` = machine config c is the one s stands for (PC is a relation: `IsPC`). 46 rules, each
  `MT → Option (MT × Nat)` with a proof `Sound` (from `Rep s c` and the rule's answer, the machine reaches a config
  the answer stands for in exactly that many steps). Verified tape-prefix matcher `pmatch` (`pmatch_sound`).
- `MacroRunT.lean`: `mstep` (rules in macro4.py order, maximal-word filters), `mrun`, `mstep_sound`, `mrun_sound`.
  Cross-check (lean2/xcheck): Lean mstep vs Python macro4 on 4,800 random states, next C state identical in every case
  (including agreement on "no rule").
- `InitT.lean`: blank tape → C(3,[0],001) in 43 steps (`decide +kernel` on the list simulator) → first nest
  Yg(3,[0]^5, …) after 27 macro steps (`run_nest1`, `decide +kernel`): `reach_nest1`.
- Every rule takes ≥ 1 machine step, so "mstep is defined forever along the run" implies non-halting.

## Key facts for the invariant
- The C rules fail only when the digit list is empty (all-odd lists always carry or nest; a nest needs `0 0 1` ahead,
  which modR gives whenever the odd tail is nonempty). So at C states the only digit condition is ds ≠ [].
- All other rules depend on the tape ahead only (and on S's last digit for the window steps, which is ≥ 1 for PC).
- The tape ahead changes digit-independently except at nests, which prepend words W_{3k+2}.

## Remaining
1. **Tape layer (Layer 1).** A language Inv_T of tapes (tokens: W_n, half-words H_p, ≤ 1 X, end W_1·blank) with a
   finite abstract description (first ≤ 2 tokens + size classes: exact below a threshold, else residue mod 3) and an
   abstract step proved sound against `mstep`: for every concrete state in the concretization, `mstep` is defined and
   its result is in the concretization of an abstract successor. Closure of the abstract graph by `decide`.
   Needs symbolic versions of the token-reading rules (sizes as `n = c + 3t`), which the rule theorems already are
   (they hold for all k).
2. **Digit layer (Layer 2).** ds ≠ [] at every C. Outside windows: Lemma A1 (drawdown ≤ 1) on the digit tail;
   in windows: the window trees (start list [0]^(2j+1)) with the j axis as a symbolic family.
3. **Assembly.** Invariant = Layer 1 ∧ Layer 2 (or a product abstraction); induction gives mstep defined forever from
   `sNest1`, hence `¬ HaltsFromBlank`.

Plan: prototype the abstract domains in Python first (cheap to iterate until the abstract graph closes with no
spurious failure), then port each abstract rule with its soundness proof.
