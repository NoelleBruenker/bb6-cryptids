# Proof of W: no wrap at an X-front (M1 = 1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---)

W is the only route to the halting family: a halt needs Yg(r=0 mod 6, [0,1,..,1], R=011..),
and that needs a wrap (all digits odd) at a C state whose T starts with X = 0010110(10)^3k.

## Lemma P (parity of Phi), proved

Phi(S) is odd  <=>  the last digit of S that is not 1 is a 0.
(all-1 lists, including [], have Phi = 0.)

Proof. Sub-lemma: Phi_Z(P) is odd and Phi_W(P) is even for every prefix P. Induction on |P| using
the automaton rows (proof_T.md):
  Z, odd x=2k+1 : 2^(k+1) Phi_Z + 1 - 2^(k+1)   odd
  Z, even x=2k  : 2^k Phi_W + 1                 odd   (Phi_W even)
  W, odd x      : 2^(k+1) Phi_W + 2             even
  W, x=0        : 2 Phi_Z                       even
  W, even x>=2  : 2^(k+1) Phi_Z + 2 - 2^(k+1)   even
  bases Z=1 (odd), W=2 (even).
Main: the trailing 1s are identity in state E. The first non-1 digit x (from the right) gives
  x=0      -> Phi = Phi_Z(prefix)              odd
  x=2k>=2  -> Phi = 2^(k-1) Phi_W(prefix)     even
  x=2k+1>=3 -> Phi = 2^k (Phi_Z(prefix) - 1)  even.  QED
Numerically: 0 bad in 20k random lists (both directions).

Corollary: Phi(S ++ A) parity depends only on A when A is not all 1s; Phi(S 0^(2k)) is odd for k>=1.

So W  <=>  "at every X-front C state the digits end in 0 1^t".

## Lemma L5 (core = one pure sweep), proved in proof_T.md
For a C state that is not all-odd, the core sweep gives PC digits with Phi(PC) = Phi(C) - 1.
(Checked again: 558,256 / 558,256.)

## Lemma Y (what a Y turnaround leaves), by inspection of the macro rules
Every route into Yg appends at least one 0 to the digits, except one:
  - nest:          digits [0]^(2j+1)                              ends in 0
  - word n=3q+1>=4 followed by 001: S ++ 0^(2q)                   ends in 0
  - half_1:        S ++ [0] ++ 0^(2q)                             ends in 0
  - BARE route:    walker faces `0010 001` (an F_0 word then a word starting 001):
                   digits = S unchanged (S = PC digits, or ds++[1] for Aw).
Yg -> C changes no digits. Hence only the bare route can create an X-front with Phi even.
(Data: 5,518 Y turnarounds, all leave tail 0 1^t; the bare route is always from PC, never Aw.)

## Structural facts (checked, proof = part of the T-grammar closure)
S1. X occurs in T only at index 0, and only in the C state written by Yg; the next core
    leaves T alone, and PC facing X goes deterministically to Xw, which rewrites the front to
    F_k = 00(10)^(3k+1).  (X at index >= 1: 0 of ~2.2M states. Every Xw: preceded by C(X-front) -> PC, 13,524/13,524.)
S2. The walker faces `0010001` only as PC right after a C whose T came from Xw
    (13,082/13,082; never Aw, never after Dp/Yg/P).

## S1, proved (joint induction with W)
Invariant I: T never contains `11`, except that a C or PC state may have T = X T' (X at index 0,
T' with no `11`); such a C state is always the image of Yg's `010` case.
Every macro rule writes new T = p ++ (suffix of old T starting at index >= 1), so only junctions matter:
  P->C 0010;  Dp->C 0010|T[1:];  Yg->C 001010|T[2:]  or  X|T[3:];  half_1 0|..;  Q->P empty;
  C->PC unchanged; walks: pure suffixes.  Each p ends in 0, so no new `11` at a junction.
  Xw: the walker faced 00101|1, i.e. `11` at index 4: by I only possible at a front X of a PC,
      so Xw always comes from C(X-front)->PC, and Xw->C writes 001|0(10)^3k.. = F_k (no `11`).
  Nest: Yg T = suffix of 0 modR(ks,T); Wm words have no `11`; T has none unless C is an X-front,
      and a nest at an X-front is exactly what W excludes (same induction).
Hence X lives only at index 0, right after a Y turnaround, and is consumed by the next sweep.
(Numerics agree: 0 violations in ~2.2M states.)

