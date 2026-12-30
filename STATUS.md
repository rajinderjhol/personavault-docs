# Implementation Status — PersonaVault

Last reviewed: 2026-12-31 (learning-authority synthetic kit, v2 corrected kits, claim-level assurance and trust boundaries added)

> **DIU pack papers:** [Robotics Intelligence](diu-packs/robotics/paper.md) and [Contract Intelligence — Swiss Law](diu-packs/contract-ch/paper.md) are evidence-led pack papers. Both describe strict-v2, signed packs and their proof boundaries; neither claims hardware control, legal advice, certification, or admissibility.

> This page records the current public evidence baseline and the private
> implementation status it reflects. The implementation lives in a separate
> private repository; this public repository carries the papers, specification,
> benchmark, challenge kits, verifier and evaluator guides.
> It is a separate system from VeriLinkOS: there is no defined interoperation,
> shared trust anchor or cross-verification between them. Where this page
> conflicts with the paper or older material, **this page wins**. All claims
> here are about local implementation, not external certification.

## Verification baseline

- Current private-implementation suite: **2,878 tests collected** (2026-12-24).
  Clean full-suite run: **2,862 passed, 8 skipped, 8 xfailed, 0 failed** in
  35:38. This followed an earlier 2026-12-24 run with three stale test
  expectations after refactors (two verify-gate tests still searched
  `scripts/verify.sh` instead of the delegated `scripts/verify_static.sh`,
  and the signing-trace source guard still scanned `governance.py` instead
  of the extracted `governance_signing.py`); all three were fixed and the
  targeted rerun passed (**16 passed**) before the clean full rerun. The
  latest refactor split the ~14.9k-line governance endpoint module into domain
  modules while preserving existing URLs and compatibility re-exports.
  Prior clean full-suite run (2026-12-23): **2,853 collected; 2,837 passed,
  8 skipped, 8 xfailed, 0 failed** in 35:49, including the fixed Alembic
  fresh-install test, Studio UI accountability tests, the Cognitive Lab
  research-note chat lookup and explicit attachment slice,
  access/search/pagination suites and the full targeted backend slices.
  Targeted suites during the slice passed (55 passed for access phase 2,
  access policy, knowledge map, chat document scope, environment owner,
  membership lifecycle, chat-session ownership, deliberation identity/stream
  and fresh Alembic migration; 16 passed for access phase 2, knowledge map,
  document consent visibility and case-document link; 15 passed for unified
  environment search, legacy search, access phase 2 and knowledge map; 49
  passed for pagination, case packs, evidence reconciliation, pack
  composition, consent visibility, search and access phase 2; earlier: 34,
  44 and 23 passed targeted access/session/deliberation/transcript suites).
  Studio Vitest: **16 files, 55 tests passed**; production build succeeded.
- Targeted capability run (2026-12-21, private implementation repository):
  **103 passed** across challenge kits, hybrid PQ co-signature, governed
  actions, HTTP tool gate, signed mandates, external AI binding, disclosure
  policy, completeness attestation, custody guards, local trust and chat-turn
  receipts.
- Subsequent proof-carrying runtime slices (2026-12-22) passed targeted
  suites covering action-path coverage, unified model invocation, held-set
  attempt lineage, anchor policy/freshness, custody contract, portable receipt
  and optional external-time anchor records. These are scoped additions, not a
  claim of universal enforcement or external certification.
- Offline verification: the current Python verifier reports:
  - v1 `challenge-kit/receipt-valid.json`: `VALID`, 18 checks;
  - v2 `challenge-kit-v2/receipt-valid.json`: `VALID`, 26 checks;
  - v3 `challenge-kit-v3/receipt-valid.json`: `VALID`, 27 checks, including
    the Ed25519 chair signature and pure ML-DSA-65 institution co-signature.
  - Tampered twins are rejected.
- **Challenge kits:** three versioned public kits, frozen as snapshots:
  - `challenge-kit/` (v1, 18 checks, standalone browser verifier);
  - `challenge-kit-v2/` (v2 `cdo.v2`, 26 checks);
  - `challenge-kit-v3/` (v3 hybrid PQ, 27 checks with the Python verifier;
    browser verifier fails closed on ML-DSA; see `verification-report.json`).
  The kits are synthetic verifier fixtures, not clinical records.
