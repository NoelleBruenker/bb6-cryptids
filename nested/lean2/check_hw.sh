#!/bin/bash
# Kernel-check the half-word rules (H), (H1) and the W2-run acceleration with their dependencies.
set -e
cd "$(dirname "$0")"
../../../tools/lean/check.sh . Machine.lean Blank.lean Rules.lean Sweep.lean InnerRules.lean Inner.lean InnerRules2.lean Inner2.lean WalkRules.lean Walk.lean LeftRules.lean DpSweep.lean HwRules.lean HwEnd.lean
