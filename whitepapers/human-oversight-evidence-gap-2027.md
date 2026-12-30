# The Human Oversight Evidence Gap

## What insurers and reinsurers need to prove about AI-assisted decisions in 2027

---

### Status

This is a **perspective whitepaper**, not legal, regulatory, actuarial,
underwriting or compliance advice, a certification, an audit opinion or a
product datasheet. It describes a category of evidence and a control question;
it does not claim that using this record makes an insurer compliant, makes a
decision correct or allocates liability.

It accompanies a **synthetic** insurance challenge kit
([`challenge-kit-insurance-v2/`](../challenge-kit-insurance-v2/README.md)) and
relates to PersonaVault's public evidence. No insurer, reinsurer, broker, MGA,
regulator or standards body has endorsed this paper. The synthetic kit uses
fictional entities and TEST ONLY keys and is not based on any institution's
data.

**Date:** 2026-12-30

---

### Abstract

Insurers and reinsurers are moving AI from drafting and summarisation into
underwriting, claims, delegated authority, portfolio monitoring and
parametric products. The stated governance position is consistent: AI can
accelerate the groundwork, but **people remain accountable for the decision**.
What is rarely demonstrated is the evidence that supports that sentence.

In 2027 the constraint will be less about whether an institution has an AI
governance policy, a risk assessment, a model inventory or a platform audit
log. It will be whether the institution can **show, for a specific decision,
when it is challenged**, what the human decided before the AI spoke, which
evidence and model version were admitted, who held the authority, what was
overridden, and whether a third party can verify the record without trusting
the institution's systems.

This paper calls that missing layer the **human oversight evidence gap**. It
sets out four evidence claims — sequence, provenance, authority and execution
confirmation — and explains how they fit a digital risk governance control
framework for insurance and reinsurance. It ends with a public synthetic
example that a reader can verify offline and a proposed 90-day evidence
pilot.

---

### 1. 2027: from AI assistance to AI accountability questions

Four developments make the gap more visible:

1. **AI moves closer to consequential decisions.** Underwriting referrals,
   claims triage, reserve recommendations, exposure aggregation, delegated
   authority oversight and parametric trigger assessments increasingly involve
   model outputs that inform a named human's decision.
2. **Supervisory and control expectations are tightening.** Record-keeping,
   human oversight, model governance, operational resilience and third-party
   accountability obligations increasingly ask institutions to demonstrate —
   not just assert — how AI-assisted decisions were made. Relevant frameworks
   include the EU AI Act, DORA, Solvency II, FINMA Guidance 08/2024, the NAIC
   Model Bulletin and other national supervisory guidance. Their scope and
   applicability differ by entity, jurisdiction and use case; this paper does
   not interpret them.
3. **Traditional model-risk frameworks leave a gap for generative and
   agentic AI.** The US SR 11-7 model-risk framework was superseded in April
   2026 by SR 26-2, which narrows the model definition and leaves generative
   and agentic AI outside that guidance's model-risk perimeter. Institutions
   remain accountable for the decisions, while the traditional model
   validation playbook does not directly cover the interaction with the model.
4. **Reinsurance is a cross-party trust business.** Reinsurers answer to
   cedents, brokers, coverholders, auditors, supervisors, rating agencies,
   courts and — in parametric or public-sector schemes — governments and
   affected populations. A record held only inside one party's platform is
   weaker than a portable record the other party can check independently.

The question is not “do we have a human in the loop?” Most institutions can
say yes. The question is: **what evidence proves the loop did the work?**

---

### 2. Why “human in the loop” is not evidence

Four common artefacts are often treated as evidence when they are not:

- **An approval click.** It shows that a button was pressed. It does not show
  what the person saw, what they committed to before seeing the model output,
  what alternatives they considered or whether they could meaningfully
  decline.
- **A post-hoc narrative or incident report.** It is useful for learning and
  often written under hindsight. It is not a contemporaneous record of what
  was admitted and decided at the time.
