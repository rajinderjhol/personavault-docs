# Assurance and trust boundaries

> **What this is:** a public, claim-bounded summary of what PersonaVault
> records/verifies, which evidence classes and result terms apply, and which
> trust dependencies remain external or unproven. It is not a certification, an
> external audit opinion, legal advice or a complete implementation inventory.
> `STATUS.md` wins on conflicts.

## Evidence classes (assigned by the verifier or authorised method, not the record author)

| Class | Meaning |
|---|---|
| **Declared** | An actor/system asserts something; not independently established |
| **Captured** | The system records that something was presented or occurred |
| **Cryptographically verified** | Integrity, signature or binding of record bytes was verified; external-world truth is not implied |
| **Externally anchored** | Claim checked against an independent supplied authority/registry/source |
| **Observed** | Behaviour observed under stated conditions |
| **Assessed** | An authorised assessor applied defined criteria to observed evidence |
| **Longitudinally validated** | Evidence repeated or tested over time/conditions |

Evidence class and result are orthogonal. A cryptographically verified
declaration remains a declaration about the external world.

## Claim results

`PASS` (specific named check/method succeeded), `FAIL`, `DECLARED_ONLY`,
`NOT_CHECKED`, `NOT_ASSESSED`, `MISSING`, `MISSING_TRUST_DEPENDENCY`,
`NOT_REQUIRED`, `NOT_APPLICABLE`. `PASS` always names its check, scope and
limits; it never means the decision, action or person is verified.

## Trust dependencies

| Dependency | Current public position |
|---|---|
| Signer identity | `UNPROVEN` unless a signer anchor is supplied and verified; the anchor is self-published, not an independent root of trust |
| Mandate / authority | Signed mandate envelope, binding and validity window are checkable; the issuer's real-world authority and scope validity against external law are not established by the record |
| Revocation | The unsigned `mandate.revoked` wrapper flag is display-only; signed revocation evidence is a separate optional input (signed revocation not demonstrated by the public kits) |
| Timestamps | Signed declarations unless externally anchored; no transparency log or trusted timestamp by default |
| Runtime AI provenance | Model/provider metadata is a declaration; runtime use of recorded prompt/model/version is not independently proven; a silent provider-side swap behind an unchanged checkpoint id cannot be detected |
| Execution confirmation | Attested record, not real-world execution; independent performer confirmation is required and remains a trust dependency |
| Human understanding / judgment / intervention / competence | `NOT_ASSESSED`; no assessment layer is implemented or claimed |
| Verifier implementation | Offline Python/browser verifiers are public and byte-level reproducible for frozen artifacts; private implementation has no external audit opinion |
| Regulatory / legal / insurance acceptance | Not claimed; no certification, admissibility, compliance or liability-allocation conclusion |

## Assessment layer (conditional, deferred)

Human judgment/capability assessment is a separately governed future extension.
PersonaVault is not an assessor, credentialing body or competence authority.
No employment, credentialing, competence-scoring, automated pass/fail, ranking
or adverse-action feature will be built or marketed before a real domain
partner, authorised assessor, validated method, and legal/privacy governance
exist.

## Related

- [Claim boundaries](claim-boundaries.md) · [Claim matrix](claim-matrix.md)
- [Human Oversight Evidence Gap whitepaper](../whitepapers/human-oversight-evidence-gap-2027.md)
- Public synthetic kits: `challenge-kit/`, `challenge-kit-v2/`, `challenge-kit-v3/`,
  `challenge-kit-insurance-v2/`, `challenge-kit-surgical-autonomy-v2/`,
  `challenge-kit-learning-authority/` (and the frozen v1 `challenge-kit-insurance/`, `challenge-kit-surgical-autonomy/`)