- **Community-contribution sample:** `community-contribution-sample/` is a
  synthetic `community-contribution` v1.0 receipt (22 Python checks, Ed25519 +
  signed curator mandate), a tampered twin and a standalone offline browser
  verifier; not a real community record, not a payment claim and not a
  per-contribution credit.
- **Surgical-autonomy synthetic kit:** `challenge-kit-surgical-autonomy-v2/` is a
  synthetic task-pause/confirmation authority-evidence fixture for a candidate
  `surgical-autonomy-authority` pack (v0.1.0, contract_version 2), with a
  valid receipt (24 Python checks, including signed mandate, pre-AI
  commitment, authority-chain/action-axis/learning-axis fields and displayed
  terms reference), a coherent tampered twin failing at `CDO hash`, and a
  standalone offline browser verifier. It accompanies
  `whitepapers/surgical-autonomy-authority-evidence.md`. **Not a real OR,
  patient, hospital, manufacturer or regulator record; not clinical guidance,
  regulatory clearance, safety certification, legal finding or liability
  allocation; no robot/fleet integration or validated market demand.** The
  candidate pack's declarations and conformance vectors prove declared policy
  mechanics on synthetic inputs only.
- **Insurance synthetic kit:** `challenge-kit-insurance-v2/` is a synthetic
  specialty-insurance underwriting referral fixture (26 Python checks,
  including signed mandate, pre-AI commitment, frozen DQI snapshot and legal
  floor; a coherent tampered twin failing at `CDO hash`; standalone offline
  browser verifier). It accompanies
  `whitepapers/human-oversight-evidence-gap-2027.md`. **Not a real insurer,
  reinsurer, broker, policyholder or regulator record; not underwriting or
  insurance advice, regulatory compliance evidence, legal finding or liability
  allocation; all entities and keys are fictional TEST ONLY.**
- **Learning-authority synthetic kit:** `challenge-kit-learning-authority/` is a
  synthetic surgical fleet-update fixture (24 Python checks, including signed
  mandate, pre-AI commitment, completeness attestation and legal floor; a
  coherent tampered twin failing at `CDO hash`; standalone offline browser
  verifier). It demonstrates declared learning-axis fields — contribution
  opt-in, adoption/version pinning, update authority and stewardship/rollback —
  in a signed CDO. **Not a real fleet/device/hospital record, not enforcement of
  any update/pin/rollback, not regulatory compliance or liability allocation;
  all entities and keys are fictional TEST ONLY.**
  The earlier v1 `challenge-kit-surgical-autonomy/` and `challenge-kit-insurance/`
  snapshots remain frozen as published; v2 adds the human-decision plan and
  completeness attestation required by `receipt_status.v1` quality gates.
- **Assurance and trust boundaries:** `references/assurance-trust-boundaries.md`
  states evidence classes, claim results, evaluated trust dependencies,
  `NOT_ASSESSED` human-capability claims and the conditional/deferred
  assessment layer.
- **Disclosure profiles:** a signed receipt can be projected into an
  evidentiary or minimal view that keeps hashes, signature and structured
  dispositions but withholds transcripts, narrative and source documents.
  The view is bound to the original by `source_receipt_hash` and a redaction
  manifest; it is not a second signature and must be checked against the
  original receipt.
- **Policy-scoped recipient disclosure:** server-evaluated recipient-role,
  consent-purpose, disclosure-purpose, region-transfer, legal-hold, retention
  and field-allowlist projections with audit events. Projections are derived
  hash-bound views, not second signatures; policy enforcement is
  application-level and is not legal sufficiency, anonymisation proof or
  firewall/DNS egress control.
- **Signer binding:** a published `signer-anchor.v1` document at
  `/.well-known/personavault-trust-anchor.json` binds signing keys to owners
  and institutions. The Python and browser verifiers accept it with
  `--anchor` / an optional argument and report a `Signer anchor` check.
  Under the production deployment profile (`APP_ENV=production`/`prod` or
  `PV_REQUIRE_ANCHOR=1`), the server signing policy/sign guard and Python
  verifier require an active signer anchor by default and fail closed without
  one; local development keeps anchors optional so synthetic fixtures remain
  verifiable without an anchor unless `PV_REQUIRE_ANCHOR=1` or
  `--require-anchor` is set. Browser/standalone verifiers do not read the
  server environment and still need an explicit anchor or signed
  `policy_require_anchor`.
