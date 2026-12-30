# Unsigned surface of the insurance challenge kit

Fields a mutation test may accept a change to, with the reason. Anything
accepted and **not** listed here is a bug. This kit is a synthetic evidence
fixture, not underwriting advice, insurance advice, regulatory compliance
evidence, legal finding or liability allocation.

## Fields outside the signed payload

| Field | Where | Covered by | Why it may be unsigned | Verifier behaviour |
|---|---|---|---|---|
| `flags` | top-level | nothing | Display metadata; no action depends on it today | not read |
| `receipt.environment_id` | top-level | nothing | Routing scope only; the signed value is in the CDO and the system receipt | cross-checked against the CDO |
| `mandate.revoked` | top-level `mandate` wrapper | nothing | The issuer's revocation statement is a separate signed input; the wrapper flag is display-only | warn, do not fail |
| `verification.instructions` | top-level | nothing | Human-facing text | not read |
| `issued_at` | top-level | nothing | Presentation metadata; the signed times are `decided_at` and `attested_at` | not used for integrity |
| `schema_version` (top-level) | top-level | nothing | Presentation metadata; the signed version is in the CDO | not used for integrity |

## Fields inside signed structures

These are covered by the CDO hash, the chair signature, the platform
system-receipt signature or the mandate signature. A mutation to any of
them must be **REJECTED**. In particular:

- everything under `cdo_payload`, including `cdo_payload.knowledge_state.entries[]`
  and the `insurance.v1` decision block, evidence entries, AI recommendation,
  human decision/oversight fields and transcript bindings;
- `cdo_payload_canonical` and `cdo_hash`;
- `attestation.signed_payload_hash`, `attestation.signature_b64`,
  `attestation.attested_at`;
- `system_receipt.body`, `system_receipt.body_canonical`,
  `system_receipt.signature`;
- `mandate.envelope` — envelope schema, payload schema, `payload_hash`,
  the Ed25519 signature and the validity window;
- `record.payload` when it equals `cdo_payload`;
- `chair.public_key_b64`, `chair.actor_id`, `chair.key_id`.

## Deliberate non-signatures

- Public keys embedded in the receipt are **not** a trust anchor. The kit
  publishes TEST ONLY keys for comparison; identity is `UNPROVEN` by design
  unless a signer anchor is supplied out of band.
- Ed25519 signatures are deterministic. Fixed inputs reproduce identical bytes;
  this proves reproducibility, not correctness.
- The insurance decision block is a projection over signed fields; the
  verifier checks its integrity as bytes, not whether the underwriting
  decision, authority limit or referral trigger was legally or commercially
  correct.

## What the verifier deliberately does not check

Underwriting correctness, insurance regulatory compliance, legal liability,
admissibility, fairness, profitability, model accuracy or key trust. This kit
adds no domain advisory that changes the integrity verdict.
