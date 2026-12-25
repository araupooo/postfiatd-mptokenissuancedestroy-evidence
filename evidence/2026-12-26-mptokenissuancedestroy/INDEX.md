# Claim index — MPTokenIssuanceDestroy

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:727-729`; `format_required_id_present` | format ok | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:728; src/libxrpl/protocol/STTx.cpp:90-94`; `format_required_id_absent_rejected` | format_rejected (modelling label, no TER) | verified |
| C3 | `include/xrpl/protocol/detail/transactions.macro:727-729`; `format_no_optional_fields` | exactly one field, soeREQUIRED | verified |
| C4 | `include/xrpl/protocol/detail/transactions.macro:725; src/xrpld/app/tx/detail/Transactor.h:416-420`; `gate_mptokensv1_off_tem_disabled` | temDISABLED | verified |
| C5 | `include/xrpl/protocol/detail/transactions.macro:725; include/xrpl/protocol/detail/features.macro:64`; `gate_mptokensv1_on_passes` | gate passes | verified |
| C6 | `src/xrpld/app/tx/detail/Transactor.h:419-426`; `gate_off_precedes_invalid_flag` | temDISABLED, flag not reached | verified |
| C7 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:28-32; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_zero_pass` | tesSUCCESS | verified |
| C8 | `include/xrpl/protocol/TxFlags.h:60-62,200-201`; `flags_fully_canonical_sig_pass` | tesSUCCESS | verified |
| C9 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_with_batch_feature_pass` | tesSUCCESS | verified |
| C10 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C11 | `include/xrpl/protocol/TxFlags.h:200-201; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_low_bit_invalid` | temINVALID_FLAG | verified |
| C12 | `include/xrpl/protocol/TxFlags.h:60-62,200-201`; `flags_bit29_invalid` | temINVALID_FLAG | verified |
| C13 | `src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_all_bits_invalid` | temINVALID_FLAG | verified |
| C14 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:34-38`; `preflight_unconditional_success_zero_id` | tesSUCCESS | verified |
| C15 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:34-38`; `preflight_unconditional_success_any_state` | tesSUCCESS | verified |
| C16 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:34-38,49-55`; `preflight_ignores_issuer_and_amounts` | preflight tesSUCCESS; preclaim tecNO_PERMISSION | verified |
| C17 | `src/xrpld/app/tx/detail/applySteps.cpp:196-221`; `generic_preclaim_failure_precedes_own` | generic result passthrough | verified |
| C18 | `src/xrpld/app/tx/detail/applySteps.cpp:216-221`; `generic_preclaim_pass_reaches_own` | own preclaim decides (src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:43-47) | verified |
| C19 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:43-47`; `preclaim_not_found` | tecOBJECT_NOT_FOUND | verified |
| C20 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:43-51`; `preclaim_not_found_precedes_issuer_check` | tecOBJECT_NOT_FOUND (not_found branch) | verified |
| C21 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:49-51`; `preclaim_issuer_mismatch_no_permission` | tecNO_PERMISSION | verified |
| C22 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:49-55`; `preclaim_mismatch_precedes_outstanding` | tecNO_PERMISSION (issuer_mismatch branch) | verified |
| C23 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:49-58`; `preclaim_mismatch_precedes_locked` | tecNO_PERMISSION (issuer_mismatch branch) | verified |
| C24 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:53-55`; `preclaim_outstanding_one_has_obligations` | tecHAS_OBLIGATIONS | verified |
| C25 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:53-55; include/xrpl/protocol/detail/sfields.macro:163`; `preclaim_outstanding_max_has_obligations` | tecHAS_OBLIGATIONS | verified |
| C26 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:53-60`; `preclaim_zero_outstanding_locked_absent_success` | tesSUCCESS | verified |
| C27 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:57-60`; `preclaim_zero_outstanding_locked_zero_success` | tesSUCCESS | verified |
| C28 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:57-58`; `preclaim_locked_one_has_obligations` | tecHAS_OBLIGATIONS | verified |
| C29 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:57-58; include/xrpl/protocol/detail/sfields.macro:167`; `preclaim_locked_max_has_obligations` | tecHAS_OBLIGATIONS | verified |
| C30 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:53-58`; `preclaim_outstanding_checked_before_locked` | tecHAS_OBLIGATIONS (outstanding_nonzero branch) | verified |
| C31 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:41-61; include/xrpl/protocol/detail/ledger_entries.macro:410-420`; `preclaim_ignores_other_issuance_fields` | tesSUCCESS | verified |
| C32 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:41-61; include/xrpl/protocol/detail/ledger_entries.macro:426-434`; `preclaim_ignores_holder_objects_directly` | tesSUCCESS | verified |
| C33 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:66-69`; `apply_issuer_mismatch_tec_internal` | tecINTERNAL, no effects | verified |
| C34 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:71-73`; `apply_dir_remove_false_tef_bad_ledger` | tefBAD_LEDGER | verified |
| C35 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:71-77`; `apply_dir_remove_false_no_erase_no_decrement` | only dir-remove attempt effect | verified |
| C36 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:71-79`; `apply_success_tes` | tesSUCCESS | verified |
| C37 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:71-77`; `apply_success_effect_order` | dirRemove, erase, owner count -1 in order | verified |
| C38 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:77`; `apply_owner_count_one_to_zero` | owner count 1 to 0 | verified |
| C39 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:77`; `apply_owner_count_five_to_four` | owner count 5 to 4 | verified |
| C40 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:75-79; src/libxrpl/ledger/View.cpp:1117-1118`; `apply_missing_account_sle_adjust_noop` | tesSUCCESS, erase done, no owner adjustment | verified |
| C41 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:66-68`; `apply_missing_issuance_no_null_guard` | no_null_guard (modelling label, no TER) | verified |
| C42 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:71-72; include/xrpl/ledger/ApplyView.h:353-358`; `apply_dir_remove_keep_root_false` | keepRoot=false | verified |
| C43 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:43-47`; `flow_preclaim_not_found_no_effects` | tecOBJECT_NOT_FOUND, no effects | verified |
| C44 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:53-55`; `flow_preclaim_obligations_no_effects` | tecHAS_OBLIGATIONS, no effects | verified |
| C45 | `src/xrpld/app/tx/detail/Transactor.h:416-420`; `flow_gate_off_no_preclaim_no_effects` | temDISABLED, no effects | verified |
| C46 | `src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flow_invalid_flag_no_preclaim_no_effects` | temINVALID_FLAG, no effects | verified |
| C47 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:63-80`; `never_creates_issuance_or_holder` | no creation effect | verified |
| C48 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:63-80`; `never_modifies_amounts_or_issuer` | exactly three success effects | verified |
| C49 | `src/xrpld/app/tx/detail/MPTokenIssuanceDestroy.cpp:63-80`; `never_transfers_or_pays` | no transfer or payment effect | verified |
| C50 | `src/xrpld/app/tx/detail/InvariantCheck.cpp:1546-1564`; `invariant_exactly_one_deleted_zero_created` | one deleted, zero created | verified |
