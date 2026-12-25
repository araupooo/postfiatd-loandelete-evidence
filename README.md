# Postfiatd LoanDelete evidence pack

LoanDelete transactor rules at a pinned commit: transaction
format (type 81, delegatable, LoanID required, noPriv) and
lending-protocol dependency gate, universal-only flag mask,
preflight zero-ID check, default base fee with signer
scaling, preclaim existence, paid-off, missing-broker, and
owner-or-borrower permission checks in source order, apply
re-peek impossibilities, broker-then-borrower directory
removal, loan erase, broker/borrower owner-count
decrements, last-loan debt forgiveness, and result codes.
Evidence: `evidence/2026-12-26-loandelete/`
(REPORT.md, INDEX.md, harness/model.py,
scripts/verify-upstream-pin.sh, unedited logs,
MANIFEST.sha256, clean-clone transcript archived in repo;
the clean-clone check also runs in CI). CI: harness,
upstream pin, manifest, tamper detection, clean clone;
separate tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack: harness result and
digest, manifest and tamper checks, and clean-clone
evidence.