- **A platform audit log.** It may show access, pipeline lineage and model
  calls, but it is normally controlled by the platform operator, not portable
  to an external reviewer, and rarely binds the human's prior judgment,
  override reason and authority scope into one tamper-evident object.
- **A model explanation or confidence score.** A model's account of its
  reasoning is not a faithful record of how it reached a conclusion, and
  calibrated confidence is not proof that the human exercised oversight.

These artefacts are useful operationally. They answer “what did the system
do?” The gap is a record that answers **“what did the accountable human
decide, on what basis, under what authority — and can someone outside verify
that the record has not changed?”**

---

### 3. Four evidence claims

A human-oversight evidence record needs four separate claims, because each can
be missing while the others look fine:

| Claim | Question it answers | What a record can bind | What it does not prove |
|---|---|---|---|
| **Sequence** | What did the accountable human commit to *before* seeing the AI output? | Pre-AI assessment/plan, its hash, timestamped ordering before model output, human disposition of each proposal | That the human thought independently, understood the evidence or was not simply rubber-stamping |
| **Provenance** | What evidence, model and version were admitted, and what was excluded? | Evidence snapshot hashes, declared universe, admitted/excluded entries, model/provider attribution, AI contribution and prompt/output bindings | That the evidence was true, complete or sufficient; that the model behaved identically after a change |
| **Authority** | Who was authorised to decide, within what limits and mandate? | Named signer/key, signed mandate scope/expiry, limits, escalation/referral rules, countersignature where required, consent basis | That the signer key belongs to the person without a trusted anchor; that legal authority or regulatory permission was valid |
| **Execution confirmation** | What was approved versus what the executing system or counterparty confirmed? | Payload hash, executor/receiving-service confirmation or receipt, version/outcome linkage | That the real-world action matched the record, that the decision was correct or that the system was safe |

Two distinctions matter for governance:

- **Decision authority ≠ operational responsibility ≠ legal liability.**
  Institutions and contracts can clarify who decides and who is responsible;
  a signed receipt does not settle liability to a policyholder, cedent,
  beneficiary or regulator. That remains for contracts, courts, supervisors
  and legislators.
- **An AI is not the accountable agent.** A model can be an attributed
  participant and a proposer; it does not bear legal duties. The evidence
  record should identify the human and organisational roles behind the model,
  not personify the software.

---

### 4. Why existing platforms leave a last-mile gap

Most insurers and reinsurers already have strong platforms for data, models,
workflow, access control, observability and audit. Those platforms are
necessary. They are not a neutral proof layer for a contested decision:

- **They are institution-controlled.** A regulator, cedent or counterparty is
  asked to trust the operator's database or export.
- **They record system activity, not the human authority chain.** Lineage
  shows where data came from; it does not show that a named underwriter
  committed a view before the AI recommendation and then overrode it under a
  defined mandate.
- **They generally do not produce an offline-verifiable object.** External
  verification typically depends on access to the platform, its vendor or its
  cloud, which is exactly what an independent reviewer or counterparty may
  not have or trust years later.
- **Cross-party evidence is fragmented.** A cedent, broker, coverholder,
  reinsurer and supervisor each hold different pieces; redacted disclosure
  and shared verification need a portable format and an open verifier.

The last mile is therefore not another dashboard or model. It is a
**cryptographically signed, tamper-evident decision record** that can be
checked offline, with an explicit claim boundary and an exit right that does
not depend on the platform vendor.

---

### 5. A control map for digital risk governance

The following maps the evidence claims to controls a digital risk governance
function can own or test. It is illustrative, not a regulatory control
catalogue.

