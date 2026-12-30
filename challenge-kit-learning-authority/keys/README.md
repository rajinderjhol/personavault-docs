# TEST ONLY keys

These are public keys for the fictional fixture keys. The private keys are
derived from fixed test seeds in the private implementation test and are not
secret. The mandate's `key_id` is `sha256(raw_public)[:16]`; the receipt's
`chair.key_id` is the actor-key id.

| File | Signer |
|---|---|
| `chair.pub.b64` | governance chair sgc-0042 (the decision) |
| `institution.pub.b64` | Example Hospital Surgical Governance Committee (the mandate) |
| `system.pub.b64` | the platform (the system receipt) |

To check the mandate issuer: decode `institution.pub.b64` and confirm it equals
`mandate.envelope.signer_public_key` in `lu-01-valid-update-pinning.json`. It
differs from the chair and system keys. Identity is `UNPROVEN` without an anchor
supplied out of band.
