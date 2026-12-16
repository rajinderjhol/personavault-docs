# Independent Verifier Challenge Kit

A frozen Cryptographic Decision Receipt (CDR), its one-character tampered twin, and an **offline browser verifier** that needs no network connection, account, or platform dependency. The purpose is adversarial review: try to make the verifier accept the tampered receipt, reject a valid one, or say something it should not.

In this README, *CDR* means the signed receipt, *CDO* means the decision object whose hash the receipt signs, and a *pass-label* is the name of one check in the verifier output.

**Offline by design.** Download the kit, disconnect from the network, open `verify_cdr_standalone.html`, and load a receipt. The verifier runs entirely in the browser: nothing is uploaded, fetched, or sent to a server. No web server, account, API key, or original AI vendor service is required.

The kit is **domain-neutral in its checks and specific in its fixture**: the bundled test record is a clinical tumor-board case, but the 16 checks reported for this receipt test the record's structure, sequence, provenance, and signatures — not its clinical content. A legal, insurance, procurement, security, robotics, or other governed decision recorded in the same `cdr.v1` shape can be checked by the same verifier when it carries the required fields. [Domain extensions](#domain-extensions) describes how that works and proposes an underwriting fixture for a future kit version.

This is the canonical kit. The copies in `academic/defensible-autonomy/exhibits/` are frozen paper exhibits and are not updated when this kit changes.

## Kit files

| File | Role |
|---|---|
| `receipt-valid.json` | Signed `cdr.v1` receipt, 82,634 bytes |
| `receipt-tampered.json` | Same receipt with one changed character in a source document's content hash |
| `verify_cdr_standalone.html` | Self-contained **offline** browser verifier; no external scripts, styles, fetches, or network calls |
| `CHECKSUMS.sha256` | SHA-256 of the three files above |

## Try it

1. Disconnect from the network, then open `verify_cdr_standalone.html` in a local browser.
2. Load `receipt-valid.json`. Expected: `DECISION INTEGRITY: VALID`, 16 passed checks.
3. Load `receipt-tampered.json`. Expected: integrity failure at `knowledge_state.entry.content_hash`.

The implementation repository's `tests/test_challenge_kit.py` runs a Node-based check of the same verifier logic. It asserts exactly 16 passes for the valid receipt, rejection of the tampered receipt at `knowledge_state.entry.content_hash`, and that the two receipts differ by exactly one character in canonical JSON.

### Verify the frozen files (optional)

To confirm the downloaded files are the frozen originals, run:

```sh
cd challenge-kit
shasum -a 256 -c CHECKSUMS.sha256
```

### A known mismatch — read before using the Python verifier

`benchmark/verify_cdr.py` is an **older, frozen snapshot** of the verifier. It predates the `knowledge_state.entry.content_hash` check and therefore reports `DECISION INTEGRITY: VALID` for `receipt-tampered.json`. Use the bundled HTML verifier — or the **current verifier in [`../verifier/verify_cdr.py`](../verifier/verify_cdr.py)** — when testing this kit. The current verifier reports 18 checks on this v1 fixture (the frozen HTML snapshot reports its historical 16); the newer `../challenge-kit-v2/` fixture reports 26 checks and exercises the `cdo.v2` signature-requirements path. The stale benchmark snapshot is logged as `KIT-001` in `FINDINGS.md`.

## What the verifier checks

For the bundled receipt, the verifier reports 16 pass-labels. Those checks are domain-neutral. They cover:

- schema version, CDO hash, and `knowledge_state.snapshot_hash`;
- knowledge-state entries and provenance completeness;
- consent basis and pre-AI commitment;
- attestation payload hash, Ed25519 signature, and system receipt signature;
- transcript hash, transcript binding, record hash, version chain, and attestation timestamp;
- AI provenance graph.

Canonicalization is sorted keys with compact separators; the Ed25519 signature is over the raw 32 bytes of the payload hash.

They test the integrity of the record, not the quality or truth of the decision it describes. The same labels apply whether the evidence is a pathology packet, a statement of values, a contract, a procurement file, a robot telemetry bundle, or a security incident record.

