#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps are anchors only: they do not
# verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "LoanDelete::checkExtraFeatures" src/xrpld/app/tx/detail/LoanDelete.cpp
grep -n "LoanDelete::preflight" src/xrpld/app/tx/detail/LoanDelete.cpp
grep -n "LoanDelete::preclaim" src/xrpld/app/tx/detail/LoanDelete.cpp
grep -n "LoanDelete::doApply" src/xrpld/app/tx/detail/LoanDelete.cpp
grep -n "last loan, remaining debt rounds to zero" src/xrpld/app/tx/detail/LoanDelete.cpp
grep -n "TRANSACTION(ttLOAN_DELETE, 81, LoanDelete," include/xrpl/protocol/detail/transactions.macro
grep -n "tfUniversalMask" include/xrpl/protocol/TxFlags.h
grep -n "checkLendingProtocolDependencies" src/xrpld/app/misc/detail/LendingHelpers.cpp
grep -n "tecHAS_OBLIGATIONS = 151" include/xrpl/protocol/TER.h
echo "UPSTREAM PIN CHECK PASS"
