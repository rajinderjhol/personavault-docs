# Receipt quality specification — v1

**Status:** working specification for status projection and verification reports.
It complements the CDR verification checks and the claim registers; it is not a
clinical-validity, regulatory or legal-admissibility standard.

The independent review of the synthetic challenge fixture made one point the
design should keep: **a cryptographically valid record is not automatically a
complete or internally coherent record**. This specification separates the
four lifecycle states and the mandatory gates that must pass before a record
can be called `verified`.

## 1. Lifecycle statuses

The offline projection is implemented by `tools/receipt_status.py`
(`receipt_status.v1`).

| Status | Meaning | Trigger |
|---|---|---|
| `draft` | Not a completed signed record | Missing chair signature/attestation or human decision still `pending` |
| `blocked` | Cannot be relied on as a completed record | Integrity failure, governance authorization failure, missing evidence/consent/pre-AI gate, or placeholder human decision |
| `verified` | Integrity and mandatory gates passed | Verifier passes and no mandatory blockers remain |
| `superseded` | Historical record replaced by a later decision | Explicit `superseded_by` / superseded marker; history is retained |

`verified` is deliberately narrower than “the receipt verifies”: it includes the
mandatory governance and evidence gates below. `identity` remains a separate
verdict (`ANCHORED` only when a trusted signer anchor is supplied; otherwise
`UNPROVEN`). A verified synthetic fixture is not a clinical authorization.

## 2. Mandatory blockers

A record is `blocked` when any of these conditions is present:

1. **Integrity failure** — any verifier failure (hash, signature, PQ
   co-signature, transcript/record binding, required policy or schema check).
2. **Governance authorization failure** — missing attribution block, case
   pack authorization incomplete/missing, or a pack mismatch/unauthorized pack.
3. **Evidence failure** — no source document/policy/clinical record/guideline/
   precedent/context entry in `knowledge_state`, or entries present without a
   completeness attestation.
4. **Consent failure** — missing consent/legal-basis block, consent not active
   at decision, or a `fhir_consent` reference without `ref_id`/`ref_hash`.
5. **Pre-AI gate failure** — AI contribution present without a pre-AI
   assessment and commitment, or a commitment plan hash that does not match the
   recorded plan.
6. **Human decision failure** — approval still pending, or recommendation/plan
   missing or placeholder values (`test`, `todo`, `n/a`, etc.).
7. **Hybrid PQ policy failure** — a record declaring `policy_mode: hybrid`
   without a verified institutional ML-DSA co-signature.

Advisories (adequacy and completeness findings) are reported alongside the
status; they are review prompts, not silent blockers. New mandatory rules must
be added to both the Python tool and its tests.

## 3. What good looks like

The projection reports these structured areas for an independent reviewer:

- **Integrity & signatures** — Ed25519 chair verification, optional pure
  ML-DSA-65 / HashML-DSA-65 co-signature verification, hybrid policy mode,
  identity/assurance, passed/skipped checks and any failure.
- **Governance** — attribution pack list, pack hashes, case authorization
  completeness, mismatch flag, consent reference/status, pre-AI presence.
- **Human deliberation** — approval type, substantive recommendation/plan,
  participants, proposals, alternatives and dissent counts; deliberation metrics
  should reconcile with the recorded events (AI contribution count, roles,
  duration, ruling/dissent counts).
- **Evidence and structured intent** — source evidence entries, completeness
  attestation, and consistent `treatment_intent` / `decision_plan` /
  expected outcomes where the pack declares a treatment plan.
- **Advisories** — adequacy and completeness review findings.

## 4. Quality scoring — advisory, never above blockers

A quality score may rank records that are already `verified`; it must never
override a blocker. A future `receipt_quality.v1` model can use:

| Dimension | Suggested weight |
|---|---:|
| Evidence and completeness | 25% |
| Governance and authorization | 20% |
| Decision quality and human oversight | 20% |
| AI provenance and reproducibility | 15% |
| Consent and privacy | 10% |
| Cryptographic integrity and auditability | 10% |
| **Total** | **100%** |

The existing **DQI** in a CDO is a *documentation-quality* measure
(completeness, coherence, rationale depth, documented disagreement, temporal
integrity, knowledge adequacy) frozen in its own snapshot. It is not a clinical
quality, outcome or correctness score and does not make a receipt clinically
valid.

## 5. Verification report

`tools/receipt_status.py` produces a deterministic JSON report
(`receipt_status.v1`) with:

- `status`, `status_meaning`, `receipt_id`, `cdo_hash`, `source_sha256`,
  `superseded_by`;
- `verification`: `ran`, `valid`, `passed_checks`, `passed`, `skipped`,
  `failure`, `identity`, `anchor_supplied`, `assurance_level`,
  `policy_version`, `chair_signature`, `pq_co_signature`;
- `governance`, `blockers`, `advisories`, `limits`, `report_tool`.

For a human-readable view use `tools/cdr_report.py`; it is the same offline
verifier and now shows receipt status, chair signature and PQ co-signature
result.

```bash
# JSON status report
python tools/receipt_status.py challenge-kit-v3/receipt-valid.json \
  -o verification-report.json

# Text summary (exit 0 only when status is verified)
python tools/receipt_status.py challenge-kit-v3/receipt-valid.json --text

# Human-readable HTML report
python tools/cdr_report.py challenge-kit-v3/receipt-valid.json \
  -o verification-report.html
```

A generated report is reproducible evidence from the shipped verifier, not an
independent third-party opinion. An external reviewer should run the command
against the receipt bytes and pinned verifier/checksum themselves.

## 6. Limits

- A verifier proves integrity, signatures and declared bindings; it does not
  prove clinical correctness, evidence truth, execution, admissibility or
  regulatory compliance.
- Identity is `UNPROVEN` without a trusted signer anchor; an embedded key is
  checked but not institutionally enrolled.
- Browser verifiers fail closed on ML-DSA; use the Python verifier for PQ
  co-signatures.
- Synthetic fixtures, synthetic consent and synthetic source documents must be
  labelled as such and never presented as real patient evidence.
