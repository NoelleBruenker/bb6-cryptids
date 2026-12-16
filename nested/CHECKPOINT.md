# BB(6) holdout M1 = 1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD--- (bbchallenge 115779): status report

> **Update, 16 Dec 2026. Proven nonhalting from blank in Lean.**
> [Nonhalt.lean](lean2/Nonhalt.lean) proves `H115779.nonhalting` and `H115779.runs_forever`.
> See [the proof and reproduction instructions](NONHALTING.md) for the binary countdown
> invariant and the checks against busy-beaver-explorer at `e76b68e3`.
> The report below records the earlier investigation.

15 Dec 2026. Repo: JakobBruenker/bb6-cryptids, folder `nested/`. Session-by-session details are in `NOTES.md`; the
section numbers below (13f, 16o, ...) refer to it.

**Bottom line.** Not proved. Everything around the proof is kernel-checked in Lean. What's missing is one invariant: a
description of the reachable macro states that is closed under the macro rules. Every route to that invariant ends at
the same open lemma (section 4): *from blank, the machine never nests at an X front.* All evidence says the lemma is
true, but it depends jointly on the digit counter and on the tape the nest recursion wrote, and no finite or local
abstraction we tried captures that.

## 1. Kernel-checked in Lean (Lean 4.34, bbe `tools/lean`, `check_macro.sh`: ALL CHECKED)
| What | Where |
|---|---|
| Macro model `MT` (kinds C/PC/Aw/Dp/Yg/Xw/P/Q, block 1^r, digits encoded as 0 1^(3d+2), finite tape ahead) and `Sound` | MacroT.lean |
| Every macro rule is sound: C (in/le/carry/nest), PC/Aw walks, Dp/Xw/Yg, P/Q ends, windows | MacroT, MacroT2, MacroRunT (`rulesT_sound`, `mstep_sound`, `mrun_sound`) |
| Blank tape → first nest `sNest1` (43 + 1,211 steps) | InitT (`reach_nest1`) |
| Symbolic tapes (affine counts, opaque tails) and a sound symbolic matcher | SymCore (`smatch_sound`) |
| Symbolic rule specs (digit-spec and window-spec), 14 theorems | SymRules, SymRules2 (`dspecs_ok`) |
| Conditional theorem: any set of macro states that contains `sNest1` and is closed under `mstep` (each step ≥ 1 machine step) means the machine never halts | MacroInv (`not_halts_of_macro_inv`, `not_halts_of_cfg_inv`) |
| bbe, earlier: a halt needs a sweep that the proved sweep rules don't cover | Reduce (`halts_imp_uncovered`) |
| bbe, earlier: no halt in the first 4·10^14 steps (cell by cell) | RunLong (`no_halt_long`), Nested (`nested_run`) |

So a single object is missing: the invariant `I` for `not_halts_of_macro_inv`.

## 2. Proved on paper (not in Lean)
- **proc recursion** (`proof_proc.md`, 13a–13d). The inner counter's run to its next left-end event is solved exactly in
  one right-to-left pass: time, carry-out and final list. Lemmas O, R, U. Lemma Tail: trailing 1s are inert.
  Lemma Level gives partial runs.
- **All-odd outputs** (16p). A C step's output is all-odd iff its input is odd^m·0·1^n.
- **The phase rule** (16q). A nest needs r ≡ 0 (mod 6). r starts each level at 3, and only "flips" change it mod 6.
  A flip is a C step whose input is a single even digit b ≥ 2 followed by odd digits; it adds 3 to r.
- **Parity of proc times** (16u). T(S) mod 2 equals the number of digits that are processed with x2 = 0 while the
  suffix result is all 1s. Every other case adds an even amount. Checked against the exact proc on 5,000 lists, and
  `fpar.py` computes it in linear time.
- **Flip lists** (16w). A flip's output is 0^(2i+1)·1·U(F), where F is the flip's odd tail. Its proc time is 1,
  2^(i+1)−1 or 2^(i+2)·a(F)−1, so it is always odd.

## 3. Empirical (strong evidence, not proved)
- The proved sweep rules ran in C for 1.8·10^19 steps with no uncovered sweep. From blank there has been exactly one
  nested run so far (sweep 5,391); the next is ~10^800 sweeps away. Longest exact run: cycle 12, with a block
  [1]^T5(2702) (Python exact simulator, built on the paper proofs).
