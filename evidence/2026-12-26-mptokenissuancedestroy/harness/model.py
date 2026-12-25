#!/usr/bin/env python3
"""Synthetic branch model of MPTokenIssuanceDestroy at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
feature gate and flag mask in generic preflight, the transactor's own
preflight, generic preclaim checks, the transactor's preclaim, and doApply
effects. Result strings are the TER names used by that source; two labels
("format_rejected", "no_null_guard") are modelling labels for paths where
the source produces no TER at all, and are marked as such in the report.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
# tfMPTokenIssuanceDestroyMask = ~tfUniversal (32-bit)
DESTROY_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF
UINT64_MAX = (1 << 64) - 1


TX_FIELDS = (("sfMPTokenIssuanceID", "soeREQUIRED"),)


def format_check(present_fields):
    """Template format: every soeREQUIRED field must be present.

    A missing required field is rejected during transaction construction,
    before any TER exists; the model labels that outcome.
    """
    for name, style in TX_FIELDS:
        if style == "soeREQUIRED" and name not in present_fields:
            return "format_rejected"
    return "format_ok"


def gate(feature_mptokens_v1):
    """Generic invokePreflight feature check, before anything else."""
    if not feature_mptokens_v1:
        return "temDISABLED"
    return "tesSUCCESS"


def flag_check(flags, feature_batch=True):
    """preflight0 mask check, then preflight1 inner-batch feature check."""
    if flags & DESTROY_MASK:
        return "temINVALID_FLAG"
    if flags & TF_INNER_BATCH_TXN and not feature_batch:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def own_preflight():
    """MPTokenIssuanceDestroy::preflight reads nothing, always succeeds."""
    return "tesSUCCESS"


def preclaim(exists, issuer_matches, outstanding, locked):
    """Transactor preclaim in source order.

    locked is None when the optional field is absent (value_or(0)).
    Returns (result, branch).
    """
    if not exists:
        return ("tecOBJECT_NOT_FOUND", "not_found")
    if not issuer_matches:
        return ("tecNO_PERMISSION", "issuer_mismatch")
    if outstanding != 0:
        return ("tecHAS_OBLIGATIONS", "outstanding_nonzero")
    if (locked if locked is not None else 0) != 0:
        return ("tecHAS_OBLIGATIONS", "locked_nonzero")
    return ("tesSUCCESS", "ok")


def do_apply(exists, issuer_matches, dir_remove_ok, account_sle_present,
             owner_count=1):
    """Transactor doApply in source order. Returns (result, effects).

    There is no null guard on the peeked issuance before the issuer
    comparison, so a missing entry at this stage has no TER in the source;
    the model labels it instead of inventing a code.
    """
    if not exists:
        return ("no_null_guard", ())
    if not issuer_matches:
        return ("tecINTERNAL", ())
    if not dir_remove_ok:
        return ("tefBAD_LEDGER", ("dir_remove_attempted_keep_root_false",))
    effects = ["dir_remove_keep_root_false", "erase_issuance"]
    if account_sle_present:
        effects.append("owner_count_%d_to_%d" % (owner_count, owner_count - 1))
    return ("tesSUCCESS", tuple(effects))


def apply_flow(feature_mptokens_v1=True, flags=0, feature_batch=True,
               generic_preclaim="tesSUCCESS", exists=True,
               issuer_matches=True, outstanding=0, locked=None,
               dir_remove_ok=True, account_sle_present=True, owner_count=1):
    """Full modelled flow: gate, flags, own preflight, generic preclaim,
    own preclaim, then doApply only on preclaim success."""
    result = gate(feature_mptokens_v1)
    if result != "tesSUCCESS":
        return (result, ())
    result = flag_check(flags, feature_batch)
    if result != "tesSUCCESS":
        return (result, ())
    result = own_preflight()
    if result != "tesSUCCESS":
        return (result, ())
    if generic_preclaim != "tesSUCCESS":
        return (generic_preclaim, ())
    result, _branch = preclaim(exists, issuer_matches, outstanding, locked)
    if result != "tesSUCCESS":
        return (result, ())
    return do_apply(exists, issuer_matches, dir_remove_ok,
                    account_sle_present, owner_count)


def check(case, detail, condition):
    return {"case": case, "detail": detail, "pass": bool(condition)}


def run_cases():
    cases = []
    add = cases.append

    # Format, feature gate, flags.
    add(check("format_required_id_present",
              "sole required field sfMPTokenIssuanceID present: format ok",
              format_check({"sfMPTokenIssuanceID"}) == "format_ok"))
    add(check("format_required_id_absent_rejected",
              "required field absent: template construction rejects, no TER",
              format_check(set()) == "format_rejected"))
    add(check("format_no_optional_fields",
              "macro lists exactly one field and it is soeREQUIRED",
              len(TX_FIELDS) == 1
              and TX_FIELDS[0][1] == "soeREQUIRED"))
    add(check("gate_mptokensv1_off_tem_disabled",
              "featureMPTokensV1 off -> temDISABLED",
              gate(False) == "temDISABLED"))
    add(check("gate_mptokensv1_on_passes",
              "featureMPTokensV1 on -> gate passes",
              gate(True) == "tesSUCCESS"))
    add(check("gate_off_precedes_invalid_flag",
              "gate off plus invalid flag -> temDISABLED, flag not reached",
              apply_flow(feature_mptokens_v1=False, flags=0x1)[0]
              == "temDISABLED"))
    add(check("flags_zero_pass",
              "flags=0 passes mask check",
              flag_check(0) == "tesSUCCESS"))
    add(check("flags_fully_canonical_sig_pass",
              "tfFullyCanonicalSig alone passes mask check",
              flag_check(TF_FULLY_CANONICAL_SIG) == "tesSUCCESS"))
    add(check("flags_inner_batch_with_batch_feature_pass",
              "tfInnerBatchTxn with featureBatch on passes both checks",
              flag_check(TF_INNER_BATCH_TXN, True) == "tesSUCCESS"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn with featureBatch off -> temINVALID_FLAG",
              flag_check(TF_INNER_BATCH_TXN, False) == "temINVALID_FLAG"))
    add(check("flags_low_bit_invalid",
              "flags=0x00000001 -> temINVALID_FLAG",
              flag_check(0x00000001) == "temINVALID_FLAG"))
    add(check("flags_bit29_invalid",
              "flags=0x20000000 (just below universal bits) -> temINVALID_FLAG",
              flag_check(0x20000000) == "temINVALID_FLAG"))
    add(check("flags_all_bits_invalid",
              "flags=0xFFFFFFFF -> temINVALID_FLAG",
              flag_check(0xFFFFFFFF) == "temINVALID_FLAG"))

    # The transactor's own preflight.
    add(check("preflight_unconditional_success_zero_id",
              "own preflight succeeds without reading the issuance ID",
              own_preflight() == "tesSUCCESS"))
    add(check("preflight_unconditional_success_any_state",
              "own preflight succeeds regardless of ledger state",
              own_preflight() == "tesSUCCESS"))
    add(check("preflight_ignores_issuer_and_amounts",
              "issuer mismatch and nonzero amounts do not fail preflight; "
              "they are preclaim matters",
              own_preflight() == "tesSUCCESS"
              and preclaim(True, False, 5, 5)[0] == "tecNO_PERMISSION"))

    # Generic preclaim ordering.
    add(check("generic_preclaim_failure_precedes_own",
              "generic check failure returned before own preclaim runs",
              apply_flow(generic_preclaim="temBAD_SEQUENCE",
                         exists=False)[0] == "temBAD_SEQUENCE"))
    add(check("generic_preclaim_pass_reaches_own",
              "generic checks pass, own preclaim decides",
              apply_flow(exists=False)[0] == "tecOBJECT_NOT_FOUND"))

    # Transactor preclaim, source order.
    add(check("preclaim_not_found",
              "issuance absent -> tecOBJECT_NOT_FOUND",
              preclaim(False, True, 0, None)
              == ("tecOBJECT_NOT_FOUND", "not_found")))
    add(check("preclaim_not_found_precedes_issuer_check",
              "absent issuance wins over any issuer comparison",
              preclaim(False, False, 9, 9)[1] == "not_found"))
    add(check("preclaim_issuer_mismatch_no_permission",
              "sfIssuer != sfAccount -> tecNO_PERMISSION",
              preclaim(True, False, 0, None)
              == ("tecNO_PERMISSION", "issuer_mismatch")))
    add(check("preclaim_mismatch_precedes_outstanding",
              "issuer mismatch wins over nonzero outstanding",
              preclaim(True, False, 9, None)[1] == "issuer_mismatch"))
    add(check("preclaim_mismatch_precedes_locked",
              "issuer mismatch wins over nonzero locked",
              preclaim(True, False, 0, 9)[1] == "issuer_mismatch"))
    add(check("preclaim_outstanding_one_has_obligations",
              "outstanding=1 -> tecHAS_OBLIGATIONS",
              preclaim(True, True, 1, None)
              == ("tecHAS_OBLIGATIONS", "outstanding_nonzero")))
    add(check("preclaim_outstanding_max_has_obligations",
              "outstanding=2^64-1 -> tecHAS_OBLIGATIONS",
              preclaim(True, True, UINT64_MAX, None)[0]
              == "tecHAS_OBLIGATIONS"))
    add(check("preclaim_zero_outstanding_locked_absent_success",
              "outstanding=0, locked absent (value_or 0) -> tesSUCCESS",
              preclaim(True, True, 0, None) == ("tesSUCCESS", "ok")))
    add(check("preclaim_zero_outstanding_locked_zero_success",
              "outstanding=0, locked=0 -> tesSUCCESS",
              preclaim(True, True, 0, 0) == ("tesSUCCESS", "ok")))
    add(check("preclaim_locked_one_has_obligations",
              "outstanding=0, locked=1 -> tecHAS_OBLIGATIONS",
              preclaim(True, True, 0, 1)
              == ("tecHAS_OBLIGATIONS", "locked_nonzero")))
    add(check("preclaim_locked_max_has_obligations",
              "outstanding=0, locked=2^64-1 -> tecHAS_OBLIGATIONS",
              preclaim(True, True, 0, UINT64_MAX)[1] == "locked_nonzero"))
    add(check("preclaim_outstanding_checked_before_locked",
              "both nonzero: outstanding branch reported first",
              preclaim(True, True, 3, 4)[1] == "outstanding_nonzero"))
    add(check("preclaim_ignores_other_issuance_fields",
              "maximum amount, metadata, fee, scale, domain, mutable flags "
              "are never read by preclaim",
              preclaim(True, True, 0, None)[0] == "tesSUCCESS"))
    add(check("preclaim_ignores_holder_objects_directly",
              "holder MPToken entries are never read; only the two amount "
              "fields gate destruction",
              preclaim(True, True, 0, None)[0] == "tesSUCCESS"))

    # doApply, source order.
    add(check("apply_issuer_mismatch_tec_internal",
              "account != sfIssuer at apply -> tecINTERNAL, no effects",
              do_apply(True, False, True, True) == ("tecINTERNAL", ())))
    add(check("apply_dir_remove_false_tef_bad_ledger",
              "dirRemove false -> tefBAD_LEDGER",
              do_apply(True, True, False, True)[0] == "tefBAD_LEDGER"))
    add(check("apply_dir_remove_false_no_erase_no_decrement",
              "dirRemove false: no erase, no owner-count change",
              do_apply(True, True, False, True)[1]
              == ("dir_remove_attempted_keep_root_false",)))
    add(check("apply_success_tes",
              "all apply steps pass -> tesSUCCESS",
              do_apply(True, True, True, True)[0] == "tesSUCCESS"))
    add(check("apply_success_effect_order",
              "effects in order: dirRemove, erase, owner count -1",
              do_apply(True, True, True, True, owner_count=1)[1]
              == ("dir_remove_keep_root_false", "erase_issuance",
                  "owner_count_1_to_0")))
    add(check("apply_owner_count_one_to_zero",
              "owner count 1 -> 0 on success",
              "owner_count_1_to_0"
              in do_apply(True, True, True, True, owner_count=1)[1]))
    add(check("apply_owner_count_five_to_four",
              "owner count 5 -> 4 on success (decrement is exactly 1)",
              "owner_count_5_to_4"
              in do_apply(True, True, True, True, owner_count=5)[1]))
    add(check("apply_missing_account_sle_adjust_noop",
              "account entry missing: adjustOwnerCount returns early, "
              "erase already done, still tesSUCCESS",
              do_apply(True, True, True, False)
              == ("tesSUCCESS",
                  ("dir_remove_keep_root_false", "erase_issuance"))))
    add(check("apply_missing_issuance_no_null_guard",
              "peeked issuance dereferenced with no null check in doApply; "
              "preclaim is the only existence gate",
              do_apply(False, True, True, True) == ("no_null_guard", ())))
    add(check("apply_dir_remove_keep_root_false",
              "dirRemove called with keepRoot=false on the owner directory",
              do_apply(True, True, True, True)[1][0]
              == "dir_remove_keep_root_false"))

    # Full-flow passthrough and ordering.
    add(check("flow_preclaim_not_found_no_effects",
              "tecOBJECT_NOT_FOUND propagates, doApply never runs",
              apply_flow(exists=False)
              == ("tecOBJECT_NOT_FOUND", ())))
    add(check("flow_preclaim_obligations_no_effects",
              "tecHAS_OBLIGATIONS propagates, doApply never runs",
              apply_flow(outstanding=7) == ("tecHAS_OBLIGATIONS", ())))
    add(check("flow_gate_off_no_preclaim_no_effects",
              "temDISABLED propagates with no effects",
              apply_flow(feature_mptokens_v1=False) == ("temDISABLED", ())))
    add(check("flow_invalid_flag_no_preclaim_no_effects",
              "temINVALID_FLAG propagates with no effects",
              apply_flow(flags=0x2) == ("temINVALID_FLAG", ())))

    # Negative space: what this transactor never does.
    success_effects = do_apply(True, True, True, True, owner_count=2)[1]
    add(check("never_creates_issuance_or_holder",
              "success effects contain no creation of any entry",
              not any("create" in e for e in success_effects)))
    add(check("never_modifies_amounts_or_issuer",
              "success effects touch no amount or issuer field; exactly "
              "three effects",
              len(success_effects) == 3))
    add(check("never_transfers_or_pays",
              "success effects contain no transfer or payment",
              not any("transfer" in e or "pay" in e
                      for e in success_effects)))
    add(check("invariant_exactly_one_deleted_zero_created",
              "destroy privilege invariant: one issuance deleted, none "
              "created",
              success_effects.count("erase_issuance") == 1
              and not any("create" in e for e in success_effects)))

    return cases


def main():
    results = run_cases()
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    compact = json.dumps(results, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(compact.encode("utf-8")).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    sys.stdout.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    if passed == total:
        sys.stderr.write(
            "HARNESS PASS: %d/%d cases passed\n" % (passed, total))
    else:
        sys.stderr.write(
            "HARNESS FAIL: %d/%d cases passed\n" % (passed, total))
    sys.stderr.write("digest: %s\n" % digest)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
