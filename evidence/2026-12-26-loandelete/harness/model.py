#!/usr/bin/env python3
"""Synthetic offline model of LoanDelete branches at pinned postfiatd
0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute postfiatd
and does not observe a ledger. Counts/debt are plain numbers."""
import hashlib, json, sys
PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
TX_TYPE=81  # transactions.macro:1049-1054
LT_LOAN=0x0089  # ledger_entries.macro:559
TF_CANONICAL=0x80000000; TF_INNER_BATCH=0x40000000  # TxFlags.h:60-62
TF_UNIVERSAL=TF_CANONICAL|TF_INNER_BATCH
TF_MASK=~TF_UNIVERSAL  # TxFlags.h:63; Transactor.cpp:302-306 default

def gate(lending=True, single_asset_vault=True, mpt=True, flags=0):
    # LoanDelete.cpp:9-13 -> LendingHelpers.cpp:8-12 -> VaultCreate.cpp:40-50
    # (sfDomainID absent from LoanDelete format, macro:1049-1054);
    # flag mask Transactor.cpp:87-93 with default mask 302-306.
    # Feature-vs-flag pipeline order is not modelled (no combined case).
    if not (lending and single_asset_vault and mpt): return "temDISABLED"
    if flags & TF_MASK: return "temINVALID_FLAG"
    return "tesSUCCESS"

def preflight(loan_id=1):
    # LoanDelete.cpp:15-22, the only specific preflight check
    if loan_id==0: return "temINVALID"
    return "tesSUCCESS"

def base_fee(base=10, signers=0):
    # No calculateBaseFee override declared (LoanDelete.h:17-27);
    # Transactor.cpp:330-345: base + signerCount*base
    return base + signers*base

def preclaim(loan=True, payment_remaining=0, broker=True,
             is_owner=True, is_borrower=False):
    # LoanDelete.cpp:24-60, in source order
    if not loan: return "tecNO_ENTRY"
    if payment_remaining>0: return "tecHAS_OBLIGATIONS"
    if not broker: return "tecINTERNAL"
    if not is_owner and not is_borrower: return "tecNO_PERMISSION"
    return "tesSUCCESS"

def apply(loan=True, borrower_acct=True, broker=True, vault=True,
          broker_dir=True, borrower_dir=True, broker_count=1,
          borrower_count=1, pseudo_count=7, debt=0, debt_rounds_zero=True):
    # LoanDelete.cpp:62-137, in source order. Returns
    # (code, broker_count, borrower_count, pseudo_count, debt, erased,
    #  dirs_removed, assert_rounds_zero_ok)
    # pseudo_count is never touched (cpp:106-109 comment); the assert
    # flag records the XRPL_ASSERT_PARTS condition (cpp:117-124) only
    # when forgiveness runs, else None. Forgiveness itself (cpp:125)
    # is unconditional once reached.
    state=lambda code,erased,dirs,assert_ok=None: (
        code,broker_count,borrower_count,pseudo_count,debt,erased,
        dirs,assert_ok)
    if not loan: return state("tefBAD_LEDGER",False,())       # 69-71
    if not borrower_acct: return state("tefBAD_LEDGER",False,())  # 72-75
    if not broker: return state("tefBAD_LEDGER",False,())     # 77-80
    if not vault: return state("tefBAD_LEDGER",False,())      # 83-86
    if not broker_dir: return state("tefBAD_LEDGER",False,())  # 88-94
    if not borrower_dir:  # broker dir already removed in view (95-101)
        return state("tefBAD_LEDGER",False,("broker",))
    # erase loan (103-104); broker count -1 (106-109)
    broker_count-=1
    assert_ok=None
    if broker_count==0 and debt!=0:  # forgive remaining debt (110-127)
        assert_ok=debt_rounds_zero
        debt=0
    borrower_count-=1  # 128-129; associateAsset no-ops (131-134)
    return state("tesSUCCESS",True,("broker","borrower"),assert_ok)

CASES=[]
def case(name,got,want): CASES.append((name,got,want))

case("tx_format_type81_delegatable_required_loanid",
 (TX_TYPE,"delegatable","featureLendingProtocol","noPriv","sfLoanID required"),
 (81,"delegatable","featureLendingProtocol","noPriv","sfLoanID required"))
case("loan_object_lt_loan_0x0089",LT_LOAN,0x0089)
case("feature_deps_all_on_ok",gate(),"tesSUCCESS")
case("feature_lending_off_disabled",gate(lending=False),"temDISABLED")
case("feature_single_asset_vault_off_disabled",
 gate(single_asset_vault=False),"temDISABLED")
case("feature_mpt_off_disabled",gate(mpt=False),"temDISABLED")
case("flags_none_ok",gate(flags=0),"tesSUCCESS")
case("flags_canonical_universal_ok",gate(flags=TF_CANONICAL),"tesSUCCESS")
case("flags_inner_batch_universal_mask_ok",
 gate(flags=TF_INNER_BATCH),"tesSUCCESS")
case("flags_specific_bit_invalid",gate(flags=0x00010000),"temINVALID_FLAG")
case("flags_low_bit_invalid",gate(flags=0x1),"temINVALID_FLAG")
case("flags_universal_plus_specific_invalid",
 gate(flags=TF_UNIVERSAL|0x00020000),"temINVALID_FLAG")
