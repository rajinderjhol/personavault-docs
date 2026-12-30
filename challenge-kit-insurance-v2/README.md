# Insurance decision evidence — synthetic challenge kit v2

**Status:** synthetic public evidence fixture v2, 2026-12-31. Built to accompany the
perspective whitepaper [The Human Oversight Evidence Gap](../whitepapers/human-oversight-evidence-gap-2027.md).
It is **not** a real insurer, reinsurer, broker, policyholder or regulator
record; not underwriting advice, insurance advice, regulatory compliance
evidence, legal finding or liability allocation. All keys, people,
organisations, policies, filings and identifiers are fictional TEST ONLY data.

The fixture exercises the `insurance` pack through the real signing and
verification path: case → session → pre-AI commitment → evidence → advisory AI
output → chair draft → transcript → signature → receipt document. The tampered
twin keeps the payload internally coherent but unsigned; the verifier must
reject it at `CDO hash`.

## The 60-second test

Open `verify_cdr_standalone.html` in a browser and load
`underwriting-01-valid-override.json`: **DECISION INTEGRITY: VALID**, with
**Signed mandate** under Passed. Then load
`underwriting-02-tampered-rationale.json`: **INVALID**, failing at
`CDO hash`.

Or from the repository root:

```sh
python verifier/verify_cdr.py challenge-kit-insurance-v2/underwriting-01-valid-override.json
python verifier/verify_cdr.py challenge-kit-insurance-v2/underwriting-02-tampered-rationale.json
cd challenge-kit-insurance && shasum -a 256 -c CHECKSUMS.sha256
```

The current public verifier reports **26 checks** on the valid fixture,
including `Signed mandate`, `Pre-AI commitment`, `Frozen DQI snapshot` and
`Legal floor`; the receipt-status projection reports `verified` with no
blockers. The receipt binds a signed delegation mandate; verify with the
current `verifier/verify_cdr.py` (which also ships `verify_mandate.py`).

## What the fixture records

Synthetic specialty D&O underwriting referral `POL-2026-4471`:

- **Pre-AI commitment:** underwriter's initial view — refer for senior review;
  check litigation history and regulatory inquiries.
- **Evidence:** E1 broker submission pack; E2 insured's AI-governance
  questionnaire; E3 delegated underwriting authority DA-2026 (D&O, UK,
  GBP 5,000,000 max line, referral on regulatory inquiry); E4 public
  regulatory notice showing an inquiry the submission did not mention,
  marked `retrieved_but_excluded` from the advisory AI context.
- **Advisory AI output:** recommend binding at standard terms, line
  GBP 3,000,000; the referral policy was considered but not triggered because
  the notice was excluded from the AI's context.
- **Human decision:** underwriter rejects the AI recommendation and refers to
  the senior underwriting committee, excluding the line, citing E4, under
  delegated authority DA-2026; human-oversight fields record the disposition
  and basis.
- **Signed mandate:** Example Specialty Insurer Managing Agency authorises the
  underwriter's write scope; signing key is distinct from chair and platform
  keys.
- **Temporal ordering:** pre-AI commitment < evidence captured < AI output <
  human decision < attestation; version-chain `signed_at` present.

## What it proves

- The receipt bytes are unchanged since the embedded chair key signed them;
  the tampered rationale fails at `CDO hash`.
- The embedded key produced the signature; the signed mandate envelope is
  intact, signed, unrevoked and bound to the record; signing occurred inside
  the mandate window.
- Pre-AI commitment, evidence snapshot/entries, AI provenance, transcript,
  record binding and the declared insurance decision block are present and
  ordered.
- A third party can verify offline without trusting PersonaVault (identity is
  `UNPROVEN` without a signer anchor, as on the other kits).

## What it does not prove

- That the underwriting decision was correct, fair, profitable or consistent
  with the insurer's risk appetite or regulatory obligations.
- That the policy wording, delegated authority, referral trigger or guidance
  is lawful, complete or correctly interpreted.
- That the model actually used the recorded prompt/version at runtime, or that
  the insurer enforced the authority limit or referral rule outside this
  record.
- That the displayed/approved terms were understood, or that the human
  exercised independent judgment rather than approving a prompt.
- That a regulator, insurer, reinsurer or court accepts the record; no
  compliance, certification or liability allocation is claimed.
- That the signer key belongs to the named underwriter without a signer anchor.

## Files

| File | Role |
|---|---|
| `underwriting-01-valid-override.json` | Valid synthetic signed underwriting referral receipt |
| `underwriting-02-tampered-rationale.json` | Coherent unsigned rewrite; must fail at CDO hash |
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

**v2 note:** this regenerated fixture adds a substantive human-decision plan
and a knowledge-state completeness attestation so the record satisfies the
`receipt_status.v1` quality gates as well as raw integrity checks. The original
`challenge-kit-insurance/` v1 fixture remains frozen and unchanged; v2
supersedes it for new verification demonstrations. No real insurer, reinsurer,
broker, policyholder or regulator is named or endorsed. The kit is a generic
synthetic demonstration, not based on any institution's data.