- **Verifier parity:** the current Python and browser verifiers both report
  `DECISION INTEGRITY: VALID` with 17 pass-labels for the signed override
  exhibit. Whole-number floats in the frozen DQI snapshot are normalized at
  signing so both implementations hash the same bytes. Earlier receipts are
  unchanged.

## Shipped capabilities

- **Sequence integrity:** a signed record carries a pre-AI commitment, the
  sealed AI recommendation it relates to, and a chair-authored decision. The
  sign gate refuses a record whose stated commitment withholds its plan.
- **Provenance integrity:** a declared universe of expected evidence, a
  completeness attestation bound at signing, evidence citations on adopted
  items, and a transcript hash bound into the signed decision.
- **Authority integrity:** the chair signs with an enrolled key; consent is
  recorded with a reference kind and status at decision time. Signed mandates
  can be issued, revoked and delegated under narrowing rules; grant checks
  enforce revocation, validity windows, conditions, roles, scopes and mandate
  verification. The signed CDO can carry a hash-bound attribution block and
  mandate envelope.
- **Defensible override path:** the deliberation room records per-item
  adopt/edit/reject/defer dispositions with reasons, a structured
  `override_reason_code` bound to each divergence field, and a pre-sign
  panel showing sealed divergences and evidence contradictions.
- **Subject contestations (backend only):** a subject's challenge to a
  recorded decision can be filed, listed and transitioned through an
  append-only, hash-bound revision chain. The filing actor is recorded, so
  staff can file on a subject's behalf. There is **no** subject login, patient
  portal, subject-held receipt or opt-out.
- **Tool perimeter at the HTTP boundary:** direct tool-execution routes
  enforce the pack's allowed/denied tools; denied and undeclared tools are
  refused and irreversible tools require human approval.
- **Governed action approval rail:** on the covered `ActionAgent` path,
  consequential irreversible tools are queued for durable human approval
  bound to the exact stored payload and signed decision. Approval executes and
  writes a signed outcome receipt linked to the decision hash; rejection calls
  nothing. The demo targets are synthetic and local. This does not cover every
  agent path and provides no production EHR, messaging, calendar or registry
  connectors.
- **External AI output binding:** a declared external AI output can be bound
  into a decision record after a pre-AI commitment exists, carrying output
  hash, model/provider declarations, optional prompt/input hashes, citations
  and observed time. The endpoint does not call a model and does not verify
  that the model ran as declared.
- **Model fingerprinting:** for local Ollama, the runtime model digest is
  recorded when reachable. For remote providers, the model ID is a
  declaration, not a fetched checkpoint; no digest is fabricated. Optional
  digest pins can report pinned or mismatch.
- **Chat-turn receipts:** assistant chat turns can carry a service-signed
  `ctr.v1` receipt with input hash, response, evidence, verdict and model
  fingerprint. This is a service receipt, not a chair-signed decision record;
  attachment failure is logged so the answer is not lost.
- **Advisory DQI v2 (`dqi.v2`):** consent quality, alternatives considered,
  evidence hierarchy, dissent integration, follow-up commitment and temporal
  integrity. It exists in code and tests as a documentation-quality measure;
  production signing currently freezes `dqi.v1`.
- **Advisory replay calibration:** outcome linkage and counterfactual replay
  reports, which never alter signed receipts or approvals.
- **Offline verifier:** `tools/verify_cdr.py` and the standalone HTML verifier
  run without a network connection, account or platform trust. Hybrid PQ
  verification requires the Python verifier; the browser verifier fails
  closed on ML-DSA.

## Claim boundaries — read before quoting

- **DQI is not decision correctness.** It scores how well a decision was
  documented. A high DQI does not mean the decision was right, safe or
  clinically appropriate; a conforming record can document a poor decision.
- **Learning and calibration are advisory only.** No outcome, DQI score or
  replay report changes an integrity check, an approval or enforcement.
