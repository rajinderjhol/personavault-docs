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

python verifier/verify_cdr.py challenge-kit/receipt-valid.json \\
  --anchor verifier/anchor-example.json --require-anchor
# IDENTITY: CHAIR ANCHORED (under the supplied anchor)
```

The frozen v1 HTML snapshot reports its historical 16-check count. The
current verifier reports 18 checks on the same v1 fixture because checks
were added after the frozen snapshot was cut. Both numbers are expected.

## Anchor example

`anchor-example.json` is a `signer-anchor.v1` document binding the v1
fixture's embedded chair public key to an example owner/institution. It
demonstrates the format and `--anchor-sha256` pinning; it is not a
production trust root. In a real deployment the receiver obtains and pins
the anchor digest through an independent channel.

## Files

- `verify_cdr.py` — current Python offline verifier.
- `verify_cdr_standalone.html` — current self-contained browser verifier.
- `anchor-example.json` — example signer anchor for the v1 fixture.