## What a valid result proves

- The signed payload's bytes have not changed relative to the signature.
- The signature validates under the public key embedded in the receipt.
- The declared evidence entries carry content hashes consistent with the snapshot hash.
- The transcript is bound to the CDO, the record hash matches its payload, the version chain is consistent, and a pre-AI commitment was recorded before the knowledge snapshot.
- The receipt names the chair, the subject, the case, and the AI participants that produced the advice.
- The same claims hold whether the receipt documents a clinical, underwriting, claims, legal, procurement, robotics, or other governed decision.
- Verification is reproducible offline from the receipt and the self-contained verifier; no external service is required.

## What a valid result does **not** prove

- **Factual or domain truth.** A well-formed receipt can document a bad decision; the AI's claims inside it may be false, and the underlying source documents may be incomplete or wrong.
- **Signer identity.** The key is named, not enrolled or vouched for by the verifier.
- **Execution.** That the recorded order was carried out. This receipt proves *attested*, not *executed*.
- **Completeness.** That the declared evidence universe contained everything relevant.
- **Absence of automation bias.** That the human critically evaluated the AI's advice.
- **Replay resistance or external anchoring.** There is no transparency log, no external trust anchor, and no notarization.
- **Court admissibility.** No legal conclusion follows from a verifier exit code.

## Scope limits of this particular kit

