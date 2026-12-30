# PersonaVault

**A governed decision operating system for regulated organizations.**

PersonaVault lets AI assist high-stakes decisions without letting it own them. Each deliberation produces a **Cryptographic Decision Receipt (CDR)**: a signed, offline-verifiable record of what the human knew before the AI spoke, the exact advice the AI gave, the evidence available at that moment, and what the human did with that advice. Models generate intelligence; PersonaVault accumulates it. The customer's own experts are the reward signal, and the provenance-backed knowledge they create becomes more valuable the longer the system is used.

The substrate is the foundation. The product is the packs: the implementation repository carries eighteen Domain Intelligence Units — clinical, legal, insurance, compliance, security, procurement, tax, robotics, employment, education, community contribution, document sharing, and the synthetic candidate `surgical-autonomy-authority` pack — that give each domain its own vocabulary, form, decision kinds and AI action perimeter.

This repository is the **public evidence layer** for PersonaVault: the papers, whitepapers, specifications, benchmark, challenge kits, assurance and trust-boundary references, and evaluator guides. The implementation lives in a separate private repository.

> **Current implementation status:** [STATUS.md](STATUS.md) (reviewed 2026-12-31). It supersedes older claims in the paper and benchmark material. PersonaVault is a separate system from VeriLinkOS; no interoperation is defined or claimed.

## Start here

