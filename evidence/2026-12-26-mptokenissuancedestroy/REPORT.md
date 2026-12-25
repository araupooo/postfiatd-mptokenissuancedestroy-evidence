# MPTokenIssuanceDestroy — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation
below was taken from a local checkout of that commit with `grep -n` / direct reading; no other source was used for
line numbers.

Labels: [FAKTA] is a fact read directly from the pinned source, with its citation. [ANALISIS] is modelled inference
about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a measured value. The
accompanying harness (`harness/model.py`) is synthetic: it does not execute postfiatd, builds and links no upstream
code, and observes no ledger. It mirrors branch order only.

## A1. Format, feature gate, and flags

- [FAKTA] The transaction type is `ttMPTOKEN_ISSUANCE_DESTROY`, numeric type 55, handled by class
  `MPTokenIssuanceDestroy` (`include/xrpl/protocol/detail/transactions.macro:723`).
- [FAKTA] The macro entry marks the type `Delegation::delegatable`
  (`include/xrpl/protocol/detail/transactions.macro:724`), gates it on `featureMPTokensV1`
  (`include/xrpl/protocol/detail/transactions.macro:725`), and assigns the `destroyMPTIssuance` privilege
  (`include/xrpl/protocol/detail/transactions.macro:726`).
- [FAKTA] The format lists exactly one transaction-specific field, `{sfMPTokenIssuanceID, soeREQUIRED}`, and no
  optional fields (`include/xrpl/protocol/detail/transactions.macro:727-729`).
- [FAKTA] `sfMPTokenIssuanceID` is a 192-bit field, UINT192 code 1 (`include/xrpl/protocol/detail/sfields.macro:181`).
- [FAKTA] Transaction construction applies the type template and may throw (`src/libxrpl/protocol/STTx.cpp:90-94`); a
  missing required field is therefore rejected before any result code exists.
- [ANALISIS] The harness labels that outcome `format_rejected`; it is a modelling label, not a TER from the source.
- [FAKTA] `featureMPTokensV1` is declared `Supported::yes` with `VoteBehavior::DefaultNo`
  (`include/xrpl/protocol/detail/features.macro:64`).
- [FAKTA] Generic preflight looks up the transaction's feature and returns `temDISABLED` when that feature is not
  enabled (`src/xrpld/app/tx/detail/Transactor.h:416-420`).
- [FAKTA] That gate runs before the generic flag and account checks in `preflight1`
  (`src/xrpld/app/tx/detail/Transactor.h:422-426`), so a disabled feature masks an invalid flag.
- [FAKTA] The transactor defines no `checkExtraFeatures` override, so the base implementation returning `true` applies
  (`src/xrpld/app/tx/detail/Transactor.h:375-379`); there is no second feature gate specific to this type.
- [FAKTA] `getFlagsMask` returns `tfMPTokenIssuanceDestroyMask`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:28-32`).
- [FAKTA] That mask is `~tfUniversal` (`include/xrpl/protocol/TxFlags.h:200-201`), and `tfUniversal` is
  `tfFullyCanonicalSig | tfInnerBatchTxn` (`include/xrpl/protocol/TxFlags.h:60-62`).
- [ANALISIS] No transaction-specific flag bit is therefore permitted: the only flag bits that can pass the mask are
  the two universal bits.
- [ESTIMASI] `tfUniversal` evaluates to `0xC0000000`, so the destroy mask evaluates to `0x3FFFFFFF`; flags
  `0x00000001`, `0x20000000`, and `0xFFFFFFFF` all intersect the mask, while `0x00000000` and `0x80000000` do not.
- [FAKTA] Generic `preflight0` returns `temINVALID_FLAG` when `ctx.tx.getFlags() & flagMask` is nonzero
  (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`).
- [FAKTA] Separately, `preflight1` returns `temINVALID_FLAG` when `tfInnerBatchTxn` is set but `featureBatch` is not
  enabled (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`); the universal bit passing the mask is not by itself
  sufficient.
- [FAKTA] The class uses the `Normal` consequences factory (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.h:30`) and
  declares `getFlagsMask`, `preflight`, `preclaim`, and `doApply`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.h:36-46`).
- [FAKTA] The ledger entry it destroys is `ltMPTOKEN_ISSUANCE`, code `0x007e`
  (`include/xrpl/protocol/detail/ledger_entries.macro:407`), with required `sfIssuer`, `sfSequence`, `sfOwnerNode`,
  and `sfOutstandingAmount`, and optional `sfLockedAmount`
  (`include/xrpl/protocol/detail/ledger_entries.macro:408-415`).
- [FAKTA] `sfOutstandingAmount` is UINT64 code 25 and `sfLockedAmount` is UINT64 code 29
  (`include/xrpl/protocol/detail/sfields.macro:163`, `include/xrpl/protocol/detail/sfields.macro:167`); `sfIssuer` is
  ACCOUNT code 4 and `sfAccount` is ACCOUNT code 1 (`include/xrpl/protocol/detail/sfields.macro:327`,
  `include/xrpl/protocol/detail/sfields.macro:324`).

## A2. Preflight

- [FAKTA] The transactor's own `preflight` body is a single unconditional `return tesSUCCESS;`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:34-38`).
- [FAKTA] It reads no transaction field, no ledger entry, and no rule; in particular it never inspects
  `sfMPTokenIssuanceID`.