| Control objective | Evidence the control should leave | How a second-line reviewer or auditor can test it |
|---|---|---|
| Human forms a view before AI output | Pre-AI commitment with plan/assessment hash and timestamp ordered before AI output | Compare timestamps and hashes in the signed record; confirm AI was not invoked before commitment |
| Evidence is admitted or excluded with provenance | Knowledge-state entries with content hashes, source/authority and exclusion reasons; declared universe | Recompute hashes; inspect excluded entries and declared limitations; confirm exclusions did not silently re-enter the AI context |
| AI contribution is attributable and bounded | Model/provider attribution, prompt/output bindings, AI policy/version references, advisory role recorded | Verify attribution and version bindings; check AI proposals were treated as proposals, not decisions |
| A named human holds authority within limits | Signed mandate scope/expiry, role, authority limits, referral/escalation rules, countersignature where required | Verify mandate and signature offline; check authority limit against the decision value and escalation rules |
| Human disposition and override are recorded | Per-item dispositions with reasons/override codes, dissent, rationale and citations | Confirm each adopted item has a citation and each override has a reason; check that the human decision is not identical to unreviewed AI output |
| Record integrity is independently verifiable | Canonical hashes, signer signature, version chain, offline verifier and tamper test | Run the verifier offline; mutate one character and confirm rejection; request a signer anchor through a trusted channel |
| Sharing respects confidentiality | Hash-bound redacted disclosure profiles, purpose-scoped policy, audit event | Verify a disclosure view against the original receipt; confirm redaction manifest and purpose controls |
| Controls remain effective over time | Versioned record/format, model-change notice, decision-influence/amendment record, backup/restore evidence | Test supersession/version chain; inspect change notices and restore drills; confirm no silent rewrite |

**Key design rule:** the receipt must state what it does **not** prove. An
evidence layer that claimed clinical, actuarial or underwriting correctness
would be confusing an integrity record with a decision-quality judgment.

---

### 6. Three insurance workflows where the gap is concrete

#### A. Underwriting override

An AI-assisted underwriting tool recommends binding at standard terms. The
underwriter sees a public regulatory notice that was retrieved after the AI
output and excluded from its context. The underwriter commits an initial view
before AI output, then overrides the recommendation and refers the risk under
a delegated authority with a maximum line and a referral trigger.

**What the evidence record shows:** pre-AI commitment; the evidence snapshot
with the excluded notice; the AI recommendation and policy considered; the
human override, reason and evidence citation; the signed delegation mandate
and authority limit; temporal ordering; named signer; tamper detection.

**What it does not show:** whether referring was the right commercial or
regulatory call; whether the delegated authority was lawfully granted; whether
the insurer's overall underwriting result was sound.

The public synthetic proof for this workflow is
[`challenge-kit-insurance-v2/`](../challenge-kit-insurance-v2/README.md): an AI
recommends binding at standard terms, the underwriter overrides and refers
citing an excluded notice, and a coherent tampered twin fails at `CDO hash`.

#### B. Claims decision or coverage referral

A claims manager approves, declines or refers a claim with AI assistance.
The record binds the claim evidence, policy/rule version, AI contribution,
human disposition, reserve/authority limits, countersignature where required
and a redacted disclosure view for a cedent or reviewer.

**Value:** a portable, independently checkable claims file for disputes,
cedent audits or supervisory review without exposing the full claim record.

#### C. Parametric trigger-to-payout

A parametric or sovereign risk scheme pays when a pre-agreed trigger and
formula are met. The record binds the trigger data/evidence hashes, formula
and rule version, calculation, named authoriser, review/exception and a
beneficiary- or regulator-verifiable receipt.

**Value:** confidence and contestability in fast payouts, especially where
governments, insurers, reinsurers and affected communities are different
parties. **Limit:** PersonaVault binds the data hashes and the decision; it
does not verify the truth of the trigger data or the model, and it is not an
oracle. Trigger-data validation remains a separate data-governance question.

---

### 7. What this approach does not claim

- It is not a model, a risk-pricing engine, a data platform, a workflow tool
  or a replacement for existing operational systems.
- It does not prove that an underwriting, claims or parametric decision was
  correct, fair, profitable or consistent with risk appetite.
- It does not prove that evidence is complete or true; completeness is
  attested only relative to the declared universe.
- It does not prove that a model behaved as declared at runtime, that no data
  left the host, or that a model is invariant after a change.
- It does not certify compliance with the EU AI Act, DORA, Solvency II, FINMA
  guidance, the NAIC Model Bulletin or any other regime; it can produce
  evidence a deployer may use in its own control and regulatory assessment.
