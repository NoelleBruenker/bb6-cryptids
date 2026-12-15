#!/bin/bash
# Kernel-check every macro-step wrapper (MacroMisc, MacroLeft, HwEnd, HwEnd2, WinMacro, QEnd, HalfEnd) with their dependencies.
set -e
cd "$(dirname "$0")"
../../../tools/lean/check.sh . Machine.lean Blank.lean Rules.lean Sweep.lean InnerRules.lean Inner.lean InnerRules2.lean Inner2.lean \
  WalkRules.lean Walk.lean LeftRules.lean DpSweep.lean Carry.lean MacroMisc.lean LeftEnd.lean NestRules.lean NestRules2.lean \
  LeftEnd2.lean MacroLeft.lean QRules.lean QEnd.lean HwRules.lean HwEnd.lean HwRules2.lean HwEnd2.lean WinLocal.lean WinMacro.lean \
  HalfRules.lean EdgeRules.lean EdgeRules2.lean HalfEnd.lean MacroT.lean MacroT2.lean MacroRunT.lean InitT.lean SymCore.lean SymRules.lean SymRules2.lean MacroInv.lean