- [ANALISIS] A zero or otherwise meaningless issuance ID therefore passes this stage; existence is decided later, in
  preclaim. Issuer mismatch and nonzero amounts likewise cannot fail here.
- [FAKTA] Ordering around it is fixed by generic dispatch: feature gate, extra-features check, `preflight1` (which
  includes the flag-mask check), then the transactor's `preflight`, then `preflight2`
  (`src/xrpld/app/tx/detail/Transactor.h:419-434`).
- [ANALISIS] Because the own preflight cannot fail, every preflight-stage rejection of this type comes from the
  generic layers: `temDISABLED` from the feature gate or `temINVALID_FLAG` from the flag checks above.

## A3. Preclaim

- [FAKTA] Before the transactor's preclaim runs, generic dispatch performs sequence, prior-transaction/last-ledger,
  signature, fee, and permission checks, returning early on any failure
  (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`).
- [ANALISIS] A generic failure therefore precedes and masks every issuance-specific outcome below; the harness models
  it as a passthrough.
- [FAKTA] Step 1: the issuance entry is read by `keylet::mptIssuance(ctx.tx[sfMPTokenIssuanceID])`, and a missing
  entry returns `tecOBJECT_NOT_FOUND` (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:43-47`).
- [FAKTA] That keylet hashes the issuance ID under the MPTOKEN_ISSUANCE namespace into an `ltMPTOKEN_ISSUANCE` key
  (`src/libxrpl/protocol/Indexes.cpp:539-545`).
- [FAKTA] Step 2: if `sfIssuer` on the entry differs from `sfAccount` on the transaction, the result is
  `tecNO_PERMISSION` (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:49-51`).
- [FAKTA] Step 3: if `sfOutstandingAmount` is nonzero, the result is `tecHAS_OBLIGATIONS`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:53-55`).
- [FAKTA] Step 4: the optional `sfLockedAmount` is read with `value_or(0)`; a nonzero value also returns
  `tecHAS_OBLIGATIONS` (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:57-58`).
- [FAKTA] Otherwise preclaim returns `tesSUCCESS` (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:60`).
- [ANALISIS] The order is observable: not-found masks issuer mismatch, issuer mismatch masks both amount checks, and
  the outstanding check is evaluated before the locked check even though both return the same code.
- [ESTIMASI] Boundary values: outstanding `1` and `2^64-1` both fail step 3; outstanding `0` with locked absent, `0`,
  `1`, and `2^64-1` passes, passes, fails step 4, and fails step 4 respectively.
- [FAKTA] No other entry field is read in preclaim: `sfMaximumAmount`, `sfMPTokenMetadata`, `sfTransferFee`,
  `sfAssetScale`, `sfDomainID`, and `sfMutableFlags` (all present in the entry format,
  `include/xrpl/protocol/detail/ledger_entries.macro:410-420`) play no part in the decision.
- [FAKTA] Holder `ltMPTOKEN` entries (`include/xrpl/protocol/detail/ledger_entries.macro:426-434`) are never read by
  this transactor; destruction is gated only by the two amount fields on the issuance entry itself.

## A4. Apply: guards

- [FAKTA] `doApply` re-peeks the issuance entry by the same keylet
  (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:66-67`).
- [FAKTA] It then compares `account_` against the entry's `sfIssuer` and returns `tecINTERNAL` on mismatch
  (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:68-69`), a line the source marks `LCOV_EXCL_LINE`.
- [ANALISIS] This re-checks, at apply time, the same equality preclaim step 2 already enforced, but reports a
  different code (`tecINTERNAL`, not `tecNO_PERMISSION`) if it somehow fails here.
- [FAKTA] There is no null check on the peeked entry before the `mpt->getAccountID(sfIssuer)` dereference
  (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:66-68`).
- [ANALISIS] Preclaim step 1 is therefore the only existence gate; a missing entry at apply time has no TER in this
  source. The harness labels that path `no_null_guard` rather than inventing a code.
- [FAKTA] Next, the entry is removed from the owner's directory with `dirRemove(keylet::ownerDir(account_),
  (*mpt)[sfOwnerNode], mpt->key(), false)`; a `false` return yields `tefBAD_LEDGER`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:71-73`).
- [FAKTA] The final `false` argument is `keepRoot` (`include/xrpl/ledger/ApplyView.h:353-358`), so an emptied root
  page is not retained by this call.
- [ANALISIS] On the `tefBAD_LEDGER` path neither the erase nor the owner-count adjustment below has run yet; the
  directory removal attempt is the only effect.

