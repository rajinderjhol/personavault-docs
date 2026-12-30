# Unsigned surface of the learning-authority challenge kit

This is a synthetic evidence fixture, not clinical guidance, regulatory
clearance, safety certification, legal finding or liability allocation.

## Fields outside the signed payload

| Field | Where | Covered by | Why it may be unsigned | Verifier behaviour |
|---|---|---|---|---|
| `flags` | top-level | nothing | Display metadata | not read |
| `receipt.environment_id` | top-level | nothing | Routing scope only; signed value is in CDO/system receipt | cross-checked against CDO |
| `mandate.revoked` | top-level `mandate` wrapper | nothing | Unsigned display flag; signed revocation statement is separate/optional | warn, do not fail |
| `verification.instructions` | top-level | nothing | Human-facing text | not read |
| `issued_at` | top-level | nothing | Presentation metadata; signed times are `decided_at`/`attested_at` | not used for integrity |
| `schema_version` (top-level) | top-level | nothing | Presentation metadata; signed version is in CDO | not used for integrity |

## Fields inside signed structures

All of `cdo_payload`, including the `learning_axis_rights`, `action_axis_rights`,
`authority_chain` and `decision_details` fields, is covered by the CDO hash,
chair signature, platform system-receipt signature or mandate signature.
Mutations to signed structures must be rejected. The learning-axis fields are
declared/signed data; the verifier checks their byte integrity, not whether a
real fleet enforced them.

## Deliberate non-signatures

- Embedded public keys are not a trust anchor; identity is `UNPROVEN` without
  an anchor supplied out of band.
- Ed25519 signatures are deterministic; fixture regeneration proves
  reproducibility, not correctness.
- Displayed-terms hash and executor/change-ticket reference are signed
  declarations, not independent proof of what was displayed or executed.

## What the verifier deliberately does not check

Clinical/task safety, update correctness, device/fleet enforcement, regulatory
compliance, legal liability, real-world authority, or human understanding and
competence.
