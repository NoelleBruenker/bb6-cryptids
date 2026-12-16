# H115779 runs forever

The machine `1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---` never halts from a blank tape. The final theorem in [Nonhalt.lean](lean2/Nonhalt.lean) is

```lean
theorem H115779.nonhalting : ¬ H115779.HaltsFromBlank
```

[Machine.lean](lean2/Machine.lean) fixes the 12 transitions. `HaltsFromBlank` means that after some finite number of ordinary steps from state A on the all-zero tape, the next transition is undefined. The sole undefined transition is F reading 1. The second theorem, `H115779.runs_forever`, says directly that a configuration exists after every natural number of steps from the all-zero tape, and that in state F the scanned cell is always zero.

**The idea.** Read the block boundaries on the left as two interleaved binary numbers. With a change of coordinates, every ordinary pair of sweeps subtracts one from a countdown. This gives a way to compare a nested run with the precise fuel its parent wrote. The first child has even internal runs of ones. If it calls a second child, that child has an exactly computable surplus and must return. A bound on the countdown survives both returns, so this argument can start again at the next outer nest.

This resolves the machine directly. The proof uses the existing checked sweep rules, the run to the first nest, and the general configuration invariant theorem. It does not assume Lemma N, a search-depth cutoff, a probabilistic estimate, or a conjecture about the later digits.

## Reproduce the check

