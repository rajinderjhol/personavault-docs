# Independent Verifier Challenge Kit — v3 (hybrid PQ co-signature)

The hybrid-signature companion to the frozen v1 and v2 kits. It keeps the
same three-file adversarial shape: a valid signed receipt, its
one-character tampered twin, and a self-contained **offline** browser
verifier.

This fixture exercises the `pq_co_signature.v1` path: the chair signs the
CDO with Ed25519, and the institution adds a pure **ML-DSA-65**
co-signature over the same canonical CDO and CDO hash. The signed
`signature_requirements.v2` block declares `policy_mode: hybrid`,
`policy_suites: [ed25519, pure-ml-dsa-65]`, and `policy_require_both: true`.

## Fixture provenance — synthetic verifier test vector, not a clinical record

This receipt is synthetic test data. It is **not** a real patient record, a
clinical recommendation, a treatment authorization or a compliance
certificate. It exists to exercise the offline verifier: hashes, Ed25519
signature, pure ML-DSA-65 co-signature, tamper rejection and the optional
cdo.v2 checks.

The record is internally coherent for a synthetic oncology case and carries
a declared synthetic model (`synthetic-extractor-v1`), a synthetic source
document, authorized pack hashes, a synthetic consent reference, a recorded
mandate and acknowledged connectivity. The DQI score is a
**documentation-quality score** (completeness, coherence, rationale depth,
temporal integrity, knowledge adequacy), not a clinical quality, outcome or
correctness measure. A valid verifier result proves integrity and declared
provenance, not that any clinical decision is right.

The Ed25519 signature and ML-DSA co-signature are **two signatures, two
roles** — not a post-quantum chair signature. The fixture reports
`ASSURANCE: key_bound`; identity remains `UNPROVEN` without a supplied
signer anchor.

## Kit files

| File | Role |
|---|---|
| `receipt-valid.json` | Signed `cdo.v2` `cdr.v1` receipt, hybrid policy, chair Ed25519 + institution pure ML-DSA-65 co-signature |
| `receipt-tampered.json` | Same receipt with one changed character in the knowledge-state content hash |
| `verify_cdr_standalone.html` | Self-contained **offline** browser verifier; no external scripts, styles, fetches or network calls |
| `CHECKSUMS.sha256` | SHA-256 of the three files above |

## Verify the Python path

From the repository root:

```sh
python verifier/verify_cdr.py challenge-kit-v3/receipt-valid.json
# 27 checks: DECISION INTEGRITY: VALID; IDENTITY: UNPROVEN; ASSURANCE: key_bound
# includes: ✓ PQ co-signature (pure-ml-dsa-65)

python verifier/verify_cdr.py challenge-kit-v3/receipt-tampered.json
# exits non-zero at CDO hash

cd challenge-kit-v3 && shasum -a 256 -c CHECKSUMS.sha256
```

## Browser verifier — fails closed on PQ

The bundled standalone HTML is the current offline browser verifier. The
browser Web Crypto API used by this kit does not implement ML-DSA:
loading `receipt-valid.json` therefore **fails closed** at:

```
PQ co-signature — this verifier cannot check ML-DSA; use the Python verifier
```

That is intentional. Use the Python verifier for hybrid PQ receipts; do
not treat a browser pass as verification of the ML-DSA co-signature.

## What this kit checks

In addition to the v2 `cdo.v2` integrity, provenance, transcript, record,
DQI, attribution and signature-requirements checks, the Python verifier
checks:

- the institution `pq_co_signature` schema and role;
- that `signed_payload_hash` matches the CDO hash;
- that `key_bundle_sha256` matches the co-signer public key;
- that the canonical CDO hashes to the declared CDO hash;
- the pure ML-DSA-65 signature over the canonical CDO with the declared
  context; and
- that a receipt declaring `policy_mode: hybrid` carries a co-signature.

A tampered CDO fails at `CDO hash`; a tampered PQ signature fails at
`PQ co-signature`; a hybrid receipt with the co-signature removed fails
at `PQ co-signature`.

## What it does not prove

The same limits as v1/v2 apply: integrity and declared provenance, not
clinical or factual correctness, execution, completeness, signer identity
without a trusted anchor, or court admissibility. The synthetic case is
coherent but is not medical advice or evidence of clinical validity. It does not make the
chair signature post-quantum; the chair signs Ed25519 and the institution
co-signs with ML-DSA-65. Browser verification of ML-DSA is not available;
“post-quantum” is not claimed as verified in every verifier.

This kit is **frozen**. Do not edit its JSON or standalone HTML; new
checks require a new versioned kit.