- **Learning decisions are inspectable.** Each decision trace records which
  patterns were retrieved, which entered the mutation path, and the exact
  before/after weight delta with the signal's source (user correction or
  judge verdict). This is an audit chain, not proof that a learned pattern
  improved a decision.
- **Pattern mutation can be governed.** An environment may opt in so weight
  changes become hash-bound proposals accepted or rejected by a named human
  actor. Proposals are append-only, and acceptance uses the same mutation
  engine as the default path. Structural maturity and empirical validation
  remain separate. The Learning workspace shows pending proposals and each
  pattern's validation status.
- **Learned patterns can be corrected without erasing history.** An authorized
  compensation records a new, hash-bound event referencing the original
  mutation, with the actor, reason and independent evidence behind the
  correction. The original event is never modified, and a correction never
  advances a pattern's structural maturity.
- **Counterfactual mechanism, not a causal result.** A decision's recorded
  pattern retrieval can be reconstructed with one pattern removed; the report
  shows whether guidance candidates change and whether the pattern's weight
  has drifted since decision time. It cannot show the human's answer would
  have changed. A study-readiness endpoint reports cohort counts and refuses
  an effect size from an underpowered sample. No holdout study has been run.
- **Independent execution evidence (ADR 0030) is available.** A separate
  signed artifact can prove that an action was performed by an independent
  party, bound to the decision by hash, with an `EXECUTED_AS` edge and a
  standalone offline verifier. Forgery, replay, stale, cross-environment and
  self-attested records fail closed. Verified execution is distinct from a
  verified positive outcome; an empty evidence set means the targeting layer
  keeps reinforcement ineligible. A performer must actually record evidence
  before any learning claim can use it.
- **Cohort calibration is descriptive.** An environment-level summary reports
  counts and success rates for attested outcomes with their DQI bands; it
  makes no causal claim and excludes simulation and prediction-evaluation
  outcomes.
- **Sequence integrity is not independent cognition.** Cryptography proves a
  commitment was recorded before the AI output and that the record was not
  altered. It cannot prove the human actually formed an independent judgment.
- **This is not a medical device** and does not give clinical advice. It is
  evidence infrastructure for consequential AI-assisted decisions.
- **The offline verifier cannot check the evidence universe.** It can check
  that the declared universe was recorded and attested; it cannot check that
  the declaration was complete or that the right evidence was available.
- **Verifier parity is artifact-scoped.** Parity is demonstrated for the
  frozen kit and the signed override exhibit; it is not a proof that every
  future receipt will agree across implementations.
- **No external certification is claimed.** ARAS covariates, SCITT, W3C DID
  interoperability and any cross-system conformance remain forward-looking.
- **No interoperation with VeriLinkOS is defined or claimed.** The two systems
  are separate repositories with separate evidence models and separate suites.
- **Model identity is declared unless a local runtime digest is available.**
  A remote model ID is not a verified checkpoint; local digests are recorded
  when the runtime is reachable.
- **External AI binding is declared provenance.** It does not prove that the
  named model ran as declared or that the output was correct.
- **Governed action enforcement is path-scoped.** It covers the governed
  `ActionAgent` approval rail and direct HTTP tool routes; it does not prove
  that every agent or model path is gated. The demo uses synthetic local
  targets and no production hospital connectors.
- **Trusted time is optional and not verified by default.** Receipt and
  local-log times still come from the system clock. An `external_time_anchor.v1`
  record can carry an RFC 3161, OpenTimestamps, transparency-checkpoint or
  declared-external commitment separately from the signed payload, but no TSA
  or transparency network client is shipped. A concrete private witness
  checkpoint token (`private_checkpoint.v1`, Ed25519 over the anchored digest)
  can be provisioned through the local custody profile layer, verified with a
  configured witness public key, and automatically attached to offline bundles
  when a witness key is configured (the bundle verifier checks the token
  signature but warns that witness-key trust must be pinned offline). That is
  a private checkpoint attestation, not a public transparency log or trusted
  wall clock. Without a deployment verifier adapter the record is explicitly
  `token_unverified` or `declared_only`; it does not claim trusted time.
