# PersonaVault — governed human + AI decisions and the cognitive chat

**Intended reader:** anyone evaluating governed human + AI decision systems — healthcare leadership, AI governance and policy, product and engineering, research, or investment.

**Prepared by:** Rajinder Jhol.

**This repository:** the public evidence layer — papers, specification, benchmark, challenge kit and evaluator guides.

**Purpose:** to explain what PersonaVault actually does, where a person decides, where the AI speaks, and what evidence can be verified afterwards.

This brief states both the mechanism and the evidence limits, rather than making a compliance claim.

**Purpose:** explain what PersonaVault actually does, where a person decides, where the AI speaks, and what evidence an auditor can verify afterwards.

**Claim boundary (important):** this is a governed evidence system with deterministic controls, not a certified "model-independent" AI system. Conditional verdict invariance is measured on a declared case set; out-of-sample generalisation failed its pre-registered criterion. No external assurance opinion exists. See [the horizontal claim](../references/claim-boundaries.md) and [current status](../STATUS.md).

---

## 1. The problem

Governance frameworks say "keep a human in the loop". They rarely specify the *evidence* the loop must leave behind:

- What did the human commit to **before** seeing the AI's recommendation?
- What exactly did the AI see and say?
- Which human accepted, amended or rejected each item, and on what basis?
- Can a third party verify any of this **without access to the platform**?

PersonaVault turns each of those into a signed, versioned artefact. The human decides; the AI proposes; the harness records.

---

## 2. Two surfaces, one governance contract

```mermaid
flowchart TB
    E[("Governed environment — cases, subjects, ontology, installed DIU packs")]
    H["Human participants"]
    A["AI swarm"]
    R["Deliberation room — human and AI decide"]
    L["Cognitive lab — environment-wide Q&A"]
    H --> R
    A --> R
    E --> R
    E --> L
    R --> D[("Chair-signed decision record and receipts")]
    L --> T[("Signed turn receipt and answer packet")]
```

- The **Deliberation Room** is where a board meets. Human messages are *recorded*, not auto-answered. The AI speaks only when a participant explicitly invokes it, and only after the chair's pre-AI commitment exists.
- The **Cognitive Lab** is the environment's chat over recorded state. It answers with coverage states and can refuse.

---

## 3. Human + AI decision sequence, with receipts

```mermaid
sequenceDiagram
    participant C as Chair
    participant S as Session stream
    participant H as Harness
    participant A as AI swarm
    participant X as Verifier

    C->>S: Join with roles and attendee links
    C->>S: Discuss the case with seq and actor
    C->>H: Record pre-AI assessment plan
    H->>H: Bind plan hash to session
    Note over H: No AI invocation without this commitment
    C->>H: Ask AI with intent, role, gap and question
    H->>H: Check gate, provider policy and scope
    H->>A: Invoke with declared context
    A-->>H: Recommendation text and structured fields
    H->>S: Write sealed AI recommendation
    C->>S: Per-item dispositions with reasons
    C->>H: Draft decision from admitted fields
    H->>H: Deterministic verdict and content hashes
    C->>H: Sign with chair key
    H->>X: Signed CDR with receipts and offline verifier
    X->>X: Verify bytes, hashes and signature offline
```

In one line: the chair commits a hashed plan before the AI is invoked, the AI output is sealed as a recommendation, the human records dispositions, the chair signs the decision record, and an outside party verifies it offline.

What is bound:

| Artefact | What it proves | Limit |
|---|---|---|
| Pre-AI commitment | Chair's plan and its hash existed before AI disclosure | It cannot prove independent cognition |
| Sealed AI output | What the AI said, with source and provider attestation | Not a decision, not a verdict |
| Per-item dispositions | Which human accepted/rejected each item, with a reason | Free text is recorded, not semantically validated |
| Signed CDR | Verdict over admitted fields, content hashes, chair signature | Verifies bytes, not clinical truth |
| Turn receipt | Per-turn answer, sources, verdict, provider, disclosure | Service signature, not a chair decision |
| Action receipt | Tool call bound to an authorised decision + HITL result | Covers successful MCP executions |

A third party can verify a signed CDR offline with `tools/verify_cdr.py` or the standalone browser verifier. A redacted, hash-bound disclosure view exists for sharing without exposing all record content.

---

## 4. The answer packet: why an answer is not just prose

Every chat turn ends with a contract, not a paragraph:

```mermaid
flowchart LR
    Q["Question"] --> K{"Question kind"}
    K -->|process / provenance| P["Non-evidence path"]
    P --> P1["Capability copy, turn provenance, clarification"]
    K -->|record / definition / semantic| G{"Evidence gate"}
    G -->|insufficient| R["Refusal: what is missing"]
    G -->|sufficient| B["Build packet"]
    B --> C1["Claims: knowledge / memory / wisdom / inference"]
    B --> C2["Trust: vetted / untrusted / derived"]
    B --> C3["Coverage: checked / empty / partial / gated / n/a"]
    B --> C4["Sources with hashes + provider disclosure"]
    B --> V["Validator: inference never grounds; invalid → withheld"]
    V --> T["Signed turn receipt"]
```

