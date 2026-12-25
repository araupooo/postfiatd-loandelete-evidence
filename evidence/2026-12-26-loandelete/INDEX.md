# Claim index — LoanDelete

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. LoanDelete.cpp/.h are transactor-detail
files unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttLOAN_DELETE=81 delegatable noPriv, LoanID required (A1) | transactions.macro:1049-1054; tx_format_type81_delegatable_required_loanid | format | verified |
| Loan object ltLOAN 0x0089 (A1) | ledger_entries.macro:559; loan_object_lt_loan_0x0089 | 0x0089 | verified |
| Feature deps all on (A1) | LoanDelete.cpp:9-13; LendingHelpers.cpp:8-12; feature_deps_all_on_ok | tesSUCCESS | verified |
| Lending protocol off (A1) | transactions.macro:1051; feature_lending_off_disabled | temDISABLED | verified |
| SingleAssetVault off (A1) | LendingHelpers.cpp:10-11; feature_single_asset_vault_off_disabled | temDISABLED | verified |
| MPTokensV1 off (A1) | VaultCreate.cpp:42-43; feature_mpt_off_disabled | temDISABLED | verified |
| No flags (A1) | Transactor.cpp:302-306; flags_none_ok | tesSUCCESS | verified |
| Canonical universal flag (A1) | TxFlags.h:60-63; flags_canonical_universal_ok | tesSUCCESS | verified |
| Inner-batch universal mask (A1) | TxFlags.h:61-63; flags_inner_batch_universal_mask_ok | tesSUCCESS | verified |
| Specific flag bit (A1) | Transactor.cpp:87-93; flags_specific_bit_invalid | temINVALID_FLAG | verified |
| Low flag bit (A1) | Transactor.cpp:87-93; flags_low_bit_invalid | temINVALID_FLAG | verified |
| Universal plus specific bit (A1) | TxFlags.h:62-63; flags_universal_plus_specific_invalid | temINVALID_FLAG | verified |
| Zero LoanID (A2) | LoanDelete.cpp:18-19; preflight_zero_loan_id_invalid | temINVALID | verified |
| Nonzero LoanID (A2) | LoanDelete.cpp:18-21; preflight_nonzero_loan_id_ok | tesSUCCESS | verified |
| Max LoanID boundary (A2) | LoanDelete.cpp:18-21; preflight_max_loan_id_ok | tesSUCCESS | verified |
| Base fee no signers (A2) | Transactor.cpp:330-345; fee_no_signers_base | 10 | verified |
| Base fee one signer (A2) | Transactor.cpp:338-345; fee_one_signer_double | 20 | verified |
| Base fee three signers (A2) | Transactor.cpp:342-345; fee_three_signers_quadruple | 40 | verified |
| Missing loan (A3) | LoanDelete.cpp:32-37; TER.h:306; preclaim_missing_loan_no_entry | tecNO_ENTRY | verified |
| One payment remaining (A3) | LoanDelete.cpp:38-42; TER.h:317; preclaim_one_payment_remaining_obligations | tecHAS_OBLIGATIONS | verified |
| Many payments remaining (A3) | LoanDelete.cpp:38-42; preclaim_many_payments_remaining_obligations | tecHAS_OBLIGATIONS | verified |
| Paid off, broker owner (A3) | LoanDelete.cpp:51-59; preclaim_paid_off_owner_ok | tesSUCCESS | verified |
| Paid off, borrower (A3) | LoanDelete.cpp:51-59; preclaim_paid_off_borrower_ok | tesSUCCESS | verified |
| Paid off, owner and borrower (A3) | LoanDelete.cpp:51-59; preclaim_owner_and_borrower_ok | tesSUCCESS | verified |
| Neither owner nor borrower (A3) | LoanDelete.cpp:51-57; TER.h:305; preclaim_neither_owner_nor_borrower_no_permission | tecNO_PERMISSION | verified |
| Missing broker (A3) | LoanDelete.cpp:44-50; TER.h:310; preclaim_missing_broker_internal | tecINTERNAL | verified |
| Order missing loan before obligations (A3) | LoanDelete.cpp:32-42; preclaim_order_missing_loan_before_obligations | tecNO_ENTRY | verified |
| Order obligations before missing broker (A3) | LoanDelete.cpp:38-50; preclaim_order_obligations_before_missing_broker | tecHAS_OBLIGATIONS | verified |
| Order obligations before permission (A3) | LoanDelete.cpp:38-57; preclaim_order_obligations_before_permission | tecHAS_OBLIGATIONS | verified |
| Order missing broker before permission (A3) | LoanDelete.cpp:44-57; preclaim_order_missing_broker_before_permission | tecINTERNAL | verified |
| Preclaim success (A3) | LoanDelete.cpp:59; preclaim_success_tes_success | tesSUCCESS | verified |
| Apply missing loan (A4) | LoanDelete.cpp:69-71; apply_missing_loan_bad_ledger | tefBAD_LEDGER | verified |
| Apply missing borrower account (A4) | LoanDelete.cpp:72-75; apply_missing_borrower_account_bad_ledger | tefBAD_LEDGER | verified |
| Apply missing broker (A4) | LoanDelete.cpp:77-80; apply_missing_broker_bad_ledger | tefBAD_LEDGER | verified |
| Apply missing vault (A4) | LoanDelete.cpp:83-86; apply_missing_vault_bad_ledger | tefBAD_LEDGER | verified |
| Order loan before borrower (A4) | LoanDelete.cpp:69-75; apply_order_loan_before_borrower | tefBAD_LEDGER | verified |
| Order borrower before broker (A4) | LoanDelete.cpp:72-80; apply_order_borrower_before_broker | tefBAD_LEDGER | verified |
| Order broker before vault (A4) | LoanDelete.cpp:77-86; apply_order_broker_before_vault | tefBAD_LEDGER | verified |
| Order vault before dirRemove (A4) | LoanDelete.cpp:83-94; apply_order_vault_before_dir_remove | tefBAD_LEDGER | verified |
| Broker dirRemove fail (A4) | LoanDelete.cpp:88-94; apply_broker_dir_remove_fail | tefBAD_LEDGER, no dirs | verified |
| Borrower dirRemove fail (A4) | LoanDelete.cpp:95-101; apply_borrower_dir_remove_fail_after_broker_dir | tefBAD_LEDGER, broker dir removed | verified |
| Order broker dir before borrower dir (A4) | LoanDelete.cpp:88-101; apply_order_broker_dir_before_borrower_dir | tefBAD_LEDGER, no dirs | verified |
| Counts decrement both (A5) | LoanDelete.cpp:103-109,128-129; apply_success_counts_decrement_both | 1->0, 1->0 | verified |
| Last loan debt forgiven (A5) | LoanDelete.cpp:110-127; apply_last_loan_debt_forgiven | debt 25->0 | verified |
| Last loan zero debt (A5) | LoanDelete.cpp:112-116; apply_last_loan_zero_debt_unchanged | debt 0 | verified |
| Not last loan debt kept (A5) | LoanDelete.cpp:109-112; apply_not_last_loan_debt_kept | debt 25 kept | verified |
| Counts from higher (A5) | LoanDelete.cpp:109,129; apply_counts_decrement_from_higher | 3->2, 5->4 | verified |
| Broker count distinct from pseudo (A5) | LoanDelete.cpp:106-109; apply_broker_count_distinct_from_pseudo | pseudo unchanged | verified |
| Forgiveness rounds-to-zero assert (A5) | LoanDelete.cpp:117-125; apply_debt_forgiveness_assert_rounds_zero | assert ok, debt 0 | verified |
| Apply success (A5) | LoanDelete.cpp:131-136; apply_success_tes_success | tesSUCCESS | verified |