- **Completeness is relative to a declared evidence universe.** The
  attestation covers the declared document/evidence universe. Separately, the
  environment-scoped attempt-lineage boundary records governed action attempts
  with a per-boundary sequence, running count and optional seal; it is a local
  hash chain plus declaration, not universal interception, a transparency log
  or a trusted timestamp.
- **Full receipts contain narrative.** A full CDR includes the decision
  record, canonical payload, transcript and rationale. The default-minimal
  `portable_receipt.v1` projection carries commitments and structured
  dispositions without rationale, transcript, patient-linked evidence, raw
  output or stable identifiers; disclosure profiles and policy-scoped
  recipient projections remain available. The original signed receipt still
  requires separate verification.
- **Signature integrity is not present authority.** A verified signature
  proves the recorded key signed the bytes. A receipt whose signed
  `policy_require_anchor` flag is true fails closed without an anchor, the
  production deployment profile also requires an active signer anchor by
  default in the server signing path and Python verifier, and verifier output
  reports anchor binding, revocation and signing-window freshness. Anchors
  remain installation-published, not external roots.
- **Legal-floor cross-check:** new signed decisions carry consent purposes in
  the signed CDO and a platform-signed `consent_projection.v1` in the
  system-receipt evidence payload. The Python and browser verifiers cross-check
  declared `metadata.pack_legal_bases` and the decision purpose against that
  projection (`Legal floor`); older records without a projection keep legacy
  verification semantics. This validates the recorded consent projection, not
  legal validity or real-world authority.
- **Process-trace visibility:** ordinary environment members receive a
  redacted operational summary (stage/status/timing aggregates without raw
  refs or payloads); raw trace refs/payload require an environment
  owner/admin (or platform admin) and a purpose matching the decision's
  recorded purpose. Cross-purpose and consent-denied trace/metrics reads fail
  closed. This is an operational visibility boundary, not a signature check or
  universal redaction of every diagnostic surface.
- **Studio browser smoke:** a Playwright smoke covers accessible login
  labels/controls, protected-route redirect, Process Trace redacted/raw views
  and Decision Replay redacted/raw views against deterministic mocked API
  responses; it runs in the static/CI gate. Login now persists auth state
  before redirect. This is UI smoke only for those mocked surfaces.
- **Studio live-backend browser E2E:** a separate Playwright suite runs
  against a freshly migrated isolated `personavault_e2e` database, live
  FastAPI backend and Vite frontend. It covers ethics and Swiss legal
  (`contract-ch`) login → deliberation room message and transcript → Review
  Queue submit → browser-generated/enrolled chair key signing with password
  re-auth → receipt CDR verification, plus viewer read-only room + live
  backend write denial, environment-admin Environment Settings vs
  platform-accounts denial, and unknown review/session/receipt error states.
  Non-admin login now redirects away from the admin-only legacy dashboard and
  `ProtectedRoute` waits for auth revalidation on refresh. It runs in a
  dedicated `browser-e2e` CI job (`scripts/verify_browser_e2e.sh`). Scope is
  selected synthetic scenarios/roles/error states on the development default
  environment; it makes no external model/Ollama call, does not cover every
  role, vertical, branch or server-error state, and formal accessibility
  audit, visual regression, production load and penetration testing remain
  open.
- **Trace retention and backup propagation:** the operational trace purge
  deletes only expired unlinked `decision_traces` rows and preserves rows
  linked by artifact/decision id, process-trace payload references or signed
  `process_trace_ref` hashes/run ids; signed artifacts, receipts and
  governance events are untouched. Backups are point-in-time encrypted
  snapshots, so pre-purge backups can retain old unlinked rows until backup
  expiry or a post-restore dry-run/apply purge; restore drills fail on
  orphaned trace artifact references.
  macOS Keychain `platform_wrapped` and a PKCS#11 daemon client adapter exist;
  cloud KMS adapters, scheduled automatic rotation and external roots remain
  open; explicit rotation requests require two distinct non-requester
  approvals.

## Shipped since the last status review

