# Insurance Intelligence: a governed decision pack for underwriting, claims and renewal

**Version:** 1.1.0 · **Status:** released pack paper · **Date:** 2026-11-28

## Abstract

Insurance Intelligence is a PersonaVault Domain Intelligence Unit (DIU) that
governs how an underwriting, claims or renewal decision is recorded before it
is signed. The pack requires stated grounds, a bound rule or tariff version,
and an authority basis; it requires a human-oversight record only when an
automated high-impact decision is declared. Five block policies stop a record
that lacks those elements, and three behavioural conformance vectors prove the
rules fire narrowly. A signed decision record carries the declared fields, the
AI contribution and hash-bound case documents, and verifies offline. The paper
states what is proven and what is not: the pack does not establish underwriting
correctness, GDPR Article 22 compliance, enforcement of an authority limit by
the business, or acceptance by any supervisor, auditor or court.

## 1. What decision it governs

The pack governs decisions of three case types: `underwriting`, `claims` and
`renewal`. A named underwriter records a recommendation and must state:

- `grounds` — the reason for the decision;
- `rule_version` — the identifier and version of the underwriting rule, tariff
  or policy wording relied on;
- `authority_basis` — the mandate, delegated authority or approval under which
  the decision is made.

The chair form also carries `coverage_details` (coverage type, reserve amount,
authority limit, renewal decision, premium adjustment) and an optional nested
`article_22_human_oversight` block with reviewer id, review time, disposition
and basis. Both blocks are projected into the CDR's `decision_plan`.

The Article 22 block is **conditional**, not universal. The governance policy
`require_article22_oversight` fires only on the dedicated
`automated_high_impact` and `oversight_missing` signals. Declaring the field
is not a claim that Article 22 applies to the decision, still less that it was
satisfied.

## 2. What the pack declares

| Declaration | Content |
|---|---|
| Identity | `insurance-intelligence`, v1.1.0, `contract_version: 2` |
| Case types | `underwriting`, `claims`, `renewal` |
| UI | Subject: Policy; decision: Underwriting Decision; principal: Underwriter |
| Governance policies | Five block rules (grounds, named maker, rule version, authority, automated high-impact oversight), one flag rule and one dissent record rule |
| Signals | Nine domain signals plus eight narrow governance signals |
| Decision kinds | `underwriting_decision`, `claims_decision`, `renewal_decision`, `risk_flag`, `escalation`, `investigation` |
| Evidence rules | Policy and Claim require two independent sources with excerpts; Risk requires one |
| Retrieval corpora | FINMA insurance supervision, VAG/VVG, Solvency II, Swiss Insurance Association guidelines |
| Tool perimeter | `vault_search`, `recall_patterns`, `gmail.list_emails`, `gdocs.create_document`; denies `gmail.send_email`, `twilio.send_sms` |
| Actions | Retrieve the policy file; draft an internal underwriting note |
| Verifier requirements | Pre-AI plan and AI policies required where AI participates |
| Compliance frameworks | FINMA, Swiss VAG/VVG, Solvency II, nDSG, GDPR — declarations for evidence mapping, not conclusions |

All declared autonomy levels are `recommend`. The pack does not execute an
underwriting decision or send an outbound message.

## 3. What is proven

- **Contract:** `scripts/check_packs.py --strict --pack insurance` reports
  **0 errors**. The only remaining warning is that a pack is unsigned unless a
  signing key is configured — an honest build-time condition, not a defect.
- **Pack signature:** compiled with `PACK_SIGNING_KEY` configured,
  `tools/verify_pack.py` reports **`PACK INTEGRITY: VALID`** — signature schema,
  pack hash against sidecar, Ed25519 signature and signer key id.
- **Behaviour:** three conformance vectors call `evaluate_policies()` and
  assert outcomes:
  - a clean underwriting decision with grounds, maker, rule version and
    authority is not blocked;
  - a decision missing all four is blocked on all four counts;
  - an automated high-impact decision with no oversight record is blocked on
    the Article 22 rule **only**.
