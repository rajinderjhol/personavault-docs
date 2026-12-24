# Current offline verifier

This directory carries the current offline verifier for the public challenge
fixtures. It supersedes the stale `benchmark/verify_cdr.py` snapshot
(KIT-001) without modifying the frozen v1 kit in `../challenge-kit/`.

## Run

From the repository root:

```sh
python verifier/verify_cdr.py challenge-kit/receipt-valid.json
# current verifier: 18 checks; no anchor supplied -> IDENTITY: UNPROVEN

python verifier/verify_cdr.py challenge-kit/receipt-tampered.json
# exits non-zero at CDO hash

python verifier/verify_cdr.py challenge-kit-v2/receipt-valid.json
# current verifier: 26 checks on the cdo.v2 fixture
# see ../challenge-kit-v2/README.md for the v2 kit details

python verifier/verify_cdr.py challenge-kit-v3/receipt-valid.json
# 27 checks on the hybrid Ed25519 + ML-DSA-65 co-signature fixture
# see ../challenge-kit-v3/README.md; browser HTML fails closed on PQ

python verifier/verify_cdr.py challenge-kit/receipt-valid.json \\
  --anchor verifier/anchor-example.json --require-anchor
# IDENTITY: CHAIR ANCHORED (under the supplied anchor)

python verifier/verify_cdr.py community-contribution-sample/receipt-valid.json
# 22 checks; DECISION INTEGRITY: VALID; IDENTITY: UNPROVEN
# see ../community-contribution-sample/README.md
```

The frozen v1 HTML and the current verifier both report 18 checks on
the v1 fixture; the frozen v2 HTML and current verifier report 26 checks
on the `cdo.v2` fixture; the v3 hybrid PQ fixture reports 27 checks with
Python (browser HTML fails closed because Web Crypto has no ML-DSA).

The current verifier also enforces a receipt's signed
`signature_requirements.policy_require_anchor` flag: when it is true and no
anchor is supplied the check fails closed. The deployment profile
`APP_ENV=production` (or `prod`) or `PV_REQUIRE_ANCHOR=1` makes the Python
verifier require an anchor by default, so the unanchored fixtures above are
verified under the local-development profile unless `--anchor` is supplied.
An explicit `--require-anchor` still works in any profile. With an anchor, the
CLI prints a `SIGNER ANCHOR` block with owner, institution, key status, signing
time and freshness (`current`, `revoked_after_signing` or `revoked`). An anchor
is still installation-published, not an external root of trust; pin its digest
with `--anchor-sha256` or obtain it over a channel you trust.

For newly signed decisions, the verifier also cross-checks the signed
`metadata.pack_legal_bases` against the platform-signed
`consent_projection.v1` in the system-receipt evidence payload and fails closed
as `Legal floor` on an unauthorized purpose or floor; older records without a
projection skip that check.

## Anchor example

`anchor-example.json` is a `signer-anchor.v1` document binding the v1
fixture's embedded chair public key to an example owner/institution. It
demonstrates the format and `--anchor-sha256` pinning; it is not a
production trust root. In a real deployment the receiver obtains and pins
the anchor digest through an independent channel.

## Files

- `verify_cdr.py` — current Python offline verifier.
- `verify_mandate.py` — standalone signed-mandate envelope verifier imported by `verify_cdr.py`.
- `verify_cdr_standalone.html` — current self-contained browser verifier.
- `anchor-example.json` — example signer anchor for the v1 fixture.
