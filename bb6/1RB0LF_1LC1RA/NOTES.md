# 1RB0LF_1LC1RA_0RE0RD_---1LE_1LF1RC_1LC1LA: rule check + probvious estimate

## Rule verification
The wiki gives the C(a,b) rules, with C(a,b) = 0^inf E> 10^a 1^b 0^inf and start C(0,3).
- `verify.py`: starts the raw TM from C(a,b) for every a<40 and every b < 4a+12, 3560 cases, and runs it to the next C config. 0 mismatches.
- `sim.py`: runs the raw TM from a blank tape for 3e7 steps. All 80 C-configs it reaches follow the rules.
- One small caveat: C(a,1) -> C(2,2a+2) really goes through C(0,2a+4). That is the same rule applied twice, so it is harmless.

## Structure
- From the residue rules, v = 6a+2k+2 or 6a+2k+6 is always even, so b' is in {1,3}. So the residue phase can never halt.
- Halting (b=2) can only happen at the end of a doubling chain. A chain starts with C(a,1) -> C(2, 2A+2), so it starts with an even b. The chain subtracts even amounts, so b stays even. It ends with b_end, an even number in [2, 2a_end+2]. The machine halts iff b_end = 2.
- Heuristic model: the chance of halting at a chain end is about 1/(a_end+1). Here a_end is between roughly A/2 and A, where A is the value of a at the reset.

## Measurements
- Map simulation (`drift.py`): ran 3e7 map steps with 8842 resets and reached log2 A ≈ 6809. There was no halt.
- log2 A increases by an average of +0.77 bits per reset, with sd ≈ 0.83. This held steady over all four quarters of the run.
- The lowest log2 A seen after reset 50 was 38.9, so there were no big drops.
- Expected number of halts over all chain ends seen so far: Σ 1/(a+1) ≈ 0.64. Almost all of that comes from the first few chains, where a is tiny.
- Deciles of b_end/(2a+2): 0.16, 0.30, 0.42, 0.51, 0.63, 0.72, 0.81, 0.88, 0.95. Close to uniform, and the low end where b=2 lives is a bit underweighted, which makes halting less likely.

## Probvious verdict: non-halting
- Remaining halt probability from here ≈ Σ_j 2^-(L0 + 0.77 j) ≈ 2^-6808.
- Risk that log2 A falls back down by thousands of bits, under a Gaussian random walk with drift: exp(-2μD/σ²), roughly e^-15000.
- Both numbers are negligible, so this machine is probviously non-halting, in the same way as Antihydra.

## Open angle for a proof
This is a proper Collatz-like cryptid: proving non-halting means showing the chain remainder never equals 2. That is unlikely to be tractable.
