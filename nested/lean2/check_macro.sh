#!/bin/bash
# Check the macro-step wrappers and the nonhalting proof in a bbe checkout.
set -e
cd "$(dirname "$0")"
../../../tools/lean/check.sh . Machine.lean Blank.lean Rules.lean Sweep.lean Carry.lean InnerRules.lean Inner.lean InnerRules2.lean Inner2.lean \
  WalkRules.lean Walk.lean LeftRules.lean DpSweep.lean MacroMisc.lean LeftEnd.lean NestRules.lean NestRules2.lean \
  LeftEnd2.lean MacroLeft.lean QRules.lean QEnd.lean HwRules.lean HwEnd.lean HwRules2.lean HwEnd2.lean WinLocal.lean WinMacro.lean \
  HalfRules.lean EdgeRules.lean EdgeRules2.lean HalfEnd.lean MacroT.lean MacroT2.lean MacroRunT.lean InitT.lean SymCore.lean SymRules.lean SymRules2.lean MacroInv.lean \
  Tracks.lean Paired.lean Countdown.lean Flat.lean Digits.lean Route.lean Packing.lean Blocks.lean Outer.lean Cascade.lean \
  Descent.lean Pump.lean Width.lean Safe.lean Direct.lean Reserve.lean Mixed.lean Stock.lean Suffix.lean Landing.lean Nonhalt.lean
