# Non-halting of M1 = 1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD--- (bbchallenge 115779): the A1 argument

Draft of 2026-12-15 (overnight session). Computer-assisted. Status tags: **[P]** proved by hand or Lean, or an exhaustive check that is a proof as it stands;
**[C]** finite computer check plus an extension argument (affine certificates) that still needs a written lemma; **[W]** needs a careful write-up.
Run `closure/verify_all.py` to redo every finite check.

## 0. Macro model [P]
States C/PC/Aw/Dp/Yg/Xw/P/Q with raw block r, digit list ds, tape ahead T (macro.py; rules in Lean, 0 fallbacks on standard tapes).
Off the rule set, the "gaps" are resolved by raw TM simulation. Gaps never move left of their start (no digit cells are read).
Correction (session 15n): not every gap is local. Aw facing a half-word H_h with h ≡ 1 (mod 3) sweeps on through every following word of size ≡ 2 (mod 3)
and stops ≤ 6 cells into the first other word. H-absorption lemma [C, 1,800 tests; to be proved like the Aw rule]: Aw(ds, H_h·W_a·R) with a ≡ 2 gives the same
r and output tape as Aw(ds, H_h·R), with a digit block of length 2(a div 3)+1 inserted. All other gaps met read ≤ 10 cells past the first token.
Resolved [P] (hrule_proof.py): this family is two macro rules, proved by context-free segment walks:
(H) Aw(ds, H_{3m+1}·R) = Aw(ds+[1]+[0]^(2m−1), R) for m ≥ 1, and (H1) Aw(ds, H_1·W_{3k+2}·R) = Aw(ds+[2]+[0]^(2k), R). With them (macro2.py) every remaining gap
is a periodic walk across one half-word / word plus ≤ 3–4 cells of local behavior (max 43 TM steps in the closure sample).

From the blank tape, the run reaches C(3,[],"") and then follows the macro model. The first nest is at the 14th C state (C(18,1^6) → Yg(3,[0]^5)).
Everything before it is a finite simulation with no halt.

## 1. Halting needs a tiny list [W]
M1 halts iff a right-moving head meets `0011`. In the macro model that only happens through the halting family
Yg(r∈{6,12}, [0,1] or [0,1,1], R=0110…) (13m, chain3.py). That family needs a C state [0,1^m] (m≤2) with r ≡ 0 mod 6, then the b=0/Y=[] left-end rule
(→ 1^m, r+6), then a nest at an X-front with list 1^m (sessions 3, 13m, 15b).
So any halt passes through a C state whose list has ≤2 digits ("tiny") and is all-odd at a nest, preceded by a C state [0,1^m] whose drop to 1^m is a −1 step.
(The family was found by search and re-derived backward; the backward derivation still needs a clean write-up.)

## 2. Lemma A1 (drawdown ≤ 1) on S1-legal tape [P]
S1-legal = T has no `11` except a front X = 0010110(10)^j.
- C-step lengths: the b=0 branch gives ΔL = −1+2Σk, the b≠0 branch gives ΔL = 1+2i+2Σk, the left-end rules give ΔL ≥ −1 (b=0, Y=[]) or ≥ +2 (r≡3 wraps), and a nest resets.
- The word phase never removes digits. Q edits the last digit but also appends one. Gaps on S1-legal tape only append (gaps2.py: every S1-legal C front up to 22–24 cells,
  every gap leaves the old digits as a prefix, 0 halts).
- So ΔL = −1 needs b=0, all trailing odd digits = 1, and a zero-add word phase. Then the tail becomes [a+2]1^m, and the next cycle has ΔL ≥ +1.
⇒ Within a level (between nests), on S1-legal tape, L ≥ (running max) − 1.

## 3. Windows (computer check) [C]
A nest C(all odd, r≡0 mod 6) → Yg(3,[0]^(2j+1), X(h)·words(ks)·oldT) starts a level. Two kinds of window:
- F-front nest: oldT is S1-legal, so the new tape is S1-legal (front X only). Window = until L ≥ 4.
- X-front nest: oldT starts with X, which is now buried. Window = until the buried X is consumed AND L ≥ 4.
Tree check (a2tree5.py): start C(3,[0]^(2j+1), X(h)·t1·t2·…·FILL), DFS over the next tokens t_i ∈ {W1..W12, X0..X3, W2-run blocks R_k (k=3..10)},
expanding only while the run would read past the prefix (14-cell look-ahead margin). Each branch must end with: buried X consumed, L ≥ 4, tape ahead S1-legal.
- j∈{0,1}, h<10: every branch ends ok. 0 halts, 0 S1 violations, 0 depth caps.
- j∈{2,3}: every branch ok, and no C state inside any window is tiny.
- nestin.py: no nest ever happens inside a window ⇒ at most one buried X exists at any time (after a window the tape is S1-legal again).
Pump lemma [P]: C(Y+[m,0], W3·W2·R) → C(Y+[m+2,0], W3·R) for all Y, m (used as an acceleration for long W2 runs).
Sizes [C]: affine trajectory certificates (cert.py, certrun2/3.py, certj.py). For every leaf with big parameters (W n ≥ 8, X j ≥ 1, front h ≥ 3,
W2-run k ≥ 3, and j ≥ 3), the sizes p+3t (t=0..4) give the same verdict, and for t ≥ 1 the same rule sequence, with every count and value affine in t
with slope ≥ 0 (up to 3 parameters jointly). Since all rule guards are of the form "count ≥ c", "= c", "≡ a (mod 2, 3 or 6)", this extends to all t
(the lemma still needs writing down). Totals: 48,880 multi-parameter leaves plus the j axis, all pass.

