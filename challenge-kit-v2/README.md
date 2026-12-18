# Independent Verifier Challenge Kit — v2 (`cdo.v2`)

The `cdo.v2` companion to the frozen v1 [`challenge-kit/`](../challenge-kit/README.md).
It follows the same three-file adversarial shape: a valid signed `cdr.v2`
receipt, its one-character tampered twin, and a self-contained **offline**
browser verifier.

The v1 kit is the companion 18-check snapshot. This v2 kit exercises the
`cdo.v2` signature-requirements path and reports 26 checks with the current
verifier; the frozen v2 standalone HTML also reports 26 checks for this
fixture.

## Fixture provenance — adversarial test data, not a clinical record

This v2 fixture is a synthetic adversarial verifier test vector generated
from a pilot-acceptance test flow. It intentionally contains placeholder
test content (including the pre-AI plan, human decision fields such as
`recommendation`/`plan`, placeholder model identity and incomplete case
authorization/packs). Those fields are **not** a valid clinical decision or
treatment authorization and must not be interpreted as a product output.

Use this kit to test the verifier's hash, signature, tamper-rejection and
optional cdo.v2 checks. For a coherent hybrid PQ example see
[`../challenge-kit-v3/README.md`](../challenge-kit-v3/README.md). The DQI
score is documentation quality, not clinical quality or correctness.

## Kit files

| File | Role |
|---|---|
| `receipt-valid.json` | Signed `cdr.v2` receipt with a `signature_requirements` block |
| `receipt-tampered.json` | Same receipt with one changed character in canonical JSON |
| `verify_cdr_standalone.html` | Self-contained **offline** browser verifier; no external scripts, styles, fetches or network calls |
| `CHECKSUMS.sha256` | SHA-256 of the three files above |

## Try it

1. Disconnect from the network, then open `verify_cdr_standalone.html` in a local browser.
2. Load `receipt-valid.json`. Expected: `DECISION INTEGRITY: VALID`, 26 passed checks.
3. Load `receipt-tampered.json`. Expected: failure at `CDO hash`.

With the current Python verifier from the repository root:

```sh
python verifier/verify_cdr.py challenge-kit-v2/receipt-valid.json
# DECISION INTEGRITY: VALID; IDENTITY: UNPROVEN; ASSURANCE: key_bound; 26 checks

python verifier/verify_cdr.py challenge-kit-v2/receipt-tampered.json
# exits non-zero at CDO hash
```

The tampered and valid receipts differ by exactly one character in canonical
JSON. The valid receipt is signed; no signer anchor is supplied, so identity
remains `UNPROVEN` (the public key is embedded and checked, not externally
enrolled).

### Verify the frozen files

```sh
cd challenge-kit-v2
shasum -a 256 -c CHECKSUMS.sha256
```

## What it adds beyond v1

The v2 fixture exercises `cdo.v2` fields and checks including signature
requirements, attribution, external state, presentation state, connectivity,
completeness, frozen DQI snapshot and execution evidence. The check counts
are versioned in the implementation repository's `CHALLENGE_KIT_VERSIONING.md`:
current Python verifier = 18 checks on v1 and 26 on v2; frozen v1 HTML = 18;
frozen v2 HTML = 26.

## Scope limits

The same limits as the v1 kit apply: a valid receipt proves integrity,
sequence, provenance binding and signature verification under the declared
key; it does **not** prove clinical or factual correctness, execution of an
order, completeness of the evidence universe, signer identity without a
trusted anchor, or court admissibility. The standalone HTML has no anchor
input; use the Python verifier with a supplied anchor when attribution must
be checked.

This kit is **frozen**. Do not edit its JSON or standalone HTML; new checks
require a new versioned kit. See [`../challenge-kit-v3/`](../challenge-kit-v3/README.md)
for the hybrid Ed25519 + ML-DSA-65 co-signature fixture.