Invariants that matter for healthcare:

- `inference` (model output) is non-grounding by construction; the validator rejects a recorded claim whose refs are not `knowledge` and `vetted`.
- Memory (session history, unadmitted uploads) narrates; it cannot validate a later claim.
- Untrusted web or tool content can be attributed but not recorded. A search result can be **proposed** as an authoritative domain, but the proposal stays pending with no authority until a separate reviewer admits it with a reason. The proposer cannot approve their own domain unless the decision is explicitly recorded as a non-independent self-review. Admitted domains are vetted, carry `source_authority=grounding` with URL and retrieval time, and are still sanitized; quarantine wins over domain reputation.
- Invalid packets are withheld, not rendered. Refusals are recorded as answers with explicit missing evidence.

---

## 5. The Cognitive Chat across the whole environment

```mermaid
flowchart TD
    U["User prompt"] --> K["Router: process / provenance / mixed / record / definition / semantic"]
    K -->|process| CAP["Curated capability copy"]
    K -->|provenance| PR["Previous turn's metadata"]
    K -->|evidence| RG["Retrieval: cases, subjects, documents, ontology"]
    RG --> AD{"Document admitted and reviewed?"}
    AD -->|no| N["Narration only, no grounding"]
    AD -->|yes| G["Evidence gate"]
    G --> PK["Packet + coverage + trust"]
    PK --> RC["Signed receipt + offline verifier"]
    CAP --> PK
    PR --> PK
    ENV["Provider boundary: local by default; hybrid records data_disclosed"]
    ENV --> PK
```

The chat is bounded by what the environment actually holds:

- **Knowledge:** recorded cases, subjects, ontology assertions, signed records, admitted documents. Supersession is preserved; facts are not deleted to make a change look clean.
- **Memory:** session history and unreviewed uploads. Decays; never grounds.
- **Wisdom:** reviewed operator copy and declared policy. Version + reviewed date; revision-gated.
- **Intelligence:** the model. Swappable; its output is always labelled inference.

Remote providers (for hybrid mode) are policy-gated; retrieval and session history are not sent to a remote provider. `data_disclosed` on the receipt records what was sent. Air-gapped deployments can run fully locally.

---

## 6. How the controls are checked

- Closed vocabularies and deterministic gates, not model self-attestation.
- Fixed probes: generated paraphrase/mutation families for routing; train/val/test calibration for the capability matcher; rule-of-three bounds on false matches.
- Packet, trust, permission and receipt invariants are tested as code, with static pins where there is no React runner.
- Control catalogue maps each control to code, test, owner role, framework hint and residual limit.
- Honest limits are documented: out-of-sample extractor generalisation failed; no external assurance opinion; fixed-probe zero is a bound, not a production guarantee.

---

## 7. Six views of one signed record

"Accountability", "transparency", "compliance", "governance", "assurance" and "insurance" are often used as if they were separate systems. They are different questions about the same governed decision. PersonaVault does not produce six documents: one signed Decision Record (CDO), its receipts and its verifiers can answer each question, within stated limits.

```mermaid
flowchart TB
    CDO[("Signed CDO with admitted fields, hashes and chair signature")]
    R[("Turn receipts and action receipts")]
    V1["Accountability — who acted"]
    V2["Transparency — what was seen"]
    V3["Compliance — which rules were declared"]
    V4["Governance — which gates constrained the act"]
    V5["Assurance — can integrity be verified"]
    V6["Insurance — can risk be assessed from evidence"]
    CDO --> V1
    CDO --> V2
    CDO --> V3
    CDO --> V4
    CDO --> V5
    CDO --> V6
    R --> V1
    R --> V5
    R --> V6
```

| View | Question it answers | CDO field or artefact | Limit |
|---|---|---|---|
| Accountability | Who signed, under which actor, key and model composition? | Chair signature and key id, actor ids, AIBOM hash, action receipts | Key binding is not proof of real-world identity |
| Transparency | What evidence was available and what was rendered? | `knowledge_state`, evidence hashes, `presentation_state`, redacted hash-bound disclosure view | Proves what was rendered and when, not that it was read or understood |
| Compliance | Which declared rules were checked and what was left open? | Control catalogue, claim matrix, adequacy and completeness findings, compliance export | Mapping controls is not conformance or certification |
| Governance | Which gates constrained the act before it was signed? | Pre-AI commitment hash, admission contract, authority grants, HITL records, coverage states | Records that gates ran; does not prove the gates were wise |
| Assurance | Can another party verify the bytes without the platform? | Offline Python/browser verifiers, frozen challenge kit, parity tests | Verifies bytes and signatures, not clinical truth; no external opinion exists |
| Insurance | Can a risk carrier assess the evidence behind a decision? | Signed receipts, disclosure profile, evidence ledger, audit pack | Supports an assessment; cannot assert coverage, pricing or acceptance |

The CDO is the substrate; the six views are queries and projections over it. A redacted disclosure profile is derived from a signed receipt, not a second signature. No view upgrades the truth of another: verified bytes are not a correct diagnosis, and a compliance mapping is not a regulatory approval.

