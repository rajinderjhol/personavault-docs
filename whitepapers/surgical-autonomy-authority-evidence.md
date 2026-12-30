# Authority Evidence for Surgical Autonomy

## From decision rights to offline-verifiable proof

---

### Status

This is a **perspective whitepaper**, not a peer-reviewed article, regulatory
submission, legal opinion, clinical guidance, certification or product
datasheet. It is a public framing note accompanying a **synthetic** candidate
DIU pack (`surgical-autonomy-authority`, v0.1.0) and synthetic challenge kit
(`challenge-kit-surgical-autonomy-v2/`). It is not validated market demand. No
buyer, hospital, manufacturer, professional society, insurer, regulator or
standards body has endorsed it, and no real clinical, robotic or operational
deployment is claimed.

The external white paper discussed below (*Who Decides in the OR?*, Shaikh,
Crescent Strategy Consulting, November 2026) is a strategy paper, not our
endorsement, and its author has not reviewed or endorsed this implementation.

**Date:** 2026-12-30

---

### Abstract

Surgical robotics is acquiring autonomy one task at a time, while connected
platforms make it possible for a model's behavior to change across many
operating rooms at once. The gate that answers *may this task be marketed for
this use?* is becoming clearer. The questions an operating room actually runs
on remain unanswered in most institutions: who enabled this task here, for
this procedure and patient; who may invoke it and with what confirmation; who
can interrupt or take over; who approved a behavior change that reaches the
whole fleet; which version is pinned or deployed at this site; and who can
roll it back?

This paper argues that those questions need more than policy language or another
log. They need an **authority-evidence layer**: a portable, tamper-evident
record that separates action-axis rights (enablement, invocation,
supervision/interruption, accountability) from learning-axis rights
(contribution, adoption, update authority, stewardship), binds the authority
chain and displayed terms, and can be checked offline by a third party without
trusting the manufacturer, hospital or vendor platform.

We demonstrate a synthetic candidate pack and a reproducible offline fixture
that records one task-pause/confirmation decision and rejects a one-character
tamper. The fixture proves record integrity, sequence, mandate binding and
declared authority capture. It does **not** prove that a surgical task was
safe, clinically correct, legally sufficient or FDA/ISO conformant. That
boundary is the point: evidence of authority is not an allocation of liability
and not a substitute for safety engineering.

---

### 1. Two axes, one missing record

A recent strategy white paper, *Who Decides in the OR? Decision Authority for
Autonomous Surgical Systems* (Sabeen Shaikh, Crescent Strategy Consulting,
November 2026), organises the problem along two axes:

| Axis | Decision rights |
|---|---|
| **Action** — what the system may do in this room | **Enablement** (which cleared tasks are switched on, for which procedures, surgeons or patient populations, and who decided); **invocation** (who may start a task, with what confirmation); **supervision/interruption** (who can stop it, how fast, by what means, and how the whole OR team is trained); **accountability** (who answers when a task errs — distinct from legal liability) |
| **Learning** — what the system becomes over time | **Contribution** (what local procedures teach a shared model; opt-in/out, per-procedure or per-surgeon controls, sovereignty/consent); **adoption** (whether and when an update reaches these robots; version pinning, staged rollout, local validation); **update authority** (who approves a behavior change that propagates across the fleet); **stewardship** (who can halt, roll back or quarantine a behavior, at what level, with shared incident visibility) |

The white paper's central distinction is that **clearance is not
authorization**. A regulatory marketing authorization permits a manufacturer
to offer a device for a labeled use; it does not decide whether a task is
enabled at a particular hospital, for a particular surgeon or patient, or who
may invoke, interrupt, adopt, pin or roll it back. The paper also identifies
four properties a credible authority framework should have: it is **legible**,
**auditable**, **overridable**, **proportionate** and **revisable**.

Its warning is practical: if the ecosystem does not write these rights down,
defaults will. They may come from vendor contract silence, from the first
serious adverse event litigated in public, or from another jurisdiction's
configuration. The American Medical Association's 2026 governance framework
for agentic AI assuming clinical functions points in the same direction:
accountability should follow authority, control, knowledge of risk and the
ability to prevent or mitigate harm — factors that in an OR point to different
parties at once.

---

### 2. Why existing logs and signatures are not enough

Hospitals already have electronic records, quality-management systems,
credentialing files and incident reports. Robot manufacturers have telemetry,
change-control dossiers and predetermined change plans. Regulators have
premarket review. None of them, by itself, provides an **independent,
portable, offline-verifiable authority record** that a third party can check
without trusting the party that produced it.

Four gaps recur:

1. **Logs record events, not authority.** An event log may show that a task
   ran or that a prompt was approved. It rarely names who enabled the task for
   that procedure, who was authorised to invoke it, who could interrupt it,
   or which institutional policy and credentialing scope applied.
2. **A signature on a prompt is not evidence of oversight.** When a system
   pauses and asks for confirmation, the same human may tap a prompt designed
   to be tapped under time pressure. A useful record binds what was actually
   displayed, when, by which authority, and whether the human could decline or
   hand back — and treats that as exposure, not proof of comprehension.