| If you want to… | Read |
|---|---|
| Understand the product and its domains | [Packs and Domain Intelligence Units](enterprise/packs-and-dius.md) · [DIU pack papers](diu-packs/README.md) |
| Get a short architecture brief on human + AI decisions | [Governed human + AI decisions](enterprise/governed-human-ai-decisions.md) |
| Check regulatory alignment | [Conformance self-assessment](enterprise/conformance.md) |
| Answer a sovereign / hospital procurement review | [Sovereign decision evidence pack](enterprise/sovereign-decision-evidence.md) |
| Give an auditor something to test | [Third-party audit path](enterprise/third-party-audit-path.md) |
| Trace how a learned belief came to exist | [Knowledge Provenance Graph](references/knowledge-provenance.md) |
| See what a receipt proves and does not, and the evidence/trust boundaries | [The horizontal claim](references/claim-boundaries.md), [claim matrix](references/claim-matrix.md) and [assurance and trust boundaries](references/assurance-trust-boundaries.md) |
| See which AI-risk mitigations we report | [Mitigation register (PRIMER)](references/mitigation-register.md) |
| Understand receipt status and mandatory quality gates | [Receipt quality specification](references/receipt-quality-specification.md) |
| Compare our record shape with current self-improvement research | [Continual RSI research note](references/continual-rsi-research-note.md) |
| See the record format for governed learned rules | [Attempted-change library](references/attempted-change-library.md) |
| Verify something yourself | [Run the benchmark](#run-the-benchmark) or [challenge the verifier](#challenge-the-verifier) |
| Read the argument | [Beyond AI Audit Trails](#papers) |

## Papers

- [Beyond AI Audit Trails: The Three Foundations of Verifiable Decision Evidence](academic/three-foundations/paper.md) — v3.4, 2026-12-31. [Abstract](academic/three-foundations/abstract.md) · [References](academic/three-foundations/references.bib). The paper argues that **sequence**, **provenance**, and **authority** are three separate evidence claims, and offers a benchmark that tests them against a runnable verifier. The old root path is preserved as a [redirect stub](three-foundations.md).
- [Defensible Autonomy: Cryptographic Decision Receipts as an Evidentiary Bridge Between Automation Bias and Hindsight Liability](academic/defensible-autonomy/paper.md) — working draft. [Abstract](academic/defensible-autonomy/abstract.md) · [References](academic/defensible-autonomy/references.bib). A framing paper about what a signed decision record can and cannot establish when a human departs from AI advice; includes [Exhibit A](academic/defensible-autonomy/exhibits/exhibit-a-kit-valid.json) and a freshly signed [override exhibit](academic/defensible-autonomy/exhibits/exhibit-b-override.cdr.json).
- [Companion Mappings: DSES and DES onto the CDO](academic/mappings-dses-des-cdo/paper.md) — v0.2, 2026-11-05. Field-by-field mapping to the three-foundations paper.

## Whitepapers

- [A Verifiable Decision Layer for Clinical AI](whitepapers/verifiable-decision-layer-for-clinical-ai.md)
- [Measuring Clinical Judgment](whitepapers/measuring-clinical-judgment.md)
- [Sovereignty Claims Need Evidence](whitepapers/sovereignty-claims-need-evidence.md)
- [Models Propose, the Control Plane Disposes](whitepapers/models-propose-control-plane-disposes.md)
- [Authority Evidence for Surgical Autonomy](whitepapers/surgical-autonomy-authority-evidence.md) — perspective whitepaper for the synthetic candidate surgical-autonomy pack, `challenge-kit-surgical-autonomy-v2/` and `challenge-kit-learning-authority/`; not a clinical, regulatory, safety or liability claim.
- [The Human Oversight Evidence Gap](whitepapers/human-oversight-evidence-gap-2027.md) — perspective whitepaper for insurers and reinsurers on proving AI-assisted human oversight in 2027; accompanies `challenge-kit-insurance-v2/` and is not legal, underwriting or compliance advice.

## Specification and boundaries

- [CDR 1.0 specification](protocols/cdr/v1/specification.md)
- [Claim matrix — what we can say, and what proves it](references/claim-matrix.md)
- [Mitigation register — PRIMER reporting view](references/mitigation-register.md)
- [The horizontal claim — what the CDR proves and does not prove](references/claim-boundaries.md)
- [Assurance and trust boundaries — evidence classes, claim results and trust dependencies](references/assurance-trust-boundaries.md)
- [Continual RSI research note — prediction, context and re-qualification](references/continual-rsi-research-note.md)
- [Attempted-change library — record format for learned rules](references/attempted-change-library.md)

## Run the benchmark

```sh
cd benchmark
./verify_demo.sh
```

That runs the offline verifier against the paper's reference case. The output ends with `DECISION INTEGRITY: VALID` and lists `Pre-AI commitment` among the passed checks. The full table — ten records, ten artifact classes, and the findings behind them — is in the [benchmark README](benchmark/README.md). The bundled verifier is a frozen snapshot; read its version note before interpreting results.

## Challenge the verifier

The [`challenge-kit/`](challenge-kit/README.md) is a frozen signed receipt, its one-character tampered twin, and a standalone browser verifier with no network dependency. Try to break it and [file a finding](challenge-kit/FINDINGS.md). The expected results, the threat model, and the limits of what a valid receipt proves are stated up front in the kit's README. The [current offline verifier](verifier/README.md), the frozen v1 kit (18 checks), the [`challenge-kit-v2/`](challenge-kit-v2/README.md) `cdo.v2` fixture (26 checks) and the [`challenge-kit-v3/`](challenge-kit-v3/README.md) hybrid PQ co-signature fixture (27 checks; Python verifier) are alongside it; the kits are versioned snapshots.

The [`community-contribution-sample/`](community-contribution-sample/README.md) is a synthetic `community-contribution` v1.0 receipt, tampered twin and standalone offline browser verifier for a community Seed → Sunflower contribution assessment (22 Python checks). It is a demonstration fixture, not a real community record or payment claim.

The [`challenge-kit-surgical-autonomy-v2/`](challenge-kit-surgical-autonomy-v2/README.md) is a synthetic surgical-autonomy authority-evidence fixture (task pause/confirmation, signed mandate, authority-chain and displayed-terms fields, valid + tampered twin, standalone offline browser verifier; 24 Python checks). It accompanies the [surgical autonomy whitepaper](whitepapers/surgical-autonomy-authority-evidence.md) and a candidate DIU pack; it is not a real clinical/OR record, regulatory clearance, safety certification or liability-allocation claim. The earlier `challenge-kit-surgical-autonomy/` v1 snapshot remains frozen.

The [`challenge-kit-insurance-v2/`](challenge-kit-insurance-v2/README.md) is a synthetic insurance underwriting referral fixture (pre-AI commitment, delegated authority mandate, excluded regulatory notice, human override of an AI bind recommendation, valid + tampered twin, standalone offline browser verifier; 26 Python checks). It accompanies [The Human Oversight Evidence Gap](whitepapers/human-oversight-evidence-gap-2027.md); it is not a real insurer/reinsurer/policyholder record, underwriting advice, regulatory compliance evidence or liability-allocation claim. The earlier `challenge-kit-insurance/` v1 snapshot remains frozen.

The [`challenge-kit-learning-authority/`](challenge-kit-learning-authority/README.md) is a synthetic learning-authority fixture for a surgical fleet update (contribution opt-in, adoption/version pinning, update authority, stewardship/rollback; pre-AI commitment, signed mandate, excluded post-market signal, valid + tampered twin, standalone offline browser verifier; 24 Python checks). It closes the public demonstration gap for the learning axis; it is not a real fleet, device, hospital or regulatory record or enforcement claim.

## What this repository is not

It is not the product implementation. The Clinical Decision Object, its pipeline, the compiler, and the internal engineering records live in a separate private repository. This repo contains what a reader needs to evaluate the claims.

It does not claim that a conforming record documents a good decision or proves human understanding, independent judgment or competence. Cryptography proves integrity, sequence binding and attribution under the declared trust model, not independent cognition or truth; the offline verifier cannot check that the declared evidence universe was complete. PersonaVault is evidence infrastructure, not a medical device, assessor, credentialing body or competence authority, and it does not give clinical advice.

## Repository structure

See [FOLDER_STRUCTURE.md](FOLDER_STRUCTURE.md) for the full taxonomy and naming rules: `academic/` for papers, `enterprise/` for evaluator and buyer guides, `diu-packs/` for Domain Intelligence Unit papers, `whitepapers/` for long-form arguments, `protocols/` for versioned specifications, `references/` for claim-boundary documents, `benchmark/` for the ten-record suite, `verifier/` for the current offline verifier, `challenge-kit/`, `challenge-kit-v2/`, `challenge-kit-v3/`, `challenge-kit-surgical-autonomy-v2/`, `challenge-kit-insurance-v2/` and `challenge-kit-learning-authority/` for the current synthetic kits (the original `challenge-kit-surgical-autonomy/` and `challenge-kit-insurance/` v1 snapshots remain frozen), and `community-contribution-sample/` for the synthetic community-contribution receipt sample.

## Cite

> Jhol, R. (2026). *Beyond AI Audit Trails: The Three Foundations of Verifiable Decision Evidence* (v3.4). https://github.com/rajinderjhol/personavault-docs

The benchmark's format is not yet a published specification. If you want to add a record or compare your verifier against the ten records here, open an issue.