### Chain of custody — the temporal spine

Chain of custody is the recorded sequence of *handling* of an artefact: which source produced it, who held or changed it, when, under which authority, and which signed artefact supersedes it. It is not a seventh view; it is the continuity that makes accountability and assurance possible.

In PersonaVault it is derived from records that already exist: source hashes, the append-only message stream, the pre-AI commitment, action receipts, decision traces, the chair-signed CDO, `parent_artifact_id` and `prior_cdo_hash` on amendments, governance events, and the offline verifier that walks the hashes. "Show the chain of custody for artifact-X" is answered from those signed records deterministically, not by a model.

The limit matters: the chain proves recorded transitions and hash continuity, not every real-world handling step. There is no independent trusted timestamp or notary, no cryptographic erasure, and completeness is relative to the declared universe. A trail does not make a decision correct.

## 8. Human oversight as a dynamic control

A public practitioner article by Kevin Neary, [*Human Oversight Is a Dynamic Control*](https://www.linkedin.com/pulse/human-oversight-dynamic-control-kevin-neary-cqzcf/) (1 Dec 2026), argues that the effectiveness of human review changes with confidence, workload, workflow design and expertise — often without any change to the governance document. Its closing instruction is: **test the reviewer, not only the output**.

That distinction is useful here because PersonaVault currently evidences the *act* of oversight, not its *quality*. The signed record can show what the human did; it cannot show whether the human noticed what mattered.

| Dimension of oversight | What the signed record can show | What it does not show |
|---|---|---|
| Detection | A disposition and reason were recorded; an override or rejection happened | Whether a subtle error, omission or inconsistency was actually noticed |
| Challenge | Recorded reasons, requests for further evidence, dissent entries, pre-AI commitment | Whether the reviewer reached an independent conclusion rather than accepting the recommendation |
| Intervention | HITL results, action receipts, authority grants with a named owner | Whether the reviewer could and would intervene under different volume or time pressure |
| Capacity | Counts of dispositions, decisions and events in the ledger | Review time, workload, queue depth or a threshold at which scrutiny degrades |
| Competence | Actor identity, role and authority at the time of the act | Periodic practical assessment or maintenance of the skill needed to challenge the system |

The honest position: the CDO and receipts make oversight *attributable and auditable*. They do not yet make it *measured as a control*. Controlled error-injection exercises, review-quality measures and periodic competency checks are open work, not shipped features. This is attributed to the article as a public practitioner framing; it is not an endorsement of that methodology and no external assurance opinion exists.

## 9. Questions worth discussing

1. **The decision boundary.** "Where should a person decide?" — in PersonaVault: at the pre-AI commitment, at each per-item disposition, and at the chair signature. The AI proposes and is sealed; it never signs. Is that the right location for the boundary in a high-stakes board?
2. **Evidence of oversight.** Which *evidence* should an adoption framework require beyond a policy statement? Coverage states, deterministic refusals, the packet contract and fixed probes are a candidate answer — a mechanism, not an endorsement or certification.
3. **Before-disclosure state.** The hash-bound pre-AI commitment records what the chair planned before the AI spoke. What would make that acceptable to an assessor for transparency and human oversight?
4. **Teaching and research use.** The room + receipt chain is a compact case for product discovery, technical architecture and prototyping: it shows where a deterministic harness ends and a model begins. It can be taught with honest failure modes included.
5. **Product and commercial shape.** For a deep-tech product, which part is the durable wedge: the model, the retrieval, or the evidence contract? PersonaVault takes the position that it is the governance substrate. What proof would an investor or an institutional buyer require?
6. **Deployment path.** Installed DIU packs, per-environment policy and local-first operation are the adoption surface. Would a scoped pilot be credible, and what governance evidence would it need to produce?
7. **Independent assurance.** What would count as independent review: a redacted hash-bound disclosure view, a reproducibility pack, or an independently implemented verifier? No external assurance opinion exists today.
8. **Open research.** Evaluating whether human oversight is *meaningful* is still open. Cryptography cannot prove independent cognition, and the out-of-sample evaluation failed its pre-registered criterion. That is a genuine joint research question, not a marketing claim.

**Suggested opening:** "Where should a person decide? PersonaVault records that moment: the chair commits a hashed plan before the AI is invoked, the AI output is sealed as a recommendation, and the signed decision record is verifiable offline. What would make that evidence shape useful in your setting?"

---

## What this brief does not claim

- No regulatory certification, no ISO 42001 audit, no external assurance opinion.
- No claim of general model independence; only conditional invariance on a declared case set.
- No claim that a signature proves clinical correctness or that a pre-AI commitment proves independent judgement.
- No claim that the deterministic sanitizer catches every injection pattern.

**Sources in this repository:** [the horizontal claim](../references/claim-boundaries.md), [claim matrix](../references/claim-matrix.md), [mitigation register](../references/mitigation-register.md), [conformance self-assessment](conformance.md), [sovereign decision evidence](sovereign-decision-evidence.md), [third-party audit path](third-party-audit-path.md), [CDR 1.0 specification](../protocols/cdr/v1/specification.md), and [current status](../STATUS.md).