- It is not legal advice, liability allocation or an external audit opinion.
  No independent assurance opinion currently exists for PersonaVault.

---

### 8. A 90-day evidence pilot

A credible 2027 conversation starts with one control question, not a platform
rollout:

1. **Pick one decision workflow** — an underwriting override/referral, a
   claims approval or a parametric payout authorisation — and one external
   reviewer (second line, internal audit, cedent, broker, supervisor or
   insurer). Use synthetic or realistically redacted data first.
2. **Write the control question** the reviewer would ask: *Can you show what
   the human decided before the AI output, what evidence/model version was
   used, who held authority, what was overridden, and can I verify the record
   without trusting your platform?*
3. **Bind the response** using pre-AI commitment, evidence snapshot/exclusion,
   model attribution, signed mandate, human disposition and an offline
   verifier; produce a redacted disclosure view where needed.
4. **Test the evidence** with the reviewer offline: valid receipt verifies,
   one-character tamper fails, redacted view matches the original, and the
   limits are stated.
5. **Measure** time to assemble the evidence pack versus baseline, reviewer
   acceptance, and whether the record is usable in an audit/dispute/cedent
   review. Stop if no named budget owner, reviewer time or measurable gap is
   found.

The useful outcome is not “we have blockchain receipts.” It is a defensible
control that reduces evidence friction and gives the institution a credible
answer when a human-oversight claim is challenged.

---

### 9. Verify the public proof

From the repository root:

```sh
python verifier/verify_cdr.py challenge-kit-insurance-v2/underwriting-01-valid-override.json
# DECISION INTEGRITY: VALID; IDENTITY: UNPROVEN; 26 checks including
# Signed mandate, Pre-AI commitment and Frozen DQI snapshot

python verifier/verify_cdr.py challenge-kit-insurance-v2/underwriting-02-tampered-rationale.json
# INVALID, fails at CDO hash
```

Or disconnect from the network and open
`challenge-kit-insurance-v2/verify_cdr_standalone.html` in a browser; load the
valid fixture, then the tampered twin. The kit is synthetic; it uses TEST ONLY
keys and fictional entities, and proves record integrity and declared
provenance, not underwriting correctness or regulatory compliance.

---

### 10. Questions for 2027

The institutions that lead in 2027 will not be those with the most AI use
cases. They will be those that can answer, with evidence, when a human
oversight claim is challenged:

- Who decided, before the AI spoke, and on what?
- Which evidence was admitted, which was excluded, and why?
- Which model and version contributed, and what was its role?
- What authority applied, and was it within its limits?
- What was confirmed as executed or communicated?
- Can a party outside the institution verify the record, and what does the
  record explicitly not prove?

If those questions are answered in a portable, tamper-evident record rather
than a vendor dashboard, human oversight becomes more than a policy
statement. It becomes a control that can be shown.

---

### References and related public material

- [Claim boundaries](../references/claim-boundaries.md) and
  [claim matrix](../references/claim-matrix.md) — what the record proves and
  does not prove.
- [Models Propose, the Control Plane Disposes](models-propose-control-plane-disposes.md)
  — the deterministic admission boundary for probabilistic proposals.
- [Sovereignty Claims Need Evidence](sovereignty-claims-need-evidence.md) —
  evidence discipline for sovereignty and control claims.
- [Beyond AI Audit Trails: The Three Foundations of Verifiable Decision
  Evidence](../academic/three-foundations/paper.md) — sequence, provenance and
  authority; §10.1 discusses the finance model-risk gap (SR 11-7 → SR 26-2).
- [Insurance challenge kit](../challenge-kit-insurance-v2/README.md) — synthetic
  underwriting override proof, valid and tampered twin, offline verifier.
- Regulatory references are external context only: EU AI Act; DORA; Solvency
  II; FINMA Guidance 08/2024; NAIC Model Bulletin; US SR 26-2. Consult
  qualified counsel and your supervisor for applicability and interpretation.