3. **An update is a clinical decision at fleet scale.** A behavior change can
   alter how many robots act in operating rooms that never saw the case that
   taught it. The record needs who approved the change, which hospitals
   adopted it, which pinned a prior version, and who could quarantine or roll
   it back.
4. **Self-attestation conflicts with accountability.** If the manufacturer's
   or hospital's own platform is the only holder of the record and the only
   verifier, an outside insurer, court, regulator or counterparty is asked to
   trust the party whose conduct is in question.

The same issue appears in the legal literature. Cheong et al.
(*AI Agents Are Not Agents*, arXiv:2612.11930v1, December 2026) identify
evidence of authorization and execution, and accessible evidence for affected
parties, as open research needs in AI delegation. The record should connect
what was displayed, what permission was granted, what action was attempted,
and what was confirmed — and keep a model's own account separate from
confirmation by the executing system.

---

### 3. What an authority-evidence record contains

The candidate `surgical-autonomy-authority` pack (v0.1.0, `contract_version: 2`,
in the private implementation repository) is a declaration, not a new runtime
controller. It sits beside the robot's
brain, fleet controller and safety-rated protection. It gives the governed
decision harness a domain vocabulary for authority evidence:

**Action-axis fields**
- enablement decision owner, scope and institutional policy reference;
- invocation authoriser and the confirmation displayed terms;
- interruption / takeover authority, means and team training;
- operational accountability owner — explicitly separated from legal
  liability, which this record does not allocate.

**Learning-axis fields**
- contribution decision (opt-in/opt-out/not applicable) for site, procedure or
  surgeon;
- adoption decision (adopt, pin previous version, defer for local validation,
  reject) and version pin;
- update authoriser and the declared change-plan/label reference;
- stewardship rights: who can halt, roll back or quarantine, at what level.

**Authority chain and execution**
- separate references for regulatory label/clearance/PCCP, institutional
  policy, credentialing, patient consent, displayed-terms hash and
  executor/device confirmation;
- evidence classes with declared authority (for example, institutional policy
  as binding; sensor telemetry as grounding with declared qualifiers;
  AI suggestions as advisory);
- pre-AI human plan, sealed advisory AI output, human disposition, rationale,
  transcript binding and a version chain.

The pack declares ten policies (including four action-axis and four
learning-axis block rules that fire on dedicated missing-authority signals,
not on every decision), eighteen signal patterns, and four behavioural
conformance vectors. A strict contract check reports zero errors and zero
warnings for the signed compiled pack.

These declarations are **descriptive governance rules**. They do not prove
that an institution actually followed them, that a device label is accurate,
that a model is safe, or that an adverse event could not occur.

---

### 4. A synthetic, reproducible proof

To make the concept concrete without exposing patient data or operational
detail, a synthetic fixture was built through the real signing path and
published in [`challenge-kit-surgical-autonomy-v2/`](../challenge-kit-surgical-autonomy-v2/README.md).

The scenario is fictional OR-2026-014: an autonomous suturing step pauses on a
tissue-tracking confidence drop and requests surgeon confirmation. The
synthetic record contains:

- a pre-AI plan to confirm the displayed tracking state and enablement scope
  before resuming, with handback available if unclear;
- four evidence entries — case summary, institutional policy RS-2026.4, device
  label/change plan v2.4.1, and a prior safety review marked
  `retrieved_but_excluded` from the advisory AI context;
- an advisory AI recommendation to resume under direct console supervision;
- a surgeon decision approving continuation under direct supervision with
  action-axis, learning-axis and authority-chain fields;
- a signed institutional mandate from a governance committee, a distinct
  signing key from the chair and platform, a displayed-terms hash, an
  executor-confirmation reference and an ordered timeline;
- a tampered twin with a coherent, internally consistent rewrite of the
  rationale and canonical string, which no longer matches the signature.

The 60-second test, from this repository:

```sh
python verifier/verify_cdr.py challenge-kit-surgical-autonomy-v2/sa-01-valid-task-authorization.json
# DECISION INTEGRITY: VALID; IDENTITY: UNPROVEN; 24 checks including
# Signed mandate, Pre-AI commitment, Frozen DQI snapshot and Legal floor

python verifier/verify_cdr.py challenge-kit-surgical-autonomy-v2/sa-02-tampered-rationale.json
# INVALID, fails at CDO hash
```

The standalone browser verifier (`verify_cdr_standalone.html`) runs offline
and reproduces the same valid/invalid outcomes without a network connection or
account. The kit publishes TEST ONLY public keys so a reader can compare the
institution's mandate key with the chair and platform keys.

### What the proof establishes

- exact receipt bytes, chair signature, platform system receipt and signed
  mandate integrity;
- ordering of pre-AI plan, evidence capture, advisory AI output, human
  decision and attestation;
