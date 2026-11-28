# Domain Intelligence Unit (DIU) packs

A DIU pack is a vertical declaration of vocabulary, decision kinds, evidence sources, and AI action perimeter. It does not add new substrate code; it tells the same governed-decision harness what a decision *means* in a domain.

This folder publishes one evidence-led paper per released pack. Each paper states:

1. what domain decision the pack governs;
2. what the pack declares;
3. what is proven by compiler, conformance vectors, or receipts;
4. what the pack explicitly does **not** claim;
5. what a builder or reviewer can reuse.

Papers here are not marketing briefs and not certifications. `STATUS.md` wins on conflicts.

## Cross-regime reference

- [Decision Evidence Lens](DECISION_EVIDENCE_LENS.md) — where a signed decision record is relevant across regimes, and what it does not establish. A mapping aid from secondary and primary sources, not legal advice or a conformance matrix. The insurance section maps supervisory questions from the NAIC Model Bulletin, FINMA Guidance 08/2024, the EU AI Act and GDPR Article 22.

## Released pack papers

| Pack | Paper | Status |
|---|---|---|
| Robotics | [Robotics Intelligence](robotics/paper.md) | Strict v2, signed, simulator gateway; no hardware control |
| Swiss contract review | [Contract Intelligence — Swiss Law](contract-ch/paper.md) | Strict v2, signed, Swiss engagement authority, conformance vectors; no legal advice or admissibility claim |
| Insurance | [Insurance Intelligence](insurance/paper.md) | Strict v2, signed, governed authority and conditional Article 22 oversight, three conformance vectors; no compliance, correctness or admissibility claim |