- **Cognitive Lab governed case workspace (2026-12-22).** Studio adds a
  read-only case workspace shell over existing case-summary, document and
  evidence-readiness APIs. Research notes and hypotheses are append-only,
  revisioned, audited, explicitly `non_evidence` working material; they can be
  promoted only by explicit human action to an evidence request (with owner,
  due date, evidence type and fulfil/cancel resolution metadata), to a
  working claim proposal in the existing evidence-reconciliation ledger, or
  to a separate ingested document snapshot created through normal document
  intake with provenance linking back to the note revision; the source note
  remains non-evidence and the snapshot is not automatically authoritative.
  Promotion history links notes to claims, adjudications, document snapshots
  and decision records. Chat can deterministically retrieve case research
  notes and evidence requests without a model call; a selected note can be
  explicitly attached as non-evidence working context, clearly labelled and
  never counted as grounding evidence or as satisfying the evidence gate.
  A chat answer can open a prefilled research memo draft with its source
  references, and the Chat Document Manager defaults new uploads to the
  active case/subject and warns when a file is left unfiled under case scope.
  The Context tab is now an environment knowledge-source map: it lists stored
  source families (documents, cases, decision records/CDO, subjects,
  deliberation, research notebook, external resources, MCP, web search,
  patterns, packs, conversation history and not-yet-wired IoT) with counts
  and whether each feeds semantic retrieval, deterministic record reads,
  per-turn opt-in or explicit working context. The composer shows an active
  context tray (scope, per-turn documents, working notes, web-search state)
  and the Sources rail separates working context (non-evidence), direct
  record reads, vault evidence and web results. These surfaces are
  orientation and provenance views, not proof that every stored row is
  retrievable or authoritative.
  ADR 0106 adds the phase-1 access boundary: role baselines (`owner`,
  `admin`, `member`, `viewer`) are materialised as authority grants;
  invitations default to `invited` and acceptance activates the role
  baseline; only owners (or platform break-glass admin) may invite or
  promote owners; `GET /v2/me/effective-access` and knowledge-map
  `viewer_access` expose effective capabilities, restrictions and the
  visible-universe state; the composer tray shows the current role; and
  document read/write routes enforce `read`/`write` capabilities. Chat
  sessions require `read` capability; shared sessions (environment-visible
  or named-actor grants) are read-only and only the owner may rename,
  delete, append, edit or manage sharing, with explicit read-only Studio
  states. Deliberation room attendees remain actor records distinct from
  environment membership and chat-session access; room reads require `read`
  and mutations (sessions, messages, attendees, transcripts, seed/invoke AI,
  commitments, close) require `write`; structural room actions (rename,
  seed/invoke AI, transcript, close, attendee removal) also require the
  session chair or an environment owner/admin, and public messages accept
  only authored event types plus `signal`. Existing memberships are
  reconciled to role baselines by an idempotent backfill, and the
  unauthenticated debug log route was removed.
  Phase 2 adds per-member access assignments (case/subject/purpose/source
  family, migration 0024) enforced in chat retrieval scope, case listing,
  effective access and knowledge-map filtering; attendee-limited deliberation
  room visibility; invitation expiry/decline/resend; a legacy chat-session
  ownership backfill script; and ADR 0107's separate enforced
  `environment_profile` (standard/production/pilot/demo/test/training) with
  chat-boundary fixture, remote-provider and web-search gates. Knowledge-map
  counts are scoped to the signed-in member's assignments where case/subject/
  room restrictions apply, and Environment Settings includes a visual
  per-member Access editor for case/subject/purpose/source-family allow/deny
  rules. A live Studio UX pass added a compact, searchable, collapsible
  knowledge map with consent-aligned document counts, ingestion case/subject
  link chips with Manage links, responsive wrapping chat tables with an
  overflow hint, access restriction counts/toasts and deny-removal
  confirmation, an invitation expiry selector, clearer usage-type/profile
  labels, a session row action menu with an explicit close control for
  the sharing panel, a collapsible sessions sidebar (persisted state)
  that frees horizontal room for chat and the side rail, and the active
  environment selector plus usage-type badge moved into the left navigation
  rail (with a compact collapsed-state environment control); the duplicate
  top-bar collapse button was removed so the left rail owns the toggle.
  Search records now uses a unified, visibility-aware read-only search
  (private ADR 0108) over readable cases, subjects, documents (metadata and chunk text), decisions,
  deliberations, research notes and explicitly labelled non-evidence legacy
  memories. Results are grouped by record type, clickable, filterable by
  type/case/subject/status/date, and can hand a record's case and document
  attachment into Cognitive Lab. The old header memory-only endpoint remains
  for compatibility but is no longer the Studio search surface. A wider
  read-only Studio sweep also tightened the Audit Room to list decision
  receipts only and fall back from stale outcome-artifact links, and gave the
  global search and page search distinct accessible labels.
  List endpoints now support a backward-compatible `page.v1` envelope
  (`paged=true`) with SQL offset/limit pagination and shared compact
  icon-based previous/next controls in the UI. Cases, subjects, sessions, decision records/receipts,
  documents, the review queue and the deliberation session list paginate;
  cases/subjects/sessions also push search, fixture hiding and (for cases)
  evidence-gap filters into the query before paging. Case list rows are
  enriched only for the returned page, and evidence-reconciliation schema
  resolution is cached by pack combination. Local demo measurement after
  warm-up: the paginated cases endpoint returned its 10-row page in about
  70–115 ms instead of about 1.3–1.6 s. `usage_type` remains descriptive
  metadata only; environment profiles are application-level guardrails, not
  network-egress or compliance proof.
  Web-search UX reports a structured per-turn outcome (searched, no results,
  air-gapped/not-configured/provider-error/PII-blocked/not-used route), keeps
  vault and web evidence in separate trust groups in the message footer and
  right-rail sources pane, and preserves per-turn web-search opt-in. These are
  governance and research-workflow surfaces, not proof that a note is
  evidence, that a model output is correct, or that an external search was
  exhaustive.