- The macro rule set had no gaps on real runs: 0 raw-TM fallbacks over 1.32M macro steps, and 24k macro steps were
  checked against the TM.
- Outside nests, the symbolic closure works: 881 symbolic states, 0 fails.
- Robustness:
  - 1,000 random macro configurations never halt in 5·10^6 steps;
  - 1,500 level starts on realistic tapes give 0 halts (16p);
  - 8,000 level starts give 132 r≡0 phases, with 0 X-front nests (16u).
- In all observed r≡0 phases, the fronts alternate X / W1·word and digits are never appended. The flip's odd proc time
  then forces the overflow onto an X step and the nest onto the following W step (16t–16v).

## 4. The open lemma
**Lemma N.** In every configuration reachable from blank, no C state at an X front has all-odd digits with r ≡ 0 (mod 6).

With Lemma N, the A1 route closes. The outside closure never sees a buried X, and the finite window tree checks
(closure/PROOF_OUTLINE_A1.md, verify_all 26/26) apply. The A1 tree check needs Lemma N because of the hole found in 16o:
its verdict ignores X tokens beyond the explored prefix.

What Lemma N really depends on:
- An X front lasts one C step. An X-front nest needs the counter's all-odd output (remaining proc time 1) to land at a
  front whose walk to the next C appends no zeros: (W2)* then a bare W1 then Yg facing '010' (16x).
- That is a joint property of the digits and the tape. Crafted tapes break every local version of it:
  - L* (no odd^m·0·1^n input at a W1·word front) fails on short tapes, though harmlessly with r ≡ 3 (16q);
  - starting r≡0 phases on grammar tapes gives X-front nests (16q);
  - flips at W_(3k+2) or X fronts can lead to X-front nests (16v);
  - even flips at plain W1 fronts do, with tapes like W1·W1 W2 H2 W1, which is legal in our "realistic" grammar
    (150 of ~19k targeted tapes, 16x).
- So any proof must describe which tapes the nest recursion can actually produce, together with the digits. Real runs
  can't show those deep tapes empirically (the next nest is ~10^800 sweeps away). Three crafted tapes even **halt**
  (an X token directly before the tape end, 16q).

## 5. Routes tried and why they failed
| Route | Result | Notes |
|---|---|---|
| Grammar × Φ, stack abstraction | spurious nests | 14a/b |
| W lemma (X-front C states have Φ odd) | false on crafted tapes (double exhaustion); its induction needs S2/G1 | 14r–14t, 16p |
| Head × tape product; coupled (head, tape) pairs | does not converge | 16i, 16j |
| Coarse token closures, nests anywhere | buried X gives ever new junk adjacencies | 16m–16o |
| n-gram closed languages k ≤ 12; FAR (DFAs ≤ 5 states, hand DFAs) | HALT reachable / no certificate | 16l, 16n |
| A1 route (digit-free outside + finite windows) | hole: windows ignore the buried X | 16o |
| L* + exhaustive short tapes | L* false; reduces to r mod 6 | 16p, 16q |
| Fuel race (13f margin ~1.55) | needs control of the churning left encoding; flips can happen mid-fuel | 13e, 13f, 16r |
| Parity of proc times | holds in W2 regions only; lemma (B) false on general tapes | 16s–16x |

## 6. If someone picks this up
1. The most promising open direction: a **joint tape language** generated by the nest recursion itself. Start from the
   fuel words(ks) that a nest writes in front of the old tape, and prove which adjacencies (W1·W1, W2·H_p, X·end, …)
   can sit near a flip front. Combine that with the flip-parity facts in section 2.
2. The race lemma (13f): inner overflow never lands exactly when the fuel runs out at an X front. It needs a bound on
   the left encoding, which wobbles from cycle to cycle.
3. Formalizing the paper results of section 2 in Lean is safe, useful work whichever route wins.

Rough odds of a full proof from the current state: ~2–3%.

## 7. Where things are
- Lean: `nested/lean2/` (copies; the live tree is in bbe `holdouts/<M>/lean`, checked by `check_macro.sh`).
- Paper proofs: `proof_proc.md`, `proof_T.md`, `proof_partial.md`; A1 outline: `closure/PROOF_OUTLINE_A1.md`.
- Search and experiment scripts: `closure/` (macro.py, full.py, A1 tree checks), `closure/hx/` (16p),
  `closure/ls/` (16q–16x: ex2/ex3/ex4 exhaustive searches, ph*/inv/trn phase logs, fpar.py, syn/mut/cx tests).