- presence of the declared action-axis, learning-axis, authority-chain,
  displayed-terms and executor-confirmation fields inside the signed bytes;
- detection of a coherent tamper at the CDO hash;
- offline verification without trusting PersonaVault.

### What it does not establish

- that the task was safe, clinically correct, appropriate or well performed;
- that the institutional policy, device label, guideline or protocol is sound;
- that the model actually used the recorded prompt/version at runtime, or that
  a device enforced the stated limits;
- that the human understood the displayed terms or made a non-automatic
  decision (the record captures exposure, not attention);
- that the named signer is the real-world person without an independent signer
  anchor;
- legal liability allocation, insurance acceptance, FDA/ISO/clinical
  compliance or regulatory sufficiency.

The pack and kit are synthetic conversation artifacts. They do not include a
real OR workflow, vendor connector, robot or fleet integration, runtime
authorization, version-pinning runtime or production deployment. The
learning-axis update/adoption/rollback scenario is now also demonstrated by the
synthetic public [`challenge-kit-learning-authority/`](../challenge-kit-learning-authority/README.md)
(pin previous version, quarantine, contribution opt-in, update authority and
stewardship fields in a signed CDO with a tampered twin); it remains synthetic
evidence of declared fields, not fleet enforcement.

---

### 5. Who this is for, and questions still open

The white paper's audience is manufacturers, health systems, surgeons and
professional societies, liability carriers, patient advocates and regulators.
This public proof is meant to help those conversations start with an artifact
rather than a slogan:

- **Surgical robot manufacturers:** which update and change-plan rights are
  you prepared to share, and how can a hospital or regulator verify what was
  approved, adopted, pinned or rolled back?
- **Health systems and surgical governance:** who enables a cleared task here,
  who may invoke it, who can interrupt it, and what does your procurement
  contract actually say?
- **Surgeons and societies:** what may be delegated, what must never be, and
  how does credentialing reflect task-level autonomy?
- **Liability carriers and brokers:** what evidence would let you price shared
  accountability when no single party holds every factor — authority, control,
  knowledge and ability to prevent harm?
- **Regulators and standards bodies:** where does the marketing gate end, and
  how should authority evidence be structured, anchored and reviewed?
- **Patients and advocates:** what should patients be told, and what standing
  should they have over their data and the use of AI in their procedure?

Open implementation questions include: independent signer anchors and
revocation; real device/executor confirmation bound to the record; shared
incident visibility across sites without exposing patient data; classification
and disclosure controls; the learning-axis receipt fixture; how evidence
records map to procurement, claims and insurer review; and whether an open
authority-evidence format should be standardised. None of these is claimed as
solved.

---

### 6. Boundary

This whitepaper and the accompanying kit are offered as a transparent starting
point, not a certification. The record proves integrity, sequence, attribution
and declared authority capture for a synthetic fixture. It does not make a
robot safe, decide who is liable, establish clinical correctness or satisfy a
regulator. PersonaVault does not control robots, actuators, fleets or
safety-rated stop functions, and does not claim to replace an eQMS, change
control, incident system or clinical judgement.

If the authority questions above matter to your institution, the useful next
step is a narrow discovery conversation anchored in one real or realistically
redacted decision or update process — not a platform demo. The fixture is
published so the conversation can start from something you can break.

---

### References

1. Shaikh, S. *Who Decides in the OR? Decision Authority for Autonomous
   Surgical Systems.* Crescent Strategy Consulting, November 2026. (Strategy
   white paper; not legal, regulatory, medical or investment advice.)
2. Cheong, I., Hua, W., Zhang, J., Mahari, R., South, T., He, Z., Pentland, A.
   and Pei, J. *AI Agents Are Not Agents: A Research Agenda for Fiduciary
   Duties and Accountability in AI Delegation.* arXiv:2612.11930v1, 7 December
   2026. <https://arxiv.org/abs/2612.11930v1>
3. U.S. Food and Drug Administration. *Robotically-Assisted Surgical Devices:
   Premarket Submissions.* Draft Guidance for Industry and FDA Staff, issued
   25 September 2026 (nonbinding draft). As cited in Shaikh (2026).
4. U.S. Food and Drug Administration. *Marketing Submission Recommendations for
   a Predetermined Change Control Plan for Artificial Intelligence-Enabled
   Device Software Functions.* Final guidance December 2024; current version
   issued 18 August 2025. As cited in Shaikh (2026).
5. American Medical Association. *A Governance Framework for Agentic AI
   Assuming Clinical Functions.* October 2026. As cited in Shaikh (2026).
6. ISO 10218-2 (industrial robots), ISO/TS 15066 (collaborative robots) and
   IEC 61508 (functional safety) — declared reference sources in the candidate
   pack, not loaded standards and not a conformity claim.
7. Accepted public claim boundary: [`references/claim-boundaries.md`](../references/claim-boundaries.md)
   and [`references/claim-matrix.md`](../references/claim-matrix.md). Where
   this whitepaper and `STATUS.md` conflict, `STATUS.md` wins.
