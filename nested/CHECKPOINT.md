# BB(6) holdout M1 = 1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD--- : checkpoint (15 Dec 2026)

## 1. Kernel-checked in Lean (Lean 4.34, bbe `tools/lean`, `check_macro.sh`: ALL CHECKED)
| What | Where |
|---|---|
| Macro model `MT` (kinds C/PC/Aw/Dp/Yg/Xw/P/Q, block 1^r, digits as 0 1^(3d+2), finite tape ahead) and `Sound` | MacroT.lean |
| Every macro rule sound: C in/le/carry/nest, PC/Aw walks, Dp/Xw/Yg, P/Q ends, windows | MacroT, MacroT2, MacroRunT (`rulesT_sound`, `mstep_sound`, `mrun_sound`) |
| Blank tape -> first nest `sNest1` (43 + 1,211 steps) | InitT (`reach_nest1`) |
| Symbolic tapes (affine counts, opaque tails) and a sound symbolic matcher | SymCore (`smatch_sound`) |
| Symbolic rule specs (digit-spec and window-spec), 14 theorems | SymRules, SymRules2 (`dspecs_ok`) |
| **New: conditional theorem.** A set of macro states containing `sNest1` and closed under `mstep` (each step >= 1 machine step) implies the machine never halts | MacroInv (`not_halts_of_macro_inv`, `not_halts_of_cfg_inv`) |
| bbe, earlier: a halt needs a sweep the proved sweep rules don't cover | Reduce (`halts_imp_uncovered`) |
| bbe, earlier: no halt in the first 4*10^14 steps (cell by cell, native_decide) | RunLong (`no_halt_long`), Nested (`nested_run`) |

So **the only missing piece is the invariant `I`**: a description of the macro states the run can reach, closed under the
proved macro program. Everything around it is checked.

## 2. Empirical (strong evidence, not proved)
- Proved sweep rules run in C: 1.8*10^19 steps, no uncovered sweep (bbe). Exactly one nested run so far (sweep 5,391);
  the next is ~10^800 sweeps away.
- Macro rule set complete on every sample (0 raw-TM fallbacks over 1.32M macro steps; 24k macro steps TM-checked).
- Outside nests, the symbolic closure works: 881 symbolic states, 0 fails (words grammar S, Phi >= 3).
- Robustness: 1000 random macro configurations (any kind, any r, any digits, any order of W/X/H tokens) never halt in
  5*10^6 steps; 200 crafted "spurious" nests at X fronts never halt in 2*10^8 steps.

## 2b. Correction: the main proof line already sidesteps the race (A1 route, closure/PROOF_OUTLINE_A1.md)
The A1 argument (sessions 15i-15t, verify_all 26/26 PASS) does NOT need "no nest at X fronts": outside windows the tape
evolves independently of the digits, so every C state is allowed to nest (nondeterministically), and every nest opens a
window that a finite tree check (a2tree5/6, explicit start C(3,[0]^(2j+1), X(h)·tokens), DFS over the next tokens, sizes by
affine certificates) shows ends on a closed front (210 fronts) with no halt. So the race is only an obstacle for
digit-coupled invariants; the A1 route replaces it by finite window checks. Its open items: [C]/[W] tags in the outline
(affine-extension lemma, periodicity write-up, halting-family derivation, nest-inside-window case from 16g), and the Lean
encoding of closure + windows + certificates (session 16's symbolic engine was the attempt; windows did not converge there
because digits were explicit and the post-nest word star is unbounded, while the tree check stops as soon as L >= 4 and
the explored X tokens are consumed).

**Update (16o): the A1 tree check has a hole.** Its verdict ignores X tokens beyond the explored prefix; for an X-front nest
with j >= 2 the window is declared done before the buried X (the old front) is read. Modelling that X faithfully (coarse2.py)
produces real-but-junk tapes (W1 . X adjacency, then a 111 pattern) where the digit-free outside regime allows further nests.
So the A1 route also needs "no nest at an X front" (the W lemma), i.e. the same wall as section 3.

## 3. Why no closed digit-coupled invariant yet
Every finite abstraction tried leaks at the same spot: a nest (all digits odd, r = 0 mod 6) at an X front, which the
real machine never does. In real runs the digit counter overflows only when its fuel (the tape words a nest wrote)
is exhausted; X fronts always carry an even digit, usually an old leading 0 (first even digit at index 0..5, rarely
deeper). With the real left part the inner counter never overflows during the fuel stretch, with margin ~1.5x that
wobbles with the left part (session 13f). That is a quantitative race, invisible to regular abstractions.

Tried and failed (details in NOTES.md 16g-16n):
- grammar x Phi, stack abstraction (14a/b); head x tape product (16i); coupled (head, tape) pairs (16j);
- coarse token closure with nests anywhere (16m/n): buried X tokens produce ever new junk adjacencies;
- n-gram closed language, k <= 12 (16l); FAR (DFA + derived NFA), DFAs <= 5 states both sides, plus hand-built
  run-length-mod-3/6 DFAs (16n).

## 4. Routes forward
0. **Formalize the A1 route** (recommended after re-reading 15i-15t): encode its window tree as symbolic window families
   (symtm-style, one Lean theorem per family, or a checker over the tree with an affine-extension lemma), reuse the
   881-state outside closure, and feed the result into not_halts_of_macro_inv.
1. **Race lemma**: prove inner overflow can't precede fuel exhaustion, from the exact proc recursion
   (proof_proc.md, already proved on paper) plus a bound on the left encoding. Then build `I` as "frame stack" states
   whose nests happen only at F fronts.
2. **Harmless deeper nests**: show a nest at any front still ends in a sweep configuration; needs macro rules for all
   buried-X adjacencies (variety looked unbounded).
3. Larger automata searches (SAT-based FAR): cheap, unlikely to work for a race.

## 5. Update (16p-16q): the "no X-front nest" lemma, sharpened and tested
- Reduction (paper, from macro.py's C rules): a C output is all-odd iff its input is odd^m 0 1^n; an X-front all-odd C
  needs the bare route after such an output at a W1.word front (lemma L*), and a nest there additionally needs
  r = 0 mod 6, i.e. an odd number of r+3 events (Y-empty, b >= 2) since the level start.
- Exhaustive search over all token tapes up to depth 6 from level starts (closure/ls/ex2.py, ~4.5M tapes):
  L* itself fails (hundreds of hits), but every hit has r = 3 mod 6; 0 X-front nests. 3 crafted tapes HALT, all with an
  X token directly before the tape end, so any tape language must exclude that.
- Starting directly in an r = 0 phase with grammar tapes (ex3.py) gives X-front nests. So the open lemma is
  history-dependent: which fronts can an r+3 flip occur at, given the nest recursion that wrote the tape.
- **Open lemma, precisely:** in every configuration reachable from blank, no C state at an X front has all-odd digits
  with r = 0 mod 6 (r >= 6). With it, the A1 route closes (the outside closure never sees a buried X).