- **Search/list benchmark, query-plan tuning and concurrent run (2026-12-24).**
  Migration `0027_search_blob_indexes` adds search-blob expression trigram
  indexes; service queries use the blob as a candidate filter while keeping
  the original per-column OR recheck, bind large id sets as `ANY(array)` and
  avoid eager all-case/title loads for unrestricted treatment search. On a
  fresh-migrated 50,000-rows/type database (750,000 synthetic rows), all 27
  expected indexes were present, every EXPLAIN probe used an index (no
  sequential-scan findings), and 4-concurrent `all` search median dropped
  from 2,864 ms before tuning to 98 ms after; an 8-concurrent run measured
  257 ms median. A later local sustained mixed-load sweep at concurrency
  1/4/8/16/32 measured 21.39/38.68/31.43/40.11/36.01 req/s (0 failures) with
  p95 rising from 95.7 ms to 1,582.5 ms; `scripts/benchmark_search_index_costs.py`
  measured compact 0027 index storage of 49.1 MB (46.83 MiB; 18.4% of
  indexed-table index bytes, vs 92.3 MB/88.03 MiB immediately post-seed before
  compaction), 12.8 s rebuild for the 9 indexes, and a rolled-back workload
  median duration/WAL of 1,090.5 ms/20.00 MiB with indexes vs 669.2 ms/12.41
  MiB without. These are local synthetic observations, not production
  load/capacity/SLA/storage/migration-time/fsync guarantees and not evidence
  that search results are correct/complete.
- **App-wide broad-exception guardrail (2026-12-24).** The error-handling
  guardrail now scans every Python module under `app/` (800 files), flags
  broad `except Exception`/`BaseException` and bare `except:` unless the
  handler logs, re-raises or carries an explicit `# noqa: BLE001 - reason`,
  and is covered by guardrail tests. The sweep documented 174 previously
  unflagged handlers across 87 modules and fixed bare-except detection. This
  enforces an explicit local disposition at those sites; it does not prove
  error-recovery correctness, universal exception safety or coverage of
  `scripts/`, `sdk/` and `tools/`.
- **V2 runtime error isolation and fallback validation (2026-12-24).** The
  previously unregistered global exception handler is registered: unhandled
  exceptions return a generic structured 500 with request id and server-side
  traceback logging rather than leaking exception text. Tests fault-inject V2
  service and dependency failures, verify subsequent requests still succeed,
  and cover selected fallback paths (environment metrics gateway/config
  lookup and review-response webhook failure). This validates the exercised
  ASGI/V2 boundaries, not every route, middleware, worker crash or external
  dependency, and fallback tests are not exhaustive.
