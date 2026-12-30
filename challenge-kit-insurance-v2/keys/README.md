# TEST ONLY keys

Public keys for the fictional v2 fixture keys. The private keys are derived from
fixed seeds in the private implementation test and are not secret. The
mandate's `key_id` is `sha256(raw_public)[:16]`; the receipt's `chair.key_id`
is the actor-key id.

| File | Signer |
|---|---|
| `chair.pub.b64` | underwriter uw-public-0042 (the decision) |
| `authority.pub.b64` | Example Specialty Insurer Managing Agency (the mandate) |
| `system.pub.b64` | the platform (the system receipt) |

Decode `authority.pub.b64` and confirm it equals
`mandate.envelope.signer_public_key` in
`underwriting-01-valid-override.json`. Identity is `UNPROVEN` without an anchor
supplied out of band.