I used Lean 4.36.0, Git, Python 3.9 or newer, and [busy-beaver-explorer at e76b68e3](https://github.com/fractal-geometry-explorer/busy-beaver-explorer/tree/e76b68e3a8096842e48e30a2c7fef29f413a4d05/tools/lean). No Mathlib is needed.

From the root of `bb6-cryptids`, the following commands prepare the pinned library in a fresh checkout. Skip them if it is already present. An existing clone can be selected with the `BBE` environment variable.

```sh
git clone --filter=blob:none --sparse https://github.com/fractal-geometry-explorer/busy-beaver-explorer.git nested/build/bbe
git -C nested/build/bbe sparse-checkout set tools/lean
git -C nested/build/bbe checkout --detach e76b68e3a8096842e48e30a2c7fef29f413a4d05
```

Run the following command with `lean` on PATH, or set `LEAN` to the Lean executable. The checker also looks for the standard Elan installation of 4.36.0. On Windows, `python3.exe` works.

```sh
python3 nested/lean2/check.py --clean --audit
```

[check.py](lean2/check.py) compares the machine and TM source files to the pinned Git blobs, follows the Lean imports, and builds the modules under `nested/build/lean`. The two axiom reports should both list only `propext`, `Classical.choice`, and `Quot.sound`. The target theorems have no `sorryAx`, extra axioms, or compiler-trusted evaluation.

* `--clean` rebuilds every dependency. Without it, unchanged dependencies are reused.
* `--audit` exports the two theorems and their dependencies to `nonhalt.ndjson`. It replays the export with `leanchecker` and runs the independent Nanoda and Lean4Lean checkers. Nanoda rejects any axiom outside the three listed above. Omit this flag to use Lean alone.
* `python3 nested/lean2/check.py --standalone` generates and checks `nested/build/H115779.lean`. It combines the proof with the exact source of `TM.Basic` and `TM.Fin` from the pinned library, removing the import lines. After generation, the file can travel on its own. Run `lean H115779.lean` anywhere with Lean 4.36.0. The optional `--audit` flag works here too.
* For the original Bash workflow, copy `nested/lean2/*.lean` **and the updated** [check_macro.sh](lean2/check_macro.sh) into the pinned clone's `holdouts/1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---/lean/` directory, then run `bash check_macro.sh` there. This also checks earlier experiments outside the final proof's dependency graph.

## 1. The configurations that recur

Use the digit convention of [Sweep.lean](lean2/Sweep.lean). A counter consists of an initial block of $3(d_0+1)$ ones followed by digits $d_1,\ldots,d_s$. A digit $d$ stands for $0\,1^{3d+2}$. The C configuration has the head in D scanning a zero to the right of that counter. A tape suffix follows the scanned zero.

Two kinds of words on the right matter, written in reading order.

$$
A_k=00(10)^{3k+1},\qquad B_k=00(10)^{3k+2}.
$$

$B_k$ is a fuel word, $A_k$ is a parked word, and $A_0$ followed by blanks is the ordinary end marker. The gate is the existing Yg phase with the first `001` of the next word already consumed. In particular, its tape contains only the suffix after those three cells. This detail makes nesting work with an arbitrary untouched continuation.

A frame consists of an initial gap $j$, a list of blocks $B$, and a trailing count $r$. A block $(n,k)$ encodes **$n$ fuel indices equal to zero and one index equal to $k+1$**. After all blocks come $r$ more zero indices. If this list of indices is $s$, the frame starts at the gate with initial block $111$, then $2j+1$ zero digits, facing the fuel words for $s$ followed by the continuation. At an outer frame the continuation is the ordinary end marker.

It helps to store the same data in binary. Write $b(j,B)$ for the integer whose bits are

$$
1\,0^j\ \prod_{(n,k)\in B} 1^{n+1}0^{k+1}
$$

in list order, where the product denotes concatenation. Append $r+1$ ones to get the full frame word. This is equivalent to starting with a 1 and then appending $0^i1$ for each entry of $j::s$. The proofs of the equivalence and unique decoding are in [Packing.lean](lean2/Packing.lean) and [Blocks.lean](lean2/Blocks.lean).

The **scale** $H$ is the place value of the leading bit of $b(j,B)$.

$$
H=2^{j+\sum_{(n,k)\in B}(n+k+2)}.
$$

The first outer frame is $(2,[],6)$. [InitT.lean](lean2/InitT.lean) reaches its raw configuration in exactly $43+1211=1254$ transitions from blank. [Outer.lean](lean2/Outer.lean) identifies that configuration with `Frame.first.pos`.

## 2. Two binary tracks turn pairs of sweeps into a countdown

Measure the counter in triples of cells. Its pieces have lengths $d_i+1$. Mark their boundaries, including the leftmost endpoint. Ignore the mark at distance zero from the right edge. Read the marks at distances $1,3,5,\ldots$ as the bits of $a$ and those at $2,4,6,\ldots$ as the bits of $b$, least significant bit first in each case. Define

$$
p=b\mathbin{\mathrm{xor}}\lfloor a/2\rfloor.
$$

For example, appending digit 0 takes $(a,b)$ to $(2b+1,a)$, appending digit 1 takes it to $(2a,2b+1)$, and adding two to the last digit doubles both tracks. These are exact identities on the representation in [Tracks.lean](lean2/Tracks.lean).

For a nonempty prefix $l$ define two counter forms. Here each symbol after $l$ denotes a whole **digit**.

* $X(l,t)$ is $l$ followed by a zero and $t$ ones.
* $W(l,t)$ is $l$ with its last digit increased by two, followed by $t$ ones.

One sweep core takes $X(l,t)$ to $W(l,t)$. When $a(l)>0$, the next core takes $W(l,t)$ to $X(l',t+1)$. When $a(l)=0$, the raw block has length divisible by six and all following digits are odd. This is the nesting case. [Paired.lean](lean2/Paired.lean) proves the core transitions on arbitrary right tapes. [Countdown.lean](lean2/Countdown.lean) proves that $(a,p)$ on the prefix changes according to this table.

| Condition | New $a$ | New $p$ |
|---|---:|---:|
| $a>0$ and neither carry applies | $a-1$ | $p$ |
| $a$ is a power of two and $2p+2\le a$ | $2a-1$ | $p+a$ |
| $a$ is a power of two and $\lfloor a/2\rfloor\le p<a$ | $4a-1$ | $p-\lfloor a/2\rfloor$ |

To count pairs, include the coming carries in the coordinates. The relation `Flat a p c v` has three cases, with $h$ a power of two.

| Conditions | Effective countdown $c$ | Effective code $v$ |
|---|---:|---:|
| $a<2h$ and $h\le p$ | $a$ | $p$ |
| $h\le a<2h$ and $2p+2\le h$ | $a+h$ | $p+h$ |
| $2h\le a<4h$ and $h\le p<2h$ | $a+10h$ | $p+3h$ |

The key facts in [Flat.lean](lean2/Flat.lean) are that a positive $c$ permits the pair, a pair changes $(c,v)$ to $(c-1,v)$, and $c=0$ forces $a=0$ and $p=v$. The relation also survives doubling with matching low bits. That last property lets the rightward walk append new digits between pairs.

## 3. Reading a frame and testing the invariant

At gap $j>0$, start with

$$
c=3\cdot 2^j-1,\qquad v=2^j.
$$

At the gate, the first sweep on $B_k$ leaves $W$ facing $A_k$. A positive countdown permits the second sweep and appends $2k$ zeros. In particular $B_0$ simply takes one pair. If $c=0$ the machine nests instead, leaving $A_k$ and the remaining fuel untouched. Only words strictly before the parked word contribute to the countdown and code.

Combining [Digits.lean](lean2/Digits.lean), [Route.lean](lean2/Route.lean) and [Blocks.lean](lean2/Blocks.lean), a complete block $(n,k)$ can be processed exactly when $n<c$. Its action is

$$
\begin{aligned}
e &= (c-n)\bmod 2,\\
c' &= (c-n)2^{n+k+2}-1,\\
v' &= ((2v+e+1)2^{n+1}-1)2^k.
\end{aligned}
$$

The last line appends the single bit $e$, then $n+1$ ones, then $k$ zeros. The Lean relation `Traverse` iterates the rule over completed blocks. At their end, $H\le v<2H$ and $c+1\le 3H$. Both follow by induction on the blocks in [Width.lean](lean2/Width.lean).

The invariant [Frame.Safe](lean2/Safe.lean) is

$$
j>0,\qquad r>0,\qquad
\text{every completed traversal of }B\text{ satisfies }c<r+2H.
$$

It imposes no extra test on an incomplete traversal. Even a frame that finishes all its blocks can nest in its trailing zeros when $c<r$. This flexibility avoids having to bound the lengths of later runs of ones.

For $(2,[],6)$ the test is $11<6+2\cdot4$. Every safe frame reaches another safe frame in at least one machine transition. The rest of the proof establishes this claim.

A useful shorthand is `SafeCode v r`. It means that $2v=b(j,B)$ for some $j>0,B$ satisfying the budget inequality with trailing count $r$. At the ordinary end, an $X(l,t)$ or $W(l,t)$ with effective pair $(c,v)$ reaches the frame encoded by $v$ followed by a zero and $c+t+1$ ones. Thus `SafeCode v (c+t)` and $c+t>0$ suffice. In particular, for a power of two $K$, the bounds

$$
K\le v<3K/2,\qquad r\ge 2K
$$

imply `SafeCode v r`. The leading two bits give a positive gap, the scale of $2v$ is $2K$, and the countdown bound is $c+1\le 6K$.

## 4. No internal call

Suppose the traversal completes and $r\le c$. The machine arrives at the end marker with $a=c-r<2H$ and $p=v$. Indeed, this bound rules out both deferred-carry cases of `Flat`, as proved by `paid_coords`. There is at least one trailing one in the counter at the final sweep because $r>0$.

Set $x=p\mathbin{\mathrm{xor}}\lfloor a/2\rfloor$ and $M=H2^r$. The Q sweep makes the prefix of a new $X$ counter with coordinates

$$
a_Q=(4x+2)2^r-2,\qquad
p_Q=(2(a\mathbin{\mathrm{xor}}x)+1)2^r-1.
$$

Since $H\le x<2H$, we have $4M\le a_Q<8M$ and $p_Q<4M$. If $p_Q<2M$, the short carry gives effective coordinates $(a_Q+4M,p_Q+4M)$. Otherwise the long carry gives $(a_Q+20M,p_Q+6M)$. The range test of Section 3 applies with $K=4M$ or $8M$, respectively. [Direct.lean](lean2/Direct.lean) proves this case.

For a concrete example, the first frame gives $a=5,p=4,x=6,M=256$. The Q coordinates are $(1662,447)$, so the effective coordinates are $(2686,1471)$. The next frame is $(1,[(1,0),(5,0)],2686)$ since $2\cdot1471$ is binary `101101111110`.

## 5. Why the descent ends

[Descent.lean](lean2/Descent.lean) splits the fuel at the first call, if any. If the preceding complete blocks have given countdown $c$ and code $v$, the call occurs after exactly $c$ additional zero indices, on a word $B_k$. That word becomes $A_k$. The child has binary word

$$
\operatorname{bin}(v)\,0\,1^{c+1}.
$$

Thus it has trailing count $c$ and a header with value $2v$. The following three facts are the core of [Cascade.lean](lean2/Cascade.lean).

**Parity.** The initial countdown is odd and every complete block gives an odd countdown. The inserted bit $e$ therefore has the parity of $n+1$. When $e=0$, the run of $n+1$ ones is even. When $e=1$, the extra bit makes it even. If two runs merge, their sum remains even. So every internal run of ones in the child has even length. Its initial gap is positive.

**No exact exhaustion at the park.** Compare the child's countdown after its internal blocks with the parent's countdown at the cut. For an empty processed prefix, the child's initial gap is $j+1$, so its countdown is strictly larger. If a new block emits $e=0$, it copies the same block into the child and applies the same strictly increasing function to both countdowns. If it emits $e=1$, the parent's new countdown plus one is

$$
(c-n)2^{n+k+2}
$$

with $c-n$ odd. The child's last run now has strictly more than $n+1$ ones, even if it merged with the preceding run. Its following gap is still $k+1$. Consequently the child's countdown plus one, if it completes the blocks, is divisible by $2^{n+k+3}$. They cannot agree. This induction proves `Apart`.

It follows that a returning child has a **positive even** residual countdown $C$. If the child calls again in its trailing zeros, both its countdown before those zeros and its trailing count are odd. Their positive difference is at least two, so at least one full word is left between the two parked words. If it calls in an earlier block, the positive trailing count already supplies such a word.

**The grandchild must return.** All the child's processed blocks now emit $e=0$. The grandchild copies those blocks unchanged with the initial gap increased by one. If the scale of that processed prefix is $H_1$, the extra gap increases the starting countdown by $3\cdot2^j$ and every common block multiplies the difference by its scale factor. The final difference is exactly $3H_1$, as proved by `Traverse.shift`. The larger countdown can process the whole prefix. After the trailing zeros, the grandchild has

$$
C=3H_1,\qquad h=2H_1,\qquad 2C=3h,
$$

where $h$ is its own scale. This is the last internal call in the round.

## 6. The budget survives the return

Take the deepest returning frame. Write $h$ for its scale, $r$ for its trailing count, $v$ for its effective code, and $C>0$ for its even residual countdown. Its countdown before the trailing zeros was $C+r$. Its internal runs are even, so its blocks with one extra leading zero have value $2v$ and yield countdown $C+r+3h$.

Here is the arithmetic used for an arbitrarily long return. Suppose the next code has the form

$$
q=((2v+1)2^T-1)2^L,\qquad T\ge r+1,\qquad L\ge0.
$$

The binary header $2q$ copies those blocks with the extra leading zero and adds the block $(T-1,L)$. Set $F=2^{T+L+1}$. Its scale is $2hF$. If the added block completes, the new countdown $z$ satisfies

$$
z+1=(C+r+3h-(T-1))F\le (C+3h)F.
$$

For any trailing count $R\ge(C-1)F$, this gives $z<R+4hF$, which is precisely the required budget. The term $r$ cancels because the new run contains at least $r+1$ ones. This is `Supply.extend` in [Reserve.lean](lean2/Reserve.lean).

### How the tape produces that form

The machine returns through $A_k$, then across the unread fuel, up to the next parked word. The end marker counts as a parked word here. [Pump.lean](lean2/Pump.lean) and [Landing.lean](lean2/Landing.lean) handle every possibility.

* At a positive park $A_{k+1}$, the live counter takes a pair of sweeps, appends $2k+1$ zero digits and enlarges the next word by one copy of `10`.
* At $A_0 B_i$, the half-word rule uses $B_i$, adds a one and $2i$ zeros to the W counter, and enlarges the following word. The case $i=0$ has its own next sweep.
* Each enlarged $B_i$ now has $3i+3$ copies of `10`. With a counter ending in zero, the sweep removes that zero, adds two to the preceding digit, appends $2i+1$ zeros and enlarges the next word. An enlarged $A_g$ is just $B_g$.
* Two adjacent $A_0$ words at the tape end use the separate lemma `two_adjacent`. The half-word rule leaves **four** copies of `10` there, which the final walk consumes.

To track these operations on a prefix $U$, use $b(U)$ and $a(U)\mathbin{\mathrm{xor}}b(U)$. [Mixed.lean](lean2/Mixed.lean) relates them to effective values $b_*,q$ by applying `Flat` to $b(U)$ and the high bits of the exclusive-or, with the low bit recorded separately. Increasing the last digit by two maps $(b_*,q)$ to $(2b_*,2q)$. Appending two zeros maps it to $(2b_*+1,2q)$. The low bits added to $b_*$ can vary freely.

[Stock.lean](lean2/Stock.lean) proves that the return produces the code $q$ above together with

$$
(C-1)2^{T+L}\le b_* < (C+1)2^{T+L}.
$$

At the ordinary end, increasing the last digit by one gives effective countdown $2b_*$ with code $q$. Appending a zero gives $2b_*+1$ with the same code. Either value meets the bound on $R$ above. This finishes the one-call case.

### The two-call case

The extra parked word leaves a final walk over arbitrary remaining fuel. The grandchild identity $2C=3h$ supplies the missing bound. Put $M=h2^{T+L}$. Then $M\le b_*<2M$ and $2M\le q<4M$. The carry in `Mixed` has been paid. From the leading bits of the two tracks, $2M\le a(U)<4M$ and $p(U)<M$. A short carry now gives a safe outer code whenever the walk leaves a W counter followed only by ones.

If the walk appends zero digits, they come in pairs. The first pair changes W into X. Once in X with odd effective countdown $c$, any number $t$ of ones followed by $2(k+1)$ zeros gives

$$
c'=(c+1)2^{t+k+1}-1,\qquad
v'=((2v+1)2^t-1)2^k.
$$

This preserves the budget by the same block formula, including $t=0$ where a gap simply grows. Appending a one increases the trailing count, which can only relax the budget. The case that starts in X uses the copied blocks directly. [Suffix.lean](lean2/Suffix.lean) proves closure under this entire walk.

## 7. From one round to the whole run

[Nonhalt.lean](lean2/Nonhalt.lean) combines the three paths in `Frame.recur`. Its conclusion contains a witness for an actual **positive** number of ordinary transitions to a new safe frame. [Safe.lean](lean2/Safe.lean) applies [not_halts_of_cfg_inv](lean2/MacroInv.lean) to the raw configurations represented by safe frames. Iteration gives runs of arbitrarily large length from blank. Determinism then rules out a halt at any finite time.
