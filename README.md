# bb6-cryptids

Working notes, scripts and Lean proofs from the BB(6) Busy Beaver challenge, focused on analysing individual holdout ("cryptid") machines.

**16 Dec 2026.** [M1 / 115779 runs forever](nested/NONHALTING.md). The [Lean proof](nested/lean2/Nonhalt.lean) covers the run from blank tape.

**This is a snapshot** of the project's shared folder taken on 2026-12-14. Work under `bb6/nested/` was still in progress when it was taken, so some files there may be mid-edit.

## Layout

- `bb6/1RB0LF_1LC1RA/`: notes and simulators for that machine
- `bb6/bell/`, `bb6/clock/`, `bb6/twins/`, `bb6/triage/`: notes and helper code for other machines and families
- `bb6/nested/`: the main investigation (see `NOTES.md`), with `closure/` experiments and Lean proofs in `lean2/`