- It is **frozen**. The standalone verifier does not include checks added to the implementation after the freeze; new checks need a new kit version.
- The bundled receipt is a **synthetic clinical adoption case generated by the test harness**. The chair adopted the AI's item while ordering a different treatment regimen; this is an internal inconsistency, not a defensible override. See Exhibit B in the paper for a signed override scenario. These are properties of this fixture, not of the record format.
- Its pre-AI `plan_text` is a test plan from the harness, and some AI-provenance fields are `unspecified` placeholders. These are honest fixture artifacts, not hidden defects.
- It tests **one tamper class**: a single-character change to a content hash. It is not a general robustness suite. The [domain extensions](#domain-extensions) section lists tamper classes a later, separately checksummed kit could add.

## Domain extensions

This section describes fixtures that are **proposed, not shipped** in this frozen kit. Adding one requires a new versioned kit directory with its own manifest and checksums, or a clearly labeled paper exhibit; the current kit remains the canonical challenge target.

### Why other domain fixtures

The checks become easier to explain when the record matches a decision the reviewer recognizes. An insurance underwriting bind has the same anatomy as the clinical fixture: a named human with authority, a pre-AI commitment, a set of attested documents, AI advice, and a signed human decision. The difference is vocabulary, not verification logic.

The failure mode is also recognizable outside clinical care. A broker submits a statement of values (the schedule of insured locations and values) and an endorsement (a policy amendment); an AI assistant summarizes the submission; an underwriter approves and binds the risk. Months or years later, a loss occurs at a location that may not have been in the statement the underwriter saw, or an unsigned version of an endorsement surfaces during a reinsurance recovery audit. The dispute is not about whether the AI was fluent. It is about which evidence was attested before the bind.

### Proposed scenario: property underwriting bind

This scenario is illustrative and role-based; it is not based on a real submission.

- **Chair / authority.** A lead property underwriter.
- **Subject.** A commercial logistics insured.
- **Case.** A property submission and bind decision (the insurer's acceptance of the risk), identified by a submission ID.
- **Pre-AI commitment.** Recorded before the AI runs: the maximum per-location limit, the flood-zone rule, and a requirement to verify a signed endorsement before bind.
- **Knowledge state.** Three attested entries: a final statement of values with its location count and total insured value; a signed flood sublimit endorsement; and a five-year loss run (claims history). Each entry carries a content hash and rolls into the snapshot hash.
- **AI provenance.** A summarizer extracts the sublimit and flags coastal locations, after which the record shows the underwriter's signed bind or override.

### Cross-domain mapping

The underwriting scenario is the worked example. The same anatomy appears in other regulated decisions; only the vocabulary changes.

| Domain / case | Chair / authority | Pre-AI commitment | Knowledge state | AI provenance |
|---|---|---|---|---|
| Clinical (bundled fixture) | Tumor-board chair | Test plan recorded before the AI | Referral packet, pathology, imaging | Recommendation and alternatives |
| Underwriting (proposed) | Lead property underwriter | Appetite limits, flood rule, signed-endorsement check | Statement of values, signed endorsement, loss run | Summary, sublimit extraction, coastal flags |
| Legal (proposed) | Supervising partner or general counsel | Playbook floor, governing law, escalation rule | Incoming redline, playbook, data-processing schedule | Clause flags and proposed redlines |
| Robotics (proposed) | Safety supervisor or operations lead | Velocity cap, exclusion perimeter, sign-off rule | Sensor frame, geofence manifest, telemetry health | Proposed trajectory and grip force |

The matrix is illustrative, not a claim that these fixtures ship or that every domain uses identical fields. Legal and robotics are shown at this level because this README is a challenge-kit guide, not a domain catalogue.

### Proposed tamper variants (underwriting example)

| Proposed fixture | What is altered | First expected check | What it demonstrates |
|---|---|---|---|
| `tamper-sov-hash` | One character in the statement-of-values entry's `content_hash`, simulating a post-bind change in the location count | `knowledge_state.entry.content_hash` | The disputed location was not in the evidence snapshot the underwriter relied on at bind |
| `tamper-pre-ai-hindsight` | The pre-AI commitment's plan text or ordering is altered so the underwriter appears to have waived an exclusion before seeing the AI summary | `Pre-AI commitment` | Post-claim backdating of appetite or authority is detectable from the commitment's hash and ordering |
| `tamper-omitted-endorsement` | A signed endorsement is removed from `knowledge_state.entries` while the original snapshot hash and signature are retained | `knowledge_state.snapshot_hash` | Selective omission of an unfavorable document does not survive the chain |

Each row names the first check expected to fire. Repairing it does not escape the chain: the edit must still survive the record's hash and signature checks, and the signature cannot be repaired without the signing key.

The three patterns recur across the matrix:

- **Evidence swap.** A statement-of-values entry in underwriting, a data-processing schedule in legal, or a sensor frame in robotics.
- **Hindsight commitment.** A waived flood exclusion in underwriting, an altered playbook threshold in legal, or a widened safety envelope in robotics.
- **Omitted evidence.** A signed endorsement in underwriting, a counterparty markup in legal, or a fault log in robotics.

The labels change; the check chain does not.

The boundary is deliberate: a domain rule that cannot be checked against the record's bytes, sequence, provenance, or authority belongs in a separate advisory review, not in the 16 integrity checks. That is what lets one verifier cover many domains without pretending to judge the decision itself.

Each domain keeps its own scope boundary. A valid receipt proves what was attested before the decision. It does not prove:

- sensor calibration or physical execution in robotics;
- legal enforceability or counterparty execution in the legal example;
- the accuracy of a broker's statement of values in underwriting.

The record treats AI output as recorded advice, not verified evidence.

Offline verification matters over long periods. Casualty and reinsurance claims can be reviewed many years after the bind, when the original AI vendor, model endpoint, or cloud account may no longer exist. A verifier that runs from a local file against the recorded bytes is the difference between an evidence record that can still be tested and one that can only be asserted.

## Reporting a finding

Open an issue using the **Challenge finding** template. Include:

- which file and verifier you used, with its checksum or version;
- the exact command or UI steps, and the observed versus expected output;
- whether you believe the result is a **false accept**, **false reject**, **crash**, **ambiguous message**, or **documentation mismatch**;
- the minimum reproduction you can share.

Do not include private personal data, including patient, client, insured, or subject data. Confirmed findings are credited in `FINDINGS.md` unless you ask to remain anonymous.

Suggestions that are not findings are also welcome as issues: new tamper classes, domain fixtures, clearer wording, or a proposed check with a rationale for why it belongs in integrity review rather than advisory review.

A claim that "the receipt is valid, therefore the decision was correct" is a scope misunderstanding, not a verifier bug.
