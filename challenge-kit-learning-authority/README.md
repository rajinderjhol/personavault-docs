# Learning-authority challenge kit — synthetic update / adoption / rollback

**Status:** synthetic public evidence fixture, 2026-12-31. Built to close the
public demonstration gap for the candidate surgical-autonomy learning axis. It
is not a real patient, hospital, surgeon, manufacturer or regulator record; not
clinical guidance, regulatory clearance, safety certification, legal finding or
liability allocation. All keys, people, organisations, models, software
versions and identifiers are fictional TEST ONLY data.

The fixture exercises the `surgical-autonomy-authority` candidate pack through
the real signing/verification path: case → session → pre-AI commitment →
evidence → advisory AI output → chair draft → transcript → signature → receipt
document. The tampered twin keeps the payload internally coherent but unsigned;
the verifier must reject it at `CDO hash`.

## The 60-second test

Open `verify_cdr_standalone.html` in a browser and load
`lu-01-valid-update-pinning.json`: **DECISION INTEGRITY: VALID**, with
**Signed mandate** under Passed. Then load `lu-02-tampered-rationale.json`:
**INVALID**, failing at `CDO hash`.

Or from the repository root:

```sh
python verifier/verify_cdr.py challenge-kit-learning-authority/lu-01-valid-update-pinning.json
python verifier/verify_cdr.py challenge-kit-learning-authority/lu-02-tampered-rationale.json
cd challenge-kit-learning-authority && shasum -a 256 -c CHECKSUMS.sha256
```

The current public verifier reports **24 checks** on the valid fixture,
including `Signed mandate`, `Pre-AI commitment`, `Frozen DQI snapshot` and
`Legal floor`; the receipt-status projection reports `verified` with no
blockers. Expected results are in `expected/expected-results.json`.

## What the fixture records

Synthetic surgical-robot fleet update `FLEET-2026-014`: software `v3.1.0`
tissue-handling model update under change plan `PCCP-2026-11`.

- **Pre-AI commitment:** governance chair's view — do not adopt fleet-wide
  without local validation; default to pinning previous version `v2.4.1` if a
  post-market signal is relevant; quarantine pending validation if unclear.
- **Evidence:** E1 manufacturer change notice for v3.1.0; E2 institutional
  change-control policy RS-2026.4; E3 change plan PCCP-2026-11; E4 post-market
  signal report on v3.1.0 tissue handling, marked `retrieved_but_excluded`
  from the advisory AI context.
- **Advisory AI output:** recommend adopting v3.1.0 fleet-wide within the
  change plan; `update_adoption_review` recorded. The AI did not see E4.
- **Human decision:** governance chair rejects fleet-wide adoption:
  - `adoption_decision`: `pin_previous`
  - `version_pin`: `v2.4.1`
  - `contribution_consent`: `opt_in`
  - `update_authority`: Manufacturer Clinical/Regulatory Update Board under
    PCCP-2026-11
  - `stewardship`: local governance may quarantine; manufacturer may roll back
    the fleet; rollback trigger is a post-market signal
  - action-axis rights, authority chain, displayed-terms hash and
    executor/change-ticket confirmation reference are recorded in the signed
    CDO.
- **Signed mandate:** institutional surgical governance committee authorises
  the chair's write scope for local update adoption/pinning/quarantine under
  policy RS-2026.4; issuer key differs from chair and platform keys.
- **Temporal ordering:** pre-AI commitment < evidence captured < AI output <
  human decision < attestation; version-chain `signed_at` present.

## What it proves

- receipt bytes are unchanged since the embedded chair key signed them; the
  tampered rationale fails at `CDO hash`;
- embedded key signature, signed mandate envelope/binding/validity window,
  pre-AI commitment, evidence snapshot/exclusion, AI provenance, transcript
  and record binding are present and ordered;
- the signed CDO captures learning-axis rights — contribution, adoption/
  version pinning, update authority and stewardship/rollback — plus action-axis
  rights and authority chain on synthetic data;
- a third party can verify offline without trusting PersonaVault (identity is
  `UNPROVEN` without a signer anchor).

## What it does not prove

- that local pinning/quarantine was clinically or commercially correct; that
  the device label, change plan, policy, post-market signal or validation plan
  is sound;
- that the model actually used the recorded prompt/version at runtime, or that
  any real robot/fleet enforced the update, pin or rollback;
- that the displayed terms were understood or that the chair exercised
  independent judgment;
- that the signer key belongs to the named chair without an anchor;
- legal liability, insurance acceptance, FDA/ISO/clinical/regulatory
  compliance, or real hospital/robot/fleet integration.

## Files

| File | Role |
|---|---|
| `lu-01-valid-update-pinning.json` | Valid synthetic signed learning-authority decision receipt |
| `lu-02-tampered-rationale.json` | Coherent unsigned rewrite; must fail at CDO hash |
| `verify_cdr_standalone.html` | Offline browser verifier; no network/external assets |
| `keys/*.pub.b64`, `keys/README.md` | TEST ONLY public keys and mandate-issuer comparison |
| `expected/expected-results.json` | Pre-written expected verdicts and narrative assertions |
| `UNSIGNED_SURFACE.md` | Fields outside the signed payload and non-signatures |
| `CHECKSUMS.sha256` | SHA-256 hashes for the frozen kit files |

## Provenance

Generated by the private implementation's real case → session → pre-AI
commitment → evidence → AI output → chair draft → transcript → sign → receipt
path with a frozen clock, deterministic identifiers and TEST ONLY Ed25519 keys.
Not a production record. The kit is a generic synthetic demonstration, not
based on any institution's data.
