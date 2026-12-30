# Surgical-autonomy authority challenge kit

**Status:** synthetic public evidence fixture v2, 2026-12-31. Built for the
unvalidated surgical task-autonomy candidate vertical and described in the
[whitepaper](../whitepapers/surgical-autonomy-authority-evidence.md). It is not a real
patient record, clinical guidance, regulatory clearance, safety certification,
legal finding or liability allocation. All keys, people, organisations,
procedures and identifiers are TEST ONLY/fictional.

The fixture exercises the `surgical-autonomy-authority` pack and the real
signing/verification path: case → session → pre-AI commitment → evidence →
advisory AI output → chair draft → transcript → signature → receipt document.
The tampered twin rewrites the rationale and canonical string consistently, so
the payload is internally coherent but unsigned; the verifier must reject it at
`CDO hash`.

## The 60-second test

Open `verify_cdr_standalone.html` in a browser and load
`sa-01-valid-task-authorization.json`: **DECISION INTEGRITY: VALID**, with
**Signed mandate** under Passed. Then load `sa-02-tampered-rationale.json`:
**INVALID**, failing at `CDO hash`.

Or from the repo root:

```bash
python verifier/verify_cdr.py challenge-kit-surgical-autonomy/sa-01-valid-task-authorization.json
python verifier/verify_cdr.py challenge-kit-surgical-autonomy/sa-02-tampered-rationale.json
```

Expected results are recorded in `expected/expected-results.json`; the
generator/verifier test is `tests/test_surgical_autonomy_challenge_kit.py`.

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

- `sa-01-valid-task-authorization.json` — valid synthetic signed decision.
- `sa-02-tampered-rationale.json` — coherent unsigned rewrite; must fail.
- `verify_cdr_standalone.html` — offline browser verifier (domain-neutral copy
  of the current standalone verifier).
- `keys/*.pub.b64`, `keys/README.md` — TEST ONLY public keys and how to compare
  the mandate issuer with the chair/platform keys.
- `expected/expected-results.json` — pre-written expected verdicts/narrative.
- `UNSIGNED_SURFACE.md` — fields outside the signed payload and deliberate
  non-signatures.

Regenerate:

```bash
REGENERATE_SURGICAL_KIT=1 bash scripts/test.sh tests/test_surgical_autonomy_challenge_kit.py::test_generate_surgical_fixtures
bash scripts/test.sh tests/test_surgical_autonomy_challenge_kit.py
```