## 3b. Outside-window regime is closed [C]
Key observation: word-phase rules and gaps read only T, never digits. So outside windows a sweep depends on the digits only through
the C-step branch (PC vs. nest), and the tape evolution is a function of T alone. A1 and the tiny-list bookkeeping are therefore not needed:
it is enough to show (i) the tape never leaves the closed front set outside windows, (ii) every nest opens a window, (iii) windows are safe.
- frontclose.py: a front = the first 4 runs of T (Z=0-runs, A=(10)-runs, O=1-runs). Continuations: 0–2 words of sizes 1–13 plus base W1, cap 16.
  Seeds: X_j·W2·W1, W_n·W2·W1, plus a frozen file of all window-end fronts (extra_seeds_fixed.pkl). Fixpoint at 210 fronts in 3 rounds, ~500k C→C transitions:
  0 halts, 0 digit-editing gaps, 0 non-S1 outputs, 0 exceptions. The only exits are X-front nests.
- fcwide.py: same closure over 2,161 digit tails (77M transitions): 0 new fronts. fcexact.py: with the exact tape end (a word, then blanks), all 538,020
  cases run to the next C with no truncation: 0 new fronts, 0 halts.
- fcperiod.py: word sizes ≥ 9 act exactly like their −3 shift (801,696 comparisons, 0 mismatches), so sizes ≤ 13 cover all sizes.
- fcexact3.py: 3 continuation words (sizes ≤13) and 4 words (sizes ≤8), 20M transitions: 0 new fronts, so deeper words don't change the closure.
- win2front.py: every one of the 91,436 window leaves is continued to its next C state, and its front is in the closed set (0 new fronts).
- a2tree6.py: windows started at a nest with half-word tokens H_p = 0(10)^p (p ≤ 12, after a W2) also all end ok, so nests at ANY front reachable in the closed set are covered.

## 3c. Affine-extension lemma (draft) [W]
Setting: a certificate gives, for t = 1..4, runs c_t(0) → c_t(1) → … → c_t(N) of the same length N, with the same skeleton
(macro kind, run kinds of the RLE of digits and T), and every integer field x_i(t) (r, digit values, digit-run lengths, T-run lengths)
of the form x_i(t) = x_i⁰ + s_i·t with s_i ≥ 0.
Claim: the same holds for every t ≥ 1, i.e. the rule sequence applies verbatim to the whole family, with the same verdict.
Proof sketch: each macro rule and each gap is applied by a guard that is a Boolean combination of
 (a) x = c or x ≥ c for a constant c ≤ c_max (word size n > 1, b = 0, Y = [], T empty, gap reads ≤ 10 cells right so a run ≥ 6 looks like any longer run),
 (b) x ≡ a (mod m) with m | 6 (n mod 3, h mod 3, digit parity, r mod 6),
 and its effect on the fields is affine (append k digits, add 1 or 2, shift a word by ±c, (b−2)/2, n div 3 for n in a fixed residue class).
 For (b): the residue of x(t) mod m is periodic in t with period dividing 6/gcd; identical guard outcomes at t = 1..4 force s ≡ 0 (mod m) whenever
 the guard is used (period ≤ 3 cases are seen twice; for m = 6 with s ≡ ±1 the four values hit four residues, which the skeleton would expose).
 For (a): an equality guard true at two t forces s = 0. A threshold guard needs x(1) ≥ c_max when s > 0; this is checked separately
 (minpos check: smallest t=1 value of a growing field over all certificates).
 Then induction on the step index: the same rule fires for all t and maps affine fields to affine fields.