- **Studio role/vertical/error browser coverage and console cleanup
  (2026-12-24).** The live browser suite now exercises a second vertical
  (Swiss contract review), viewer read-only room with backend write denial,
  environment-admin environment settings vs platform-accounts denial, and
  missing-record error states; it found and fixed a non-admin login redirect
  to the admin-only legacy dashboard and a refresh-time auth redirect race.
  All 115 direct `console.*` call sites in 45 `studio/src` modules now use
  `studio/src/lib/logger.ts` (debug/info dev-gated, warn/error retained);
  `eslint/no-console` is enforced for `src` by `npm run lint` in
  `scripts/verify_static.sh`, and admin-only provider/model lookups are gated
  off for non-admin browsers. This is selected-scenario coverage and console
  hygiene, not formal accessibility, visual regression, production load or
  penetration evidence.
- **Proof-carrying runtime slices (2026-12-22).** A curated action-path
  coverage manifest and read-only report with watched-surface route-drift
  checking; a unified `model_invocation.v1` record across
  chat/synthesis/deliberation-invoke/external-declared paths, with streamed
  chat capturing system/user prompt hashes when available and a context-scoped
  `ObservedProvider` wrapper recording direct swarm `ModelProvider` calls and
  `GeneratorAgent` direct HTTP streams, with Studio receipt anchor-freshness,
  custody/action-coverage/attempt-lineage admin panels and message invocation
  evidence;
  environment-scoped attempt-lineage records with per-boundary sequence,
  running count, one-way sealing, bundle verification over the governed
  action rail including pre-queue refusals, optional environment-scoped
  perimeter-route lineage, database append-only/sealed-boundary guards,
  held-set backup/restore and private-witness binding;
  signed signer-anchor policy enforcement with revocation/freshness
  reporting, platform-signed consent-projection legal-floor cross-checking
  (`Legal floor`) in the Python and browser verifiers, production-profile
  default signer-anchor enforcement
  (`APP_ENV=production`/`PV_REQUIRE_ANCHOR=1`) across signing policy, sign
  guard, sign readiness and the Python verifier, and a read-only custody
  posture report; shared server custody
  profiles for legacy/file, macOS Keychain/Linux Secret Service/Windows DPAPI
  platform-wrapped and PKCS#11 daemon client paths (including the PKCS#11
  ML-DSA co-signature daemon contract), with PQ co-signature seed support for
  legacy/file and platform-wrapped profiles, plus local key
  provisioning and custody readiness scripts; per-environment key-binding
  records with explicit retire-before-rotate state and two-approver
  dual-control rotation requests;
  a default-minimal `portable_receipt.v1` projection with Studio receipt
  Sharing-card download; and optional `external_time_anchor.v1` records
  with private checkpoint witness provisioning, `--witness-public-key`
  offline pinning and automatic offline-bundle attachment. These remain
  path-scoped and evidence-scoped.
- **Portable offline verification bundle.** A customer-retained zip with the
  receipt, optional signer anchor, verified execution evidence and a read-only
  knowledge-provenance projection, plus a hash manifest and a standalone
  verifier that needs no PersonaVault connection or application imports. The
  export records a verification preflight so a failing receipt is visible.
  Legacy receipts with malformed evidence kinds are reported by that
  preflight and must be repaired at ingestion.

## Forward-looking only (not present as shipped or Roadmap)

- A Python SDK wrapping the offline CDR verifier for payer/auditor integration.
- Network TSA/OpenTimestamps/public-transparency adapters and offline
  witness-key pinning/distribution; private checkpoint witness provisioning,
  token signing and offline-bundle attachment exist, and no public ledger is
  the default.
- HSM/KMS adapters, per-tenant key separation beyond recorded bindings, and
  scheduled automatic rotation.
- A bundle with VeriLinkOS-equivalent current-authority semantics. The shipped
  bundle proves **historical** integrity; revocation and current authority
  still require a fresh anchor obtained through a trusted channel.
- Conformance vectors for the CDR verifier (browser parity tests exist today).
- External audit or accreditation of any kind.
- Validation of clinical outcome correlation — an open empirical question, not
  a property this implementation can establish.