- **Decision plan projection:** a horizontal test proves `coverage_details`
  and `article_22_human_oversight` are projected from the chair's authored
  block into `decision_plan`.
- **Record path:** a signed-CDR test provisions an insurance case, commits the
  pre-AI assessment, authors the governed fields, signs with Ed25519, and runs
  `tools/verify_cdr.py`, which returns **`DECISION INTEGRITY: VALID`**. The
  signed record carries the grounds, rule version, authority basis and
  oversight disposition.
- **Claim discipline:** the repository claim lint passes with zero findings.

These are implementation proofs about integrity, sequence, declared policy
behaviour and attributed content. They are not proofs about the risk of the
account or the correctness of the price.

## 4. Regulatory evidence lens

[DECISION_EVIDENCE_LENS.md](../DECISION_EVIDENCE_LENS.md) maps the supervisory
question to the relevant field and proof for the NAIC Model Bulletin, FINMA
Guidance 08/2024, EU AI Act Annex III 5(c) and Article 26, and GDPR Article 22.
Every row states a boundary. In particular, the record can show the declared
human-oversight act; it cannot show that the oversight was meaningful, that a
Fundamental Rights Impact Assessment was performed, or that a supervisor
accepted the file.

## 5. Practitioner note and common failure pattern

**Practitioner note.** Insurance supervisors ask for documentation *evidencing*
the programme, traceability and reproducibility of model measurements, and the
degree of human involvement in the final decision. A registry entry answers
"which system is in use"; a signed decision record answers "what was committed
on this file, by whom, under which authority, and against which rule version".
The two are complements. This pack's value is the second question.

**Common failure pattern — the reconstructed underwriting file.** A decision
is bound, the note is tidied afterwards, and the rationale, rule version and
authority are filled in when the file is audited. The resulting narrative may
be coherent but no longer shows what was known at commitment time. The pack's
required fields and governance blocks are designed to make that reconstruction
visible. A second failure is treating the generic `AutomatedDecisionEngine`
service as evidence of Article 22 oversight: it logs a behaviour event and
trace steps, not a signed, pack-governed decision record.

## 6. What the pack does not claim

- It does not establish that an underwriting, claims or renewal decision was
  correct, fair, actuarially sound, or compliant with FINMA, VAG/VVG,
  Solvency II, nDSG, GDPR or any state insurance rule.
- It does not claim GDPR Article 22 compliance, sole-automation status, or any
  regulator's, auditor's or court's acceptance of the record.
- It does not enforce an authority limit at execution time. `authority_limit`
  and `authority_basis` are recorded and bound; the business process that
  enforces the limit is outside the pack.
- It does not replace an AI systems programme, a model inventory, model
  validation, independent review, log retention, or a Fundamental Rights
  Impact Assessment.
- It does not provide SSO/SAML, SOC 2 or ISO 27001 status, or external audit
  acceptance.
- It does not send email or messages, and it does not execute physical or
  financial action.

## 7. Reuse for another builder

The reusable pattern is a **conditional obligation bound into a signed
record**. The substrate owns pre-AI commitment, evidence hashing, signing and
offline verification. The pack owns:

1. the vocabulary of the decision and the chair form;
2. which fields are always required;
3. which obligation becomes required only under a declared condition — here,
   human oversight for automated high-impact decisions;
4. the narrow signals that fire the obligation without blocking every
   decision;
5. the authority artifact and the rule version;
6. the evidence semantics and verifier requirements that travel with the
   record.

A builder in another regulated domain can replace the vocabulary and the
condition without changing the verifier. That is the pack boundary: the same
receipt mechanism serves many professions while the meaning stays local.

## References

- CDR 1.0 specification: `protocols/cdr/v1/specification.md`
- Packs and DIUs: `enterprise/packs-and-dius.md`
- Claim boundaries: `references/claim-boundaries.md`
- Cross-regime lens: `diu-packs/DECISION_EVIDENCE_LENS.md`
- Conformance approach: `enterprise/conformance.md`
