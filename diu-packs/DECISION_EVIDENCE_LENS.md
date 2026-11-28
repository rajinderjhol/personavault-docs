# Decision Evidence Lens — what a receipt supports across regimes

**Status:** reference note for released DIU packs · **Date:** 2026-11-28

> **Source discipline.** This page is a mapping aid, not legal advice and not a
> compliance determination. The regulatory summaries below are drawn from a
> secondary source (Kenney, 2026 — see References) and must be checked against
> operative text before anyone relies on them. Product claims are bounded by
> `../references/claim-matrix.md` and `../references/claim-boundaries.md`;
> `../STATUS.md` wins on conflicts.

## Why this page exists

Consequential-decision rules in different jurisdictions ask surprisingly
similar questions: *what was decided, on what authority, on what evidence, and
can it be questioned?* They ask those questions about a **decision**, not about
a model. That convergence is what makes one signed decision record useful in
several settings — not because one artifact "complies", but because the same
evidence question recurs.

A second convergence matters more: the record has to be **contemporaneous**. A
rationale reconstructed after a challenge is a different artifact from one made
before the outcome was known. This is the practical reason the CDR binds a
pre-AI commitment, a named principal, and hash-bound evidence before the AI
output is rendered.

This page states where that record is relevant and, in every row, what it does
not establish.

## The recurring rights cluster

The source guide's cross-jurisdictional comparison (p. 221–222) shows the same
three demands repeating: **notice or explanation, human review, and a route to
contest**. Representative rows:

| Regime | Trigger | Core right |
|---|---|---|
| GDPR Art. 22 | Solely automated; legal/similar effect | Not to be subject; explanation; human review |
| UK GDPR (DUAA reform) | Solely automated; legal/similar effect | Lawful bases broadened; safeguards retained |
| CCPA ADMT regs | ADMT for significant decisions | Pre-use notice; opt-out; alternative process |
| Colorado AI Act | High-risk consequential decision | Notice; explanation; appeal with human review |
| Minnesota MNCDPA | Profiling for legal/similar decisions | Question result; review data; reassessment |
| Korea PIPA | Solely automated; significant effect | Explanation; refusal; human review |
| Quebec Law 25 | Automated processing; significant effect | Consent; explanation; human review |
| Brazil LGPD Art. 20 | Solely automated; affecting interests | Review by natural person; explanation |
| China PIPL Art. 24 | Automated decisioning; significant effect | Transparency; refusal; explanation |
| Australia Privacy Act (Tranche 2) | Automated decisions used in significant ways | Disclosure of decision kinds and information |

The guide's table also covers Indonesia and Nigeria. None of these rights is a
right to a particular cryptographic format; a receipt is an artifact that can
help answer the questions, not a discharge of the obligation.

## Evidence-demand mapping

"Supports" means the record carries verifiable data relevant to that demand.
It never means the obligation is met.

| Evidence demand | What the record supports | Boundary |
|---|---|---|
| **EU AI Act Art. 12** — record-keeping for high-risk systems | Signed CDO, pre-AI commitment, transcript hash, version chain; all checkable offline | No guarantee of retention period, and no proof that every relevant event was captured |
| **EU AI Act Art. 14** — human oversight assigned and exercisable | Named principal, chair signature, attested timestamp, declared AI action perimeter | Does not prove the human read or understood the evidence; no demonstration of an actual override |
| **EU AI Act Annex IV** — technical documentation | Pack declarations plus a decision-level evidence package | Not Annex IV conformity, CE marking, or notified-body assessment |
| **GDPR Art. 5(2), Art. 30** — accountability and records of processing | Signed decision artifacts and documented analysis retained with the record | Does not determine compliance and is not a register of processing activities |
| **GDPR Art. 22** — explanation, human review, contest | Transcript hash, AI provenance, named human decision, projected decision plan | The receipt does not decide whether an explanation is sufficient or how a contest resolves |
| **Revised Product Liability Directive (EU) 2024/2853** — evidence disclosure in complex AI cases | A signed, contemporaneous account of what was decided before the challenged outcome | Not admissibility, not a defence, and no assertion about burden of proof |
| **ECOA / Reg B (US)** — file retention and a contemporaneous less-discriminatory-alternative search | Hash-bound case documents; a decision memo signed at the approval stage | The receipt does not enforce a retention period or establish legal sufficiency of reasons |
| **SR 11-7 (US)** — model risk documentation | Model and provider provenance in the signed CDO; DQI frozen at signing | Not model validation and not supervisory conformance |
| **NIST AI RMF / Colorado AI Act** — documented reasonable-care programme | Evidence artifacts that map to the Govern and Manage practices | RMF conformance is not claimed and no statutory presumption is asserted |
| **Singapore Model AI Governance Framework** — level of human involvement in AI-augmented decisions | Named principal and declared tool perimeter in the signed record | Not AI Verify certification and not framework conformity |

## Dated signals to verify, not to claim

- The guide gives the revised PLD an effective date of 9 December 2024 and a
  Member State transposition deadline of **9 December 2026**. That deadline is
  imminent as of this note. Treat it as a reason to verify current national
  transposition text, not as a claim about our product.
- The proposed AI Liability Directive is described as **withdrawn from the
  Commission's 2025 priority list**, with revival uncertain. Do not build a
  positioning claim on it.
- The guide describes 2026 as the operational milestone for EU AI Act high-risk
  obligations, with harmonised standards still issuing. Conformity claims are
  out of scope for this repository.

## How to use this page

1. **Lookup** — find the evidence question a reviewer is asking, then identify
   which field or proof in the record speaks to it.
2. **Cross-regime comparison** — see that the same signed artifact is relevant
   to several regimes without being reimplemented per regime.
3. **Audit preparation** — use the columns as a checklist of what can be shown
   and what must be answered by other means.

## What this page is not

- It is not a conformance matrix, a certification, or legal advice.
- It does not assert that a receipt satisfies any obligation listed above.
- It does not claim admissibility, accreditation, SOC 2 or ISO status, or any
  hardware safety property.
- It does not replace the per-pack papers; those state what each pack actually
  proves.

## References

- Noah M. Kenney, *The Compliance Practitioner's Field Guide to AI, Privacy, and
  Security Regulations*, 2nd ed., Digital 520, 2026, pp. 3–5, 26, 105, 138–141,
  149–150, 205–206, 221–223. Secondary source; the work's own disclaimer directs
  readers to verify primary text.
- `../references/claim-matrix.md` — authority on what is proven and its limits
- `../references/claim-boundaries.md` — what the CDR proves and does not prove
- `README.md` — released pack papers
