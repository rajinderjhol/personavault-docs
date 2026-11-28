# Attempted-change library — a record format for governing learned rules

**Status:** documentation format for public review · **Date:** 2026-11-28

> **Boundary.** This is a documentation format, not a shipped verifier, not a
> conformance registry and not certification. An entry records what was tried
> and what was observed; it does not establish that a change caused an
> improvement, that it transfers to another model or domain, or that a
> decision was correct. Product claims remain governed by
> `claim-matrix.md` and `STATUS.md`.

## Why this format exists

A learned rule is easy to state and hard to govern. The rule that survived
does not say why it was proposed, what it was expected to fix, which model and
pack were in play, or what happened when it was tried. Six weeks later a
reviewer cannot tell whether to keep it, revise it or remove it.

The [continual RSI research note](continual-rsi-research-note.md) reports an
external result relevant to this problem: keeping only the root cause produced
mixed outcomes, while keeping the rationale, the **prediction written before
evaluation**, the observed outcome and the evaluation context helped a
continuing optimizer. We borrow that record *shape*. We do not borrow its
trust model: a prose history kept by an optimizer is not a signed receipt.

## Entry shape

One entry per attempted change. Multiple attempts may share a `problem_id`;
history is appended, never overwritten, including attempts that regressed or
were rejected.

| Field | Content | Boundary |
|---|---|---|
| `schema_version` | `attempted-change.v1` | Format identifier, not a standard |
| `problem_id` | Stable identifier for the recurring problem | Grouping key; not a diagnosis proof |
| `attempt_id` | Unique identifier for this attempt | — |
| `rationale` | Why this change was proposed | Stated by the author; not independently verified |
| `predicted_effect` | What was expected, written before evaluation | contemporaneous claim |
| `observed_effect` | What was measured after evaluation | measurement under the stated context |
| `context` | Pack id + hash, model id, provider, environment, decision artifact, observed_at | binds the attempt to a setting |
| `verdict` | `retained` \| `revised` \| `replaced` \| `removed` \| `regressed` | outcome of review, not a quality score |
| `evidence_ref` | Signed CDR id, CDO hash, optional outcome-receipt hash | points to verifiable bytes |

## Worked example (synthetic)

```json
{
  "schema_version": "attempted-change.v1",
  "problem_id": "claim-above-authority",
  "attempt_id": "ins-auth-2026-11-028",
  "rationale": "A claim above the recorded authority limit was being recorded without a named approval.",
  "predicted_effect": {
    "statement": "A governance block will refuse the record until an authority basis is present.",
    "written_at": "2026-11-02T09:00:00Z"
  },
  "observed_effect": {
    "statement": "The adverse conformance vector fires require_underwriting_authority; the clean vector does not.",
    "measured_at": "2026-11-02T10:30:00Z"
  },
  "context": {
    "pack_id": "insurance-intelligence",
    "pack_hash": "548306ddc0da0a17eeecf0a5f9f7bc9d0c1c21b52a2542fe67f858682fd4a11b",
    "model_id": "unspecified/unspecified",
    "provider": "sovereign_local",
    "environment_id": "synthetic",
    "decision_artifact_id": "artifact-synthetic-028",
    "observed_at": "2026-11-02T10:30:00Z"
  },
  "verdict": "retained",
  "evidence_ref": {
    "cdr_id": "receipt-synthetic-028",
    "cdo_hash": "abababababababababababababababababababababababababababababababab"
  }
}
```

The example is synthetic and illustrative. `cdo_hash` is written as a
placeholder, not as evidence; real entries must reference a verifiable signed
record.

## How this maps onto PersonaVault artifacts

- `predicted_effect` corresponds to the **pre-AI commitment** and declared plan
  in the signed CDO.
- `observed_effect` corresponds to an **outcome receipt** joined by
  `decision_cdo_hash`, or to a conformance-vector result.
- `context` corresponds to the signed **AIBOM** (model, provider, pack hash)
  and the pack's declared verifier requirements.
- `evidence_ref` points to bytes a third party can check with
  `tools/verify_cdr.py` — no account, network or vendor portal.

The read-only report `tools/cdr_report.py` renders the prediction and observed
outcome side by side. It does not add checks to the verifier and does not
change the CDR schema.

## What this format does not do

- It does not claim a change improved a decision, reduced risk, or will work
  under a different model.
- It does not replace a signed decision record, a model-change notice, a
  conformance vector or an independent review.
- It does not authorise automatic changes to a pack or a harness. Every change
  still goes through the pack authoring and verification path.
- It is not a public conformance registry; no entry here certifies a product.

## Related documents

- [Continual RSI research note](continual-rsi-research-note.md)
- [Knowledge Provenance Graph](knowledge-provenance.md)
- [Decision Evidence Lens](../diu-packs/DECISION_EVIDENCE_LENS.md)
- [Claim boundaries](claim-boundaries.md)