## S2 status
`0010001` (an n=1 word followed by a full word) does occur deeper in T: e.g. tokens
X W2 W2 W2 W2 W2 W1 W5 W1 at C. The walker never gets there because the front of T is F_0
(each Y/X cycle eats one W2 from the front), so it stops at the front. Proving S2 means showing
the walker never crosses into such a spot as Aw: that needs the token grammar of T (per nest level),
which is the closure step.

## S2 reduced to two tape-grammar facts (session 13t)
Token shapes of T at C states (gram.py, 215 shapes): front is X, W1 (=F_0), or W_n; behind it
sits a body of W2/W5/W8/W1/W4/... words and the base W1 (the original 0010). Key observation: the
walker almost never passes the front word. It only crosses a front W_{3q+2}, and then:
 G1. every Aw state faces blank or a half-word 0(10)^h, never a full word  (540/540)
 G2. every Dp state's T is blank or starts 010  (345,838/345,838)
Then S2 follows: the bare route needs a walker facing W1 + full word. By G1 it is not an Aw, so it
is PC at the front of a C. C states are made by P (0010 + blank: not bare), Yg (001010.. or X..:
not bare), Dp (0010 + T[1:], and by G2 T[1:] is blank or starts 10: not bare), or Xw. So it is
post-Xw, as S2 says.
G1/G2 are the next things to prove (tape grammar). The Aw-before-half-word states are also exactly
where the macro model falls back to raw TM steps (FB counter: 106 fallbacks), so those need macro
rules too.

## Tape grammar, session 13v
Facts proved by reading the rules:
 F1. Every rule only touches the first two tokens of T (front t0, second t1) or prepends (nest).
     So a word deeper than position 1 never changes size; it only moves up as the front is eaten.
 F2. C-state fronts by producer:
       Xw   -> W_{j+1} (from X_j)          P  -> W1 END
       Dp   -> W_{m+1} t2.. (t1 was W_m)    Yg -> X_{m-2} t2.. (t1 = W_m, m>=2)  or  W2 H_p t3.. / W2 END (m=1)
       nest -> X_{0|c0} (W_{2|c2})^* old-T
 F3. Wraps (Phi = 0 at C) can only happen at fronts made by Xw or P, or by a bare Y (no zeros added):
     Dp always appends a final 0, Y with n>=4 appends zeros, nest gives [0]^(2j+1): all Phi odd (Lemma P).
     Bare-Y fronts are post-Xw with Phi odd (W argument), so wraps are only at F-fronts W_{3k+1}.
 F4. Hence interior words come only from nests: prepended W_{3k+2} words and the buried F-front,
     so interior tokens are in {W1,W2,Wc1,Wc2} and never size = 0 mod 3; H only right behind a front W2.
     Conjectured interior grammar I = ((W2|Wc2)^* (W1|Wc1))^* END  (one block per nest level).
 F5. S2 needs only G1 now (W0 tokens don't exist, so a Dp can't make a W1 front).
 G1 reduces, via F2/F4, to one case: a size-0 front followed by W_{=1 mod 3} then a full word must not occur
     (Dp would turn it into a crossable front facing a full word). Data: that 2nd token is always the base W1
     followed by END (128/128). Size-0 fronts come from Xw on X_{=2} (Y on a Wc1 second token) and from
     debris, so this is a statement about when a Y hits a Wc1 that is the last block of its nest level.
 Open: that case, plus the Aw-before-half-word debris (raw fallbacks).

## Induction (W)
Claim: every X-front C state has Phi odd.
Take an X-front C with Phi odd (IH). Not all-odd (Phi != 0), so the core gives PC with Phi even
(L5); PC faces X, goes to Xw (S1), and the next C has an F_k-front and the same digits: Phi even.
Now the only way to reach an X-front with Phi even is the bare route (Lemma Y + Lemma P), which by S2
starts at exactly such a post-Xw C with front F_0 followed by 001. Two cases:
  - Phi even and != 0: core gives PC with Phi odd (L5) -> digits end in 0 1^t (Lemma P) -> the
    Y turnaround leaves Phi odd.
  - Phi = 0 (the wrap at an F-front): the left end gives PC digits 0^(2j+2)[1]0^(2k)..[1] or
    0^(2j+3)..., or a nest [0]^(2j+1): all end in 0 1^t, so again Phi odd.
Base case: the first X-front of any run is made by a Y turnaround whose digits were made from a
P start; same argument (only the bare route is dangerous, S2 makes it post-Xw).  QED modulo S1, S2.

So: W (hence non-halting along this route) is proved except for the two structural facts on T,
which are statements about which words can sit next to which in the passed region; they are the
same kind of fact the closure step has to prove anyway (T stays in a regular grammar).