Strict check (cert.py with STRICT=1, certrun2s/3s.py): grids t=0..5, affine lines on t=2..5 for every fixed value 0..5 of the other axes
(t=0,1 instances are simulated directly). Every growing field must clear the guards: r slope ≡ 0 mod 6 and r ≥ 9; digit-value slopes even;
growing list length needs len ≥ 4, growing pre needs |pre| ≥ 3, the last run of pre and the last run of the list need count ≥ 2 if growing;
T word/A-run sizes slope ≡ 0 mod 3 and size ≥ 6 (gap look-ahead is ≤ 10 cells = 5 A's); 0/1 runs ≥ 6; W2-run multiplicity ≥ 2.
Results: everything passes: 47,281 one/two-axis leaves, 1,599 three-axis leaves, the j axis. (On lines t=1..4 the X axis fails only because X_4 has an A-run of 4 < 6, hence t=2..5.)
Where the thresholds come from (read off macro.py + macro2.py; gaps per §0):
- r: the only r-guards are r = 3, r ≥ 6 with r ≡ 0 (mod 6), r ≥ 9 with r ≡ 3 (mod 6). So s ≡ 0 (mod 6) and r(t*) ≥ 9 make every r-guard constant.
- digits: the C rule reads the parity of every digit (odds_split), pre[−1] = b (b = 0 or b ≥ 2 even, used affinely as (b−2)/2), pre[−2] = a (used as a+1),
  whether |pre| ≥ 1 and |pre[:−1]| ≥ 1; Q reads ds[−1] (used as +1); the window acceptance reads len(ds) ≥ 4. The trailing odd values enter stepD affinely, and a run
  of c equal odd digits gives c repetitions of one block (affine in c). Hence: even slopes for digit values, b ≥ 2 if growing; |pre| ≥ 3 and last-run count ≥ 2 if growing;
  len ≥ 4 if growing. Gaps read no digit cells (they never move left of their start).
- tape: macro guards read word sizes only through n mod 3, n > 1, h mod 3, h ≥ 4 for (H), h = 1 for (H1), and fixed prefixes of ≤ 7 cells at a token boundary
  ('0001', '00101'+1, '0010110', '001', '01', '0010'), plus "rest of T empty". Remaining gaps (macro2) are periodic walks across one token plus ≤ 4 cells
  (§0). So a growing run is safe once its slope is ≡ 0 (mod 3) and it has ≥ 6 pairs (12 cells > 7-cell prefixes and > 4-cell gap tails), and a growing run can't be empty.
- W2-run multiplicity: only the pump lemma reads it (≥ 1); we require ≥ 2.
These are exactly the STRICT conditions, so the affine-extension lemma follows by induction on the rule index.

## 3d. Lemma F1 (tape structure) [W, nearly P]
Every macro rule (macro.py + (H),(H1)) changes T only by (i) deleting a prefix of T that is a whole first token (Aw/PC absorbing a word or a half-word),
(ii) rewriting cells inside the first two tokens (Xw: '1'→'001'; Dp: first cell → '0010'; Yg: first 2–3 cells → W-start or X; the Aw '01…' special cases),
(iii) prepending words (the r ≡ 0 mod 6 nest prepends W_{3k+2} for each trailing odd digit), or (iv) T := '0010' / '' at the right end (P, Q).
Every remaining gap (macro2) changes only the first token plus ≤ 4 cells (gaploc6.py). Hence by induction from the blank tape, at every C state
T = (front: ≤ 2 tokens, as tracked by the closed front set) · (interior: tokens that were once inside a front) · final W1 · blanks.
The closed set's fronts (210) have run patterns Z A Z A (words / half-words) or Z A O A (a front X); an O run never occurs past the first token,
so the interior has no X except one that was a front X at a nest (the buried X, ≤ 1 at a time by nestin). The interior is therefore words, the G-style
half-words after a W2 (a2tree6 tokens), and ≤ 1 buried X — exactly the token alphabet used by the window trees and the front closure.
Checked table: f1table.py (60,000 random states, 0 violations; max 2 leading tokens touched). To do for [P]: note that the token boundaries the rules rely on are the run boundaries used by front_of.

## 4. Assembling
1. Initial segment: blank → C(3,[],"") → … → first nest at the 14th C. Finite simulation, no halt, lands in the closed front set.
2. Outside windows: the front stays in the closed set (§3b), so no halt, no digit-editing gap, tape S1-legal.
3. Every nest opens a window (§3), which is fully concrete from (j, h, tokens), with start list [0]^(2j+1). Windows never halt, contain no nest,
   and end on a closed front (win2front).
4. Big sizes are covered by affine trajectory certificates (§3).
Induction over C states gives **no halt**. (§1 and §2 stay as an independent cross-check: the traced halting chain needs a `11` off the front, i.e. non-S1 tape,
which step 2 rules out.)

## 5. Caveats / to do before this is a submission-grade proof
1. §1 backward derivation: write it out rule by rule, ideally in Lean on top of the existing macro rules.
2. Affine-extension lemma for the certificates (list the guard types of every macro rule and gap, show they're preserved along affine families).
3. Gap locality + the gap check: show every gap window that can occur on S1-legal tape is covered by the ≤24-cell front enumeration (or redo it as a window enumeration).
4. Front closure: sizes are now covered by fcperiod (needs the lemma written from the rule guards). Still to write: why 2 continuation words suffice
   (a sweep stops at the first word with n ≢ 2 mod 3 and reads ≤ 10 cells past it; absorbed ≡2 words leave the rest of T untouched).
5. FILL convention: checked (fillcheck.py): window verdicts and trajectories up to the final state don't depend on the continuation (6 legal continuations,
   all 91k leaves). Window-end fronts for arbitrary legal continuations are word-pair fronts, all in the closed set. F1 is drafted in §3d.
6. Independent re-implementation: partly done (rawcross.py / rawcross2.py re-run every window leaf and every closure transition on a separate ~15-line raw TM
   simulator; all match exactly). The affine certificates and periodicity still run on the macro code.
