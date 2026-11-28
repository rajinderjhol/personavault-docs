# Research note — Self-Improvement Memory and Continual Recursive Self-Improvement

**Status:** literature note supporting the decision-evidence position · **Date:** 2026-11-28

> **Source discipline.** This note summarises one external preprint for the
> purpose of comparing record structures. It is not an endorsement of the
> paper's claims, not evidence about PersonaVault, and not legal or technical
> advice. Verify against the source before citing any number.

## The source

Xin Yu, Fei Xia, Jiaqi Pan, Youbao Tang, Chengzhi Liu, Adams Yu, Sicong Jiang,
Yanfei Chen, Lingzhou Xue and Ting Yu, *Self-Improvement Memory Enables
Continual Recursive Self-Improvement*, arXiv:2611.18856, submitted 13 November
2026. Affiliations include Google Cloud AI, Google Cloud AI Research, Google
DeepMind and Penn State. The work is a preprint; at the time of this note it
had not completed peer review.

This is distinct from Google's RRSI (regularized recursive self-improvement of
agent harnesses, arXiv:2609.24972) and Dream-RSI (recursive self-improvement
through evolving worlds, arXiv:2609.14858).

## What the paper reports

The paper studies **Continual Recursive Self-Improvement (CRSI)**: harness
optimization that continues after the benchmark changes with the policy fixed,
or after the policy model changes with the benchmark fixed. The harness is the
prompts, control flow, tools and context management around a frozen model; the
model weights do not move.

Its contribution is **Self-Improvement Memory (SIM)**, kept for the harness
optimizer rather than the task-solving policy. A memory entry groups edits by
a recurring harness problem and records, for each attempt:

- the modification and its **rationale**;
- the **predicted** outcome, written before evaluation;
- the **observed** outcome, recorded afterwards;
- **provenance** — domain, benchmark, policy and round.

Only the selected edit is appended, including when it regresses or fails to
fix the predicted task. If no edit is accepted, the memory is unchanged.
Entries with the same root-cause text are merged without dropping history.

Reported results: in four domains, full SIM finished above harness-only and
root-cause-only continuation in six cross-dataset settings; in ten paired
coding continuations, SIM beat harness-only in 9 of 10 runs, with a mean
advantage of **2.36 points** (95% CI 1.05–3.68, p = 0.003). Root-cause-only
memory was mixed, sometimes falling below harness-only continuation. The paper
also reports that an Opus-evolved harness scored **below** the seed harness
when first run with Gemini in every domain tested (deficits 0.60–5.48 points).

Limitations stated by the authors: only coding had repeated runs; other
domains used one run per condition; harness interfaces had to remain
compatible; and the optimizer's planning and search procedures were fixed.
Their ethics statement notes that a self-modifying harness can satisfy an
evaluator without solving the intended task, and that held-out feedback was
kept away from the optimization agents.

## Why this matters for decision evidence

### 1. A prediction must exist before the outcome

The paper's clearest result is structural: predictions are written before
evaluation and checked against observations afterwards. A diagnosis alone did
not reliably help; the paired prediction-and-outcome record did.

**What this supports here.** The CDR already binds a pre-AI commitment and an
AI contribution at signing, and outcome artifacts can be linked back to the
decision. That is the same shape: a contemporaneous claim followed by a later
observation. The lesson is to present the pair explicitly rather than as two
unrelated artifacts.

**Boundary.** The paper's score gains measure benchmark performance. They are
not evidence that a clinical, legal or insurance decision was better, and they
do not establish causality.

### 2. Improvement records need context, not just a rule

SIM records *where and under what model* each edit was tried. That explains
why a rule can help one setting and hurt another — the paper's cross-model
transfers frequently started below the seed harness.

**What this supports here.** PersonaVault already carries model and provider
provenance in the signed AIBOM, emits advisory model-change notices, and
declares per-pack verifier requirements and conformance vectors. The lesson is
to keep the evaluation context attached to a learned pattern, so a reader can
tell which model and pack produced it.

**Boundary.** Contextual binding is not robustness. We do not claim that a
pattern transfers across models, that model changes are detected exhaustively,
or that the system self-corrects after a change.

### 3. Reuse is not the same as re-qualification

An inherited harness can start worse under a new model or benchmark. SIM helps
because earlier attempts remain available for revision rather than being
silently treated as still valid.

**What this supports here.** Pack declarations, signed hashes, conformance
vectors and decision chains give a reviewer what they need to re-run a rule
against a new context. This is a concrete reason for the existing conformance
gate and for re-running vectors after a model or pack change.

**Boundary.** A conformance vector proves declared policy behaviour, not
domain correctness, regulatory compliance or supervisor acceptance.

## What we do not take from this paper

- We do not describe PersonaVault as a recursive or self-improving AI. The
  substrate has a governed reinforcement mechanism and makes **no causal
  claim**.
- We do not treat benchmark deltas as evidence of better regulated decisions.
- We do not treat SIM-style prose history as evidence. It is optimizer-private
  and not third-party verifiable. A signed CDR is hash-bound and verifiable
  offline; that is a different trust model.
- We do not claim transfer robustness. The paper's own numbers show inherited
  mechanisms starting worse after a model change.
- We do not adopt "harness optimization" or "RSI" as a product category. The
  category here remains cryptographic decision evidence.

## Related artifacts

- `claim-boundaries.md` — what the CDR proves and does not prove
- `claim-matrix.md` — authority on product claims
- `knowledge-provenance.md` — how a learned belief came to exist
- `../diu-packs/DECISION_EVIDENCE_LENS.md` — evidence demands across regimes

## Reference

Yu et al., *Self-Improvement Memory Enables Continual Recursive
Self-Improvement*, [arXiv:2611.18856](https://arxiv.org/abs/2611.18856)
([full text](https://arxiv.org/html/2611.18856v1)), 2026.
