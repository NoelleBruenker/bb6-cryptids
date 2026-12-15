"""Re-run every finite check of the A1-route non-halting argument for
M1 = 1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---  (see PROOF_OUTLINE_A1.md).
Each section prints PASS/FAIL. Runtime: tens of minutes on 4 cores."""
import subprocess,sys,time
STEPS=[
 ('gap check on S1-legal C fronts (len 22): gaps only append, 0 halts', ['python3','gaps2.py','22'], lambda o: 'HALT' not in o and 'MOD' not in o and 'EXC' not in o),
 ('post-nest / level-start windows, one buried X (j=0,1)', ['python3','a2tree5.py','12','4','10','1','14'], lambda o: all(x not in o for x in ('HALT','S1bad','EXC','depthcap','long'))),
 ('windows for j=2,3 never tiny', ['python3','a2tree5j.py','12','4','10','1','14'], lambda o: all(x not in o for x in ('HALT','S1bad','EXC','TINY','depthcap','long'))),
 ('affine size certificates, 1-2 axes', ['python3','certrun2.py'], lambda o: 'fail' not in o and 'verdict_change' not in o),
 ('affine size certificates, 3 axes', ['python3','certrun3.py'], lambda o: 'fail' not in o and 'verdict_change' not in o),
 ('affine certificate in j (j>=3 from j=2)', ['python3','certj.py'], lambda o: 'verdict_change' not in o and "'skel'" not in o and "'len'" not in o and "'neg'" not in o and "'nonaffine'" not in o),
 ('no nest inside any window', ['python3','nestin.py'], lambda o: 'total nests 0' in o),

 ('windows with half-word tokens (nests at any front)', ['python3','a2tree6.py','12','4','10','1','14'], lambda o: all(x not in o for x in ('HALT','S1bad','EXC','depthcap','long'))),
 ('front-automaton closure (outside windows)', ['python3','frontclose.py','4'], lambda o: all(x not in o for x in ('HALT','gapMOD','notS1','EXC','noC')) and 'new 0' in o),
 ('every window ends on a closed front', ['python3','win2front.py'], lambda o: 'NEW' not in o.split('distinct')[0] and 'HALT' not in o),
 ('front closure with exact tape end (no truncation)', ['python3','fcexact.py'], lambda o: 'NEW 0 ' in o and all(x not in o for x in ('HALT','gapMOD','notS1','EXC','noC','long','capped'))),
 ('front closure over 2,161 digit tails', ['python3','fcwide.py'], lambda o: 'NEW 0 ' in o and all(x not in o for x in ('HALT','gapMOD','notS1','EXC','noC'))),
 ('closure with 3 continuation words (sizes<=13)', ['python3','fcexact3.py','3','13'], lambda o: 'NEW 0 ' in o and all(x not in o for x in ('HALT','gapMOD','notS1','EXC','noC','long','capped'))),
 ('STRICT affine certificates, 1-2 axes (guard thresholds, lines t=2..5)', ['env','STRICT=1','T0=2','python3','certrun2s.py'], lambda o: 'fail' not in o and 'verdict_change' not in o and 'strict' not in o),
 ('STRICT affine certificates, 3 axes', ['env','STRICT=1','T0=2','python3','certrun3s.py'], lambda o: 'fail' not in o and 'verdict_change' not in o and 'strict' not in o),
 ('STRICT affine certificate in j', ['env','STRICT=1','python3','certj.py'], lambda o: 'verdict_change' not in o and 'strict' not in o and "'skel'" not in o and "'nonaffine'" not in o and "'neg'" not in o and "'len'" not in o),
 ('half-word rules (H),(H1): segment-walk proof + raw-TM cross-check', ['python3','hrule_proof.py'], lambda o: 'PROVED' in o and 'mismatches 0' in o),
 ('word-size periodicity: sizes >=9 act like size-3', ['python3','fcperiod.py','9','3'], lambda o: 'mismatches 0' in o),
 ('[macro2] windows j=0,1 with (H)/(H1) rules', ['python3','m2run.py','a2tree5.py','12','4','10','1','14'], lambda o: all(x not in o for x in ('HALT','S1bad','EXC','depthcap','long'))),
 ('[macro2] windows with half-word tokens', ['python3','m2run.py','a2tree6.py','12','4','10','1','14'], lambda o: all(x not in o for x in ('HALT','S1bad','EXC','depthcap','long'))),
 ('[macro2] exact closure, 3 words', ['python3','m2run.py','fcexact3.py','3','13'], lambda o: 'NEW 0 ' in o and all(x not in o for x in ('HALT','gapMOD','notS1','EXC','noC','long','capped'))),
 ('[macro2] STRICT certs 1-2 axes', ['env','MACRO2=1','STRICT=1','T0=2','python3','m2run.py','certrun2s.py'], lambda o: 'fail' not in o and 'verdict_change' not in o and 'strict' not in o),
 ('[macro2] STRICT certs 3 axes', ['env','MACRO2=1','STRICT=1','T0=2','python3','m2run.py','certrun3s.py'], lambda o: 'fail' not in o and 'verdict_change' not in o and 'strict' not in o),
 ('raw-TM cross-check: all window leaves reproduced by an independent simulator', ['python3','rawcross.py','10000000'], lambda o: 'RAWHALT' not in o and 'notfound' not in o and 'EXC' not in o and "{'ok'" in o),
 ('raw-TM cross-check: all exact front-closure transitions', ['python3','rawcross2.py'], lambda o: 'RAWHALT' not in o and 'notfound' not in o and "'ok'" in o),
 ('FILL convention: window verdicts and trajectories (before the final state) independent of the continuation', ['python3','fillcheck.py'], lambda o: 'DIFF' not in o and 'same' in o),
 ('[macro4, no raw TM] exact closure 0-2 words', ['python3','m4run.py','fcexact.py'], lambda o: 'NEW 0 ' in o and all(x not in o for x in ('HALT','gapMOD','notS1','EXC','noC','long','capped','Gap'))),
 ('[macro4, no raw TM] exact closure, 3 words', ['python3','m4run.py','fcexact3.py','3','13'], lambda o: 'NEW 0 ' in o and all(x not in o for x in ('HALT','gapMOD','notS1','EXC','noC','long','capped','Gap'))),
 ('[macro4, no raw TM] windows j=0,1', ['python3','m4run.py','a2tree5.py','12','4','10','1','14'], lambda o: all(x not in o for x in ('HALT','S1bad','EXC','depthcap','long'))),
 ('[macro4, no raw TM] windows j=2,3', ['python3','m4run.py','a2tree5j.py','12','4','10','1','14'], lambda o: all(x not in o for x in ('HALT','S1bad','EXC','TINY','depthcap','long'))),
 ('[macro4, no raw TM] windows with half-word tokens', ['python3','m4run.py','a2tree6.py','12','4','10','1','14'], lambda o: all(x not in o for x in ('HALT','S1bad','EXC','depthcap','long'))),
 ('[macro4, no raw TM] no nest inside any window', ['python3','m4run.py','nestin.py'], lambda o: 'total nests 0' in o),
 ('[macro4, no raw TM] every window ends on a closed front', ['python3','m4run.py','win2front.py'], lambda o: 'NEW' not in o.split('distinct')[0] and 'HALT' not in o),
 ('[macro4, no raw TM] word-size periodicity', ['python3','m4run.py','fcperiod.py','9','3'], lambda o: 'mismatches 0' in o),
 ('[macro4, no raw TM] STRICT certs in j', ['env','MACRO2=1','STRICT=1','TMIN=5','python3','m4run.py','certj.py'], lambda o: 'verdict_change' not in o and 'strict' not in o and "'skel'" not in o and "'nonaffine'" not in o and "'neg'" not in o and "'len'" not in o),
 ('[macro4, no raw TM] STRICT certs 3 axes', ['env','MACRO2=1','STRICT=1','TMIN=5','T0=2','python3','m4run.py','certrun3s.py'], lambda o: 'fail' not in o and 'verdict_change' not in o and 'strict' not in o),
 ('[macro4, no raw TM] STRICT certs 1-2 axes, look-ahead families branched', ['env','MACRO2=1','STRICT=1','TMIN=5','T0=2','python3','m4run.py','certrun2x.py'], lambda o: 'fail' not in o and 'verdict_change' not in o and 'strict' not in o and "expand'" not in o and 'expanded_ok' in o),
]
for name,cmd,ok in STEPS:
    t=time.time(); p=subprocess.run(cmd,capture_output=True,text=True,timeout=3600)
    o=p.stdout+p.stderr
    print(('PASS' if ok(o) and p.returncode==0 else 'FAIL'),'%6.0fs'%(time.time()-t),name,flush=True)