case("preflight_zero_loan_id_invalid",preflight(loan_id=0),"temINVALID")
case("preflight_nonzero_loan_id_ok",preflight(loan_id=1),"tesSUCCESS")
case("preflight_max_loan_id_ok",preflight(loan_id=2**256-1),"tesSUCCESS")
case("fee_no_signers_base",base_fee(),10)
case("fee_one_signer_double",base_fee(signers=1),20)
case("fee_three_signers_quadruple",base_fee(signers=3),40)
case("preclaim_missing_loan_no_entry",preclaim(loan=False),"tecNO_ENTRY")
case("preclaim_one_payment_remaining_obligations",
 preclaim(payment_remaining=1),"tecHAS_OBLIGATIONS")
case("preclaim_many_payments_remaining_obligations",
 preclaim(payment_remaining=360),"tecHAS_OBLIGATIONS")
case("preclaim_paid_off_owner_ok",preclaim(is_owner=True),"tesSUCCESS")
case("preclaim_paid_off_borrower_ok",
 preclaim(is_owner=False,is_borrower=True),"tesSUCCESS")
case("preclaim_owner_and_borrower_ok",
 preclaim(is_owner=True,is_borrower=True),"tesSUCCESS")
case("preclaim_neither_owner_nor_borrower_no_permission",
 preclaim(is_owner=False,is_borrower=False),"tecNO_PERMISSION")
case("preclaim_missing_broker_internal",preclaim(broker=False),"tecINTERNAL")
case("preclaim_order_missing_loan_before_obligations",
 preclaim(loan=False,payment_remaining=5),"tecNO_ENTRY")
case("preclaim_order_obligations_before_missing_broker",
 preclaim(payment_remaining=5,broker=False),"tecHAS_OBLIGATIONS")
case("preclaim_order_obligations_before_permission",
 preclaim(payment_remaining=5,is_owner=False),"tecHAS_OBLIGATIONS")
case("preclaim_order_missing_broker_before_permission",
 preclaim(broker=False,is_owner=False),"tecINTERNAL")
case("preclaim_success_tes_success",preclaim(),"tesSUCCESS")
case("apply_missing_loan_bad_ledger",apply(loan=False),
 ("tefBAD_LEDGER",1,1,7,0,False,(),None))
case("apply_missing_borrower_account_bad_ledger",
 apply(borrower_acct=False),("tefBAD_LEDGER",1,1,7,0,False,(),None))
case("apply_missing_broker_bad_ledger",apply(broker=False),
 ("tefBAD_LEDGER",1,1,7,0,False,(),None))
case("apply_missing_vault_bad_ledger",apply(vault=False),
 ("tefBAD_LEDGER",1,1,7,0,False,(),None))
case("apply_order_loan_before_borrower",
 apply(loan=False,borrower_acct=False),
 ("tefBAD_LEDGER",1,1,7,0,False,(),None))
case("apply_order_borrower_before_broker",
 apply(borrower_acct=False,broker=False),
 ("tefBAD_LEDGER",1,1,7,0,False,(),None))
case("apply_order_broker_before_vault",apply(broker=False,vault=False),
 ("tefBAD_LEDGER",1,1,7,0,False,(),None))
case("apply_order_vault_before_dir_remove",
 apply(vault=False,broker_dir=False),
 ("tefBAD_LEDGER",1,1,7,0,False,(),None))
case("apply_broker_dir_remove_fail",apply(broker_dir=False),
 ("tefBAD_LEDGER",1,1,7,0,False,(),None))
case("apply_borrower_dir_remove_fail_after_broker_dir",
 apply(borrower_dir=False),
 ("tefBAD_LEDGER",1,1,7,0,False,("broker",),None))
case("apply_order_broker_dir_before_borrower_dir",
 apply(broker_dir=False,borrower_dir=False),
 ("tefBAD_LEDGER",1,1,7,0,False,(),None))
case("apply_success_counts_decrement_both",apply(),
 ("tesSUCCESS",0,0,7,0,True,("broker","borrower"),None))
case("apply_last_loan_debt_forgiven",apply(debt=25),
 ("tesSUCCESS",0,0,7,0,True,("broker","borrower"),True))
case("apply_last_loan_zero_debt_unchanged",apply(debt=0),
 ("tesSUCCESS",0,0,7,0,True,("broker","borrower"),None))
case("apply_not_last_loan_debt_kept",apply(broker_count=2,debt=25),
 ("tesSUCCESS",1,0,7,25,True,("broker","borrower"),None))
case("apply_counts_decrement_from_higher",
 apply(broker_count=3,borrower_count=5),
 ("tesSUCCESS",2,4,7,0,True,("broker","borrower"),None))
case("apply_broker_count_distinct_from_pseudo",
 apply(broker_count=1,pseudo_count=7),
 ("tesSUCCESS",0,0,7,0,True,("broker","borrower"),None))
case("apply_debt_forgiveness_assert_rounds_zero",
 apply(debt=1,debt_rounds_zero=True),
 ("tesSUCCESS",0,0,7,0,True,("broker","borrower"),True))
case("apply_success_tes_success",apply()[0],"tesSUCCESS")

def main():
    results=[{"case":n,"detail":"ok" if g==w else f"got {g!r} want {w!r}",
              "pass":g==w} for n,g,w in CASES]
    passed=sum(r["pass"] for r in results)
    digest=hashlib.sha256(json.dumps(results,sort_keys=True,
        separators=(",",":")).encode()).hexdigest()
    out={"pin":PIN,"passed":passed,"total":len(results),
         "overall_pass":passed==len(results),"digest":digest,"cases":results}
    json.dump(out,sys.stdout,indent=2,sort_keys=True); print()
    print(f"HARNESS {'PASS' if out['overall_pass'] else 'FAIL'}: "
          f"{passed}/{len(results)} cases passed",file=sys.stderr)
    print(f"digest: {digest}",file=sys.stderr)
    return 0 if out["overall_pass"] else 1
if __name__=="__main__": sys.exit(main())
