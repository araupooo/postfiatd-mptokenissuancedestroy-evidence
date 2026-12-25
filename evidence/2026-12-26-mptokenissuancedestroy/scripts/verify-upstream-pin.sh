#!/usr/bin/env bash
# Anchors-only check: this script verifies that the pinned upstream commit
# exists and that the source anchors cited in REPORT.md are present at that
# commit. It does not build or execute upstream code and does not verify
# behaviour beyond the presence of those anchors.
set -euo pipefail

PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git init -q "$WORK/repo"
git -C "$WORK/repo" remote add origin https://github.com/postfiatorg/postfiatd.git
git -C "$WORK/repo" fetch -q --depth 1 origin "$PIN"
git -C "$WORK/repo" checkout -q FETCH_HEAD

HEAD="$(git -C "$WORK/repo" rev-parse HEAD)"
if [ "$HEAD" != "$PIN" ]; then
  echo "PIN MISMATCH: HEAD=$HEAD expected=$PIN" >&2
  exit 1
fi
echo "PIN VERIFIED: $PIN"

cd "$WORK/repo"
grep -n "MPTokenIssuanceDestroy::getFlagsMask" src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp
grep -n "MPTokenIssuanceDestroy::preflight" src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp
grep -n "MPTokenIssuanceDestroy::preclaim" src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp
grep -n "MPTokenIssuanceDestroy::doApply" src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp
grep -n "tecOBJECT_NOT_FOUND" src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp
grep -n "tecNO_PERMISSION" src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp
grep -n "tecHAS_OBLIGATIONS" src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp
grep -n "tecINTERNAL" src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp
grep -n "tefBAD_LEDGER" src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp
grep -n "ttMPTOKEN_ISSUANCE_DESTROY, 55" include/xrpl/protocol/detail/transactions.macro
grep -n "tfMPTokenIssuanceDestroyMask" include/xrpl/protocol/TxFlags.h
grep -n "featureMPTokensV1" include/xrpl/protocol/detail/transactions.macro
grep -n "ltMPTOKEN_ISSUANCE, 0x007e" include/xrpl/protocol/detail/ledger_entries.macro

echo "UPSTREAM PIN CHECK PASS"
