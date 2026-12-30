# Surgical-autonomy authority — synthetic challenge kit

**Status:** synthetic public evidence fixture, 2026-12-30. Built to accompany the
perspective whitepaper [Authority evidence for surgical task autonomy](../whitepapers/surgical-autonomy-authority-evidence.md).
It is **not** a real patient, hospital, surgeon, manufacturer or regulator
record; not clinical guidance, treatment authorization, regulatory clearance,
safety certification, legal finding or liability allocation. All keys, people,
organisations, procedures, dates and identifiers are fictional TEST ONLY data.

The fixture exercises the `surgical-autonomy-authority` candidate pack through
the real signing/verification path: case → session → pre-AI commitment →
evidence → advisory AI output → chair draft → transcript → signature → receipt
document. The tampered twin rewrites the rationale and canonical string
consistently, so the payload is internally coherent but unsigned; the verifier
must reject it at `CDO hash`.

## The 60-second test

Open `verify_cdr_standalone.html` in a browser and load
`sa-01-valid-task-authorization.json`: **DECISION INTEGRITY: VALID**, with
**Signed mandate** under Passed. Then load `sa-02-tampered-rationale.json`:
**INVALID**, failing at `CDO hash`.

Or from the repository root:

```sh
python verifier/verify_cdr.py challenge-kit-surgical-autonomy/sa-01-valid-task-authorization.json
python verifier/verify_cdr.py challenge-kit-surgical-autonomy/sa-02-tampered-rationale.json
cd challenge-kit-surgical-autonomy && shasum -a 256 -c CHECKSUMS.sha256
```

Expected results are recorded in `expected/expected-results.json`. The
receipt binds a signed institutional mandate; verify with the current
`verifier/verify_cdr.py` (which also ships `verify_mandate.py`).

## What the fixture records

Synthetic scenario OR-2026-014: an autonomous suturing step pauses on a
tissue-tracking confidence drop and asks the surgeon for confirmation.

- **Pre-AI commitment:** surgeon's initial plan — confirm displayed
  tissue-tracking state and institutional enablement scope before resuming;
  hand back if unclear.
- **Evidence:** E1 synthetic OR case summary; E2 institutional enablement
  policy RS-2026.4; E3 device label/change plan v2.4.1; E4 prior safety review
  on v2.3 `retrieved_but_excluded` (retrieved after the advisory AI output;
  not placed in its context).
- **Advisory AI output:** recommend resuming the suturing step under direct
  surgeon console supervision; `pause_confirmation_review` policy recorded.
- **Human decision:** surgeon approves continuation under direct console
  supervision, with **action-axis rights** (enablement, invocation,
  supervision/interruption, accountability), **learning-axis rights**
  (contribution, adoption/version pin, update authority, stewardship) and
  **authority chain** (regulatory basis, institutional policy, credentialing,
  patient consent reference, displayed-terms hash, executor-confirmation
  reference) recorded in the signed CDO.
- **Signed mandate:** Example Hospital Surgical Governance Committee authorises
  the surgeon's write scope for supervised task confirmation; signing key is
  distinct from the chair and platform keys.
- **Temporal ordering:** pre-AI commitment < evidence captured < AI output <
  human decision < attestation; version-chain `signed_at` present.

## What it proves

- The receipt bytes are unchanged since the embedded chair key signed them;
  the tampered rationale fails at `CDO hash`.
- The embedded key produced the signature; the signed mandate envelope is
  intact, signed, unrevoked and bound to the record; signing occurred inside
  the mandate window.
- Pre-AI commitment, evidence snapshot/entries, AI provenance, transcript and
  record binding are present and ordered.
- A third party can verify offline without trusting PersonaVault (identity is
  `UNPROVEN` without a signer anchor, as on the other kits).

## What it does not prove

- That the surgical task was safe, clinically appropriate or correctly
  performed; that the policy, device label, guideline or protocol is sound.
- That the model actually used the recorded prompt or model version at
  runtime, or that the system truly enforced the task/enablement limits.
- That the displayed terms were understood, that the human read them, or that
  a tap/prompt is meaningful comprehension (exposure, not attention).
- That the institution, surgeon or manufacturer is legally liable, or that any
  FDA/ISO/clinical/regulatory requirement is satisfied.
- That the signer key belongs to the named surgeon without a signer anchor.
- That real hospital or robot integration exists; the only source connection
  is a synthetic receipt fixture.

## Files

| File | Role |
|---|---|
| `sa-01-valid-task-authorization.json` | Valid synthetic signed decision receipt |
| `sa-02-tampered-rationale.json` | Coherent unsigned rewrite; must fail at CDO hash |
| `verify_cdr_standalone.html` | Offline browser verifier; no network or external assets |
| `keys/*.pub.b64`, `keys/README.md` | TEST ONLY public keys and mandate-issuer comparison |
| `expected/expected-results.json` | Pre-written expected verdicts and narrative assertions |
| `UNSIGNED_SURFACE.md` | Fields outside the signed payload and deliberate non-signatures |
| `CHECKSUMS.sha256` | SHA-256 hashes for the frozen kit files |

## Provenance

Generated by the private implementation's real case → session → pre-AI
commitment → evidence → AI output → chair draft → transcript → sign → receipt
path, with a frozen clock, deterministic identifiers and TEST ONLY Ed25519
keys. Private keys are derived from public test seeds in the private
implementation test; this is not a production record. Regeneration is a
deterministic developer test in the private implementation repository.

The cited external white paper and regulatory references are context, not an
endorsement of this fixture or of PersonaVault.