## A5. Apply: effects on success

- [FAKTA] After directory removal succeeds, the issuance entry is erased with `view().erase(mpt)`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:75`).
- [FAKTA] The owner's count is then adjusted by exactly `-1` via `adjustOwnerCount(view(),
  view().peek(keylet::account(account_)), -1, j_)` (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:77`), and the
  function returns `tesSUCCESS` (`src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:79`).
- [ANALISIS] Effect order on success is fixed: directory removal, entry erase, owner-count decrement. No other
  mutation is performed.
- [ESTIMASI] An owner count of 1 becomes 0; an owner count of 5 becomes 4. The decrement is exactly one regardless of
  entry size or history.
- [FAKTA] `adjustOwnerCount` returns immediately when the account entry pointer is null
  (`src/libxrpl/ledger/View.cpp:1117-1118`), after the erase has already happened.
- [ANALISIS] A missing account entry at that point therefore still yields `tesSUCCESS` with the issuance erased and no
  owner-count change; the harness models this branch explicitly.
- [FAKTA] The `destroyMPTIssuance` privilege is `0x0080`, "the transaction can destroy an MPT issuance"
  (`src/xrpld/app/tx/detail/InvariantCheck.cpp:83`), and the invariant check for that privilege requires exactly one
  issuance deleted and zero created (`src/xrpld/app/tx/detail/InvariantCheck.cpp:1546-1564`).
- [ANALISIS] Negative space: this transactor never creates an issuance or holder entry, never modifies an amount or
  issuer field, never transfers value, and never deletes holder entries. Its complete success effect list is the three
  steps above.

## A6. Result codes and negative cases

- [FAKTA] `tesSUCCESS` is code 0 (`include/xrpl/protocol/TER.h:244`).
- [FAKTA] `tecNO_PERMISSION` is 139, `tecINTERNAL` is 144, `tecHAS_OBLIGATIONS` is 151, and `tecOBJECT_NOT_FOUND` is
  160 (`include/xrpl/protocol/TER.h:305`, `include/xrpl/protocol/TER.h:310`, `include/xrpl/protocol/TER.h:317`,
  `include/xrpl/protocol/TER.h:326`).
- [FAKTA] `tefBAD_LEDGER` sits in the tef range after `tefFAILURE = -199` (`include/xrpl/protocol/TER.h:166-170`);
  `temINVALID_FLAG` and `temDISABLED` are adjacent tem codes (`include/xrpl/protocol/TER.h:111-114`).
- [ANALISIS] Complete negative-case map, in the order the checks can first fire: missing required field (construction
  rejection, no TER); feature off (`temDISABLED`); any non-universal flag bit, or inner-batch bit without
  `featureBatch` (`temINVALID_FLAG`); generic preclaim failure (passthrough); issuance absent (`tecOBJECT_NOT_FOUND`);
  non-issuer submitter (`tecNO_PERMISSION`); nonzero outstanding (`tecHAS_OBLIGATIONS`); nonzero locked with zero
  outstanding (`tecHAS_OBLIGATIONS`); apply-time issuer mismatch (`tecINTERNAL`); directory removal failure
  (`tefBAD_LEDGER`).
- [ANALISIS] Two different codes guard the same issuer equality at two stages, and one code (`tecHAS_OBLIGATIONS`)
  covers two distinct amount conditions; a caller seeing only the code cannot tell which amount blocked destruction,
  but can tell a preclaim permission failure from an apply-time internal failure.
- [FAKTA] The upstream test suite exercises the same headline paths: feature off gives `temDISABLED`, flag
  `0x00000001` gives `temINVALID_FLAG`, a nonexistent ID gives `tecOBJECT_NOT_FOUND`, a non-issuer gives
  `tecNO_PERMISSION`, and destroying with an outstanding balance gives `tecHAS_OBLIGATIONS`
  (`src/test/app/MPToken_test.cpp:243-281`).

## A7. Limitations

- [ANALISIS] This report covers one transactor and the generic dispatch immediately around it. Fee claiming, sequence
  handling, signature validation, delegate permission contents, and invariant enforcement beyond the cited privilege
  check are modelled only as ordering passthroughs, not analysed.
- [ANALISIS] The harness is a synthetic branch model: it does not execute postfiatd, does not serialize transactions,
  and observes no ledger, so it cannot evidence consensus, fee, or reserve behaviour. Reserve release in particular is
  inferred only from the owner-count decrement, not measured.
- [ANALISIS] Paths the source marks `LCOV_EXCL_LINE` (locked-amount failure, apply-time `tecINTERNAL`,
  `tefBAD_LEDGER`) are modelled from the code text; no claim is made that upstream tests reach them.
- [ANALISIS] The missing-entry-at-apply path and the missing-required- field path produce no TER in the source; both
  harness labels for them are modelling labels, flagged wherever they appear.
- [FAKTA] All citations are to the single pinned commit named at the top; behaviour at any other commit is out of
  scope.
