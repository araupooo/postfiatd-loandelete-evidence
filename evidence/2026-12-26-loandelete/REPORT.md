# Postfiatd LoanDelete evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd or
observe a ledger. [ESTIMASI] Worked fee/count/debt numbers
use synthetic inputs, labelled where they appear.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. LoanDelete.cpp/.h are
transactor-detail files unless pathed.

## A1. Transactor, format, flags, feature gate

[FAKTA] `ttLOAN_DELETE` is transaction type 81, delegatable,
gated on `featureLendingProtocol`, with `noPriv` privileges
and a single required field, `sfLoanID`
(`include/xrpl/protocol/detail/transactions.macro:1049-1054`).
The class derives from `Transactor`, uses a `Normal`
consequences factory, and declares only
`checkExtraFeatures`, `preflight`, `preclaim`, and
`doApply` — no `getFlagsMask` and no `calculateBaseFee`
override (`LoanDelete.h:8-27`).
[FAKTA] `checkExtraFeatures` delegates to
`checkLendingProtocolDependencies` (`LoanDelete.cpp:9-13`),
which requires `featureSingleAssetVault` and
`VaultCreate::checkExtraFeatures`
(`src/xrpld/app/misc/detail/LendingHelpers.cpp:8-12`); the
latter requires `featureMPTokensV1`, and
`featurePermissionedDomains` only when `sfDomainID` is
present (`VaultCreate.cpp:40-50`) — a field the LoanDelete
format does not carry (macro:1049-1054). [ANALISIS] The
effective feature gate is therefore lending protocol plus
single-asset-vault plus MPTokensV1.
[FAKTA] With no specific flags defined for LoanDelete and
no mask override, the default mask `tfUniversalMask`
applies (`Transactor.cpp:302-306`), where the universal
flags are `tfFullyCanonicalSig` 0x80000000 and
`tfInnerBatchTxn` 0x40000000
(`include/xrpl/protocol/TxFlags.h:60-63`); any other flag
bit fails generic preflight with `temINVALID_FLAG`
(`Transactor.cpp:87-93`). The loan object is `ltLOAN`
0x0089, carrying required `sfOwnerNode`,
`sfLoanBrokerNode`, `sfLoanBrokerID`, and `sfBorrower`
(`include/xrpl/protocol/detail/ledger_entries.macro:559-566`)
and defaulted `sfPaymentRemaining`
(`ledger_entries.macro:628`), documented as reaching 0
when the loan is paid off (`ledger_entries.macro:583-585`).

## A2. Preflight and base fee

[FAKTA] Specific preflight has exactly one check: a zero
`sfLoanID` returns `temINVALID`; anything else returns
`tesSUCCESS` (`LoanDelete.cpp:15-22`). [ANALISIS] Preflight
does not check that the loan exists, is paid off, or that
the sender is entitled to delete it; those are preclaim
concerns (A3).
[FAKTA] With no fee override (A1), the default base fee is
the ledger base fee plus one further base fee per signer
(`Transactor.cpp:330-345`). [ESTIMASI] Synthetic example:
base fee 10 costs 10 unsigned, 20 with one signer, 40
with three signers. [ANALISIS] Nothing in LoanDelete
scales the fee by loan size, remaining payments, or debt.

## A3. Preclaim

[FAKTA] Preclaim checks, in source order: a missing loan
returns `tecNO_ENTRY` (140) (`LoanDelete.cpp:32-37`;
`include/xrpl/protocol/TER.h:306`); a loan with
`sfPaymentRemaining` above 0 — an active loan — returns
`tecHAS_OBLIGATIONS` (151) (`LoanDelete.cpp:38-42`;
`TER.h:317`); a missing loan broker, commented impossible,
returns `tecINTERNAL` (144) (`LoanDelete.cpp:44-50`;
`TER.h:310`); and a sender who is neither the broker
owner nor the loan borrower returns `tecNO_PERMISSION`
(139) (`LoanDelete.cpp:51-57`; `TER.h:305`). Success
returns `tesSUCCESS` (`LoanDelete.cpp:59`).
[ANALISIS] Ordering consequences, modelled in the
harness: existence beats obligations, obligations beat
both the missing-broker impossibility and the permission
check, and the missing-broker check beats permission —
so an unauthorized sender probing an active loan learns
`tecHAS_OBLIGATIONS`, not `tecNO_PERMISSION`. Either the
broker owner or the borrower alone may delete a paid-off
loan; no consent from the other party is checked.
[FAKTA] Preclaim does not inspect principal outstanding,
total value outstanding, debt, freeze, or authorization
state — `sfPaymentRemaining` is the sole paid-off test
(`LoanDelete.cpp:38-42`).

## A4. Apply: re-peek, directory removal, erase

[FAKTA] `doApply` re-peeks, in order, the loan, the
borrower account, the loan broker, and the vault; any
missing returns `tefBAD_LEDGER`, each marked
coverage-excluded (`LoanDelete.cpp:68-86`;
`TER.h:170`). It then removes the loan ID from the
broker pseudo-account's owner directory (keyed by
`sfLoanBrokerNode`) and from the borrower's owner
directory (keyed by `sfOwnerNode`); either `dirRemove`
failure likewise returns `tefBAD_LEDGER`
(`LoanDelete.cpp:88-101`). Only after both removals does
it erase the loan object (`LoanDelete.cpp:103-104`).
[ANALISIS] The broker directory is cleaned before the
borrower's, so a borrower-directory failure occurs after
the broker-side removal has already been made in the
apply view; whether that partial change is discarded
with the failed transaction is generic apply machinery,
unproven by this pack.

## A5. Apply: owner counts and debt forgiveness

[FAKTA] The broker's owner count is decremented by one;
the comment states it counts outstanding loans only and
is distinct from the broker pseudo-account's owner count
(`LoanDelete.cpp:106-109`). If that decrement reaches
zero and `sfDebtTotal` is non-zero, the remaining debt
is forgiven — set to 0 — because, per the comment, there
is no other way to pay it back (`LoanDelete.cpp:110-127`).
An `XRPL_ASSERT_PARTS` records the expectation that such
residual debt rounds to zero at the vault asset scale
(`LoanDelete.cpp:117-124`); the zeroing itself is
unconditional once reached (`LoanDelete.cpp:125`).
[FAKTA] The borrower's owner count is then decremented
by one (`LoanDelete.cpp:128-129`), `associateAsset` is
called on loan, broker, and vault as a stated no-op
safety measure (`LoanDelete.cpp:131-134`), and success
returns `tesSUCCESS` (`LoanDelete.cpp:136`).
[ESTIMASI] Synthetic examples: broker count 1 with debt
25 ends at count 0, debt 0; broker count 2 with debt 25
ends at count 1, debt still 25; the pseudo-account count
is untouched in both. [ANALISIS] Debt is forgiven only
on deletion of the broker's last loan, never partially,
and no funds move in LoanDelete — there is no payment,
refund, cover, or vault-balance leg anywhere in
`doApply` (`LoanDelete.cpp:62-137`).

## A6. Result codes and negative cases

[FAKTA] Malformed/gated: `temINVALID` (zero LoanID),
`temINVALID_FLAG` (any non-universal flag bit), and the
feature gate of A1 (A1, A2). Claimable: `tecNO_ENTRY`,
`tecHAS_OBLIGATIONS`, `tecINTERNAL` (missing broker),
`tecNO_PERMISSION` (A3). Apply: `tefBAD_LEDGER` for every
missing-object and directory-removal impossibility (A4).
Success is `tesSUCCESS` (A3, A5).
[ANALISIS] Negative space: LoanDelete never checks that
principal or value outstanding is zero beyond
`sfPaymentRemaining`; never requires both parties'
consent; never moves funds or adjusts vault assets,
cover, or the pseudo-account owner count; and never
deletes an active loan, even for the broker owner. A
paid-off loan whose broker still carries residual debt
is deletable, and deleting the last such loan silently
forgives that debt (A5).

## A7. Limitations

- The harness is a synthetic branch model of the cited
  lines; it does not execute postfiatd, observe a
  ledger, or prove `dirRemove`, `adjustOwnerCount`,
  `associateAsset`, `roundToAsset`, or the generic
  feature/flag/fee machinery internals.
- Fee, count, and debt examples are synthetic inputs
  exercising the cited formulas, not observed values.
- Coverage-excluded impossibility branches are modelled
  as written; their unreachability is not proven here.
- The feature-versus-flag pipeline order and the fate of
  partial apply-view changes on `tefBAD_LEDGER` are not
  modelled; no harness case combines those failures.
