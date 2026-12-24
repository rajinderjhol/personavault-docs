#!/usr/bin/env python3
"""
Chapter 4.6, item 6: portable offline verifier.

Verifies a Clinical Decision Receipt (CDR v1) without importing the
PersonaVault application. Depends only on `cryptography` and `json`.

Usage:
    python verify_cdr.py receipt.json

Exit code:
    0 on success, 1 on failure.
"""
import base64
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from typing import Any

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
except ImportError:
    print("ERROR: the 'cryptography' package is required.", file=sys.stderr)
    print("       pip install cryptography", file=sys.stderr)
    sys.exit(2)


def _canonical_default(obj: Any) -> Any:
    """
    Deterministic default serializer for non-JSON types.

    Mirrors app/services/governance/receipt_interface._canonical_default.
    The two must produce identical bytes for the same input, or the
    offline verifier will disagree with the server on any payload
    that contains a datetime, UUID, or Enum.
    """
    from datetime import datetime, timezone
    from uuid import UUID
    import enum

    if isinstance(obj, datetime):
        if obj.tzinfo is None:
            obj = obj.replace(tzinfo=timezone.utc)
        return obj.isoformat()
    if isinstance(obj, UUID):
        return str(obj)
    if isinstance(obj, enum.Enum):
        return obj.value
    if hasattr(obj, "model_dump"):
        return obj.model_dump(mode="json")
    if hasattr(obj, "dict"):
        return obj.dict()
    raise TypeError(
        f"Object of type {obj.__class__.__name__} is not JSON serializable"
    )


def canonical_json(data: Any) -> str:
    """
    Deterministic JSON serialization.

    Identical to app/services/governance/receipt_interface.canonical_json:
    sorted keys, compact separators, Unicode preserved, and a default
    handler for datetimes, UUIDs, and Enums.

    `None` values are emitted as `null`, not dropped. Dropping them
    produces a different hash than the server, which is the bug this
    implementation fixes.
    """
    return json.dumps(
        data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        default=_canonical_default,
    )


def canonical_hash(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def canonical_numbers(data: Any) -> Any:
    """Normalize whole-number floats to integers.

    Python serializes 1.0 as "1.0"; a browser parses it to the number 1
    and writes "1". Comparing two documents for equality therefore has
    to erase the distinction, or a browser round-trip looks like a
    tamper. Mirrors app.services.governance.receipt_interface.
    """
    if isinstance(data, float) and data.is_integer():
        return int(data)
    if isinstance(data, dict):
        return {key: canonical_numbers(value) for key, value in data.items()}
    if isinstance(data, (list, tuple)):
        return [canonical_numbers(value) for value in data]
    return data


SHA512_OID = bytes.fromhex("0609608648016503040203")

# The G1 suite registry, duplicated here so the offline verifier stays
# standalone (no app import). Keep in sync with
# app/services/governance/signature_suite.py.
_SIGNATURE_SUITES = {
    "ed25519": {
        "algorithm": "ed25519",
        "param_set": "ed25519",
        "prehash": "sha256",
        "context": None,
        "signed_message": "cdo_hash",
    },
    "pure-ml-dsa-65": {
        "algorithm": "ml-dsa-65",
        "param_set": "ml-dsa-65",
        "prehash": None,
        "context": "PV-CDR-v1",
        "signed_message": "canonical_cdo",
    },
    "hash-ml-dsa-65-sha512": {
        "algorithm": "hash-ml-dsa-65",
        "param_set": "ml-dsa-65",
        "prehash": "sha512",
        "context": "PV-CDR-v1",
        "signed_message": "canonical_cdo",
    },
}


def _shake256(data: bytes, length: int) -> bytes:
    from cryptography.hazmat.primitives import hashes
    digest = hashes.Hash(hashes.SHAKE256(length))
    digest.update(data)
    return digest.finalize()


def _hash_ml_dsa_mu(pk: bytes, message: bytes, context: bytes) -> bytes:
    if len(context) > 255:
        raise ValueError("HashML-DSA context must be 255 bytes or fewer")
    m_prime = (
        b"\x01" + bytes([len(context)]) + context + SHA512_OID
        + hashlib.sha512(message).digest()
    )
    tr = _shake256(pk, 64)
    return _shake256(tr + m_prime, 64)


def _suite_required(block: dict, suite: dict, fields: tuple) -> None:
    for field in fields:
        expected = suite.get(field)
        if field == "context" and expected is None:
            continue
        if block.get(field) != expected:
            raise Failure(
                f"signature_requirements.{field}",
                f"{block.get(field)!r} does not match suite value {expected!r}",
            )


def _b64(s: str) -> bytes:
    return base64.b64decode(s, validate=True)


class Failure(Exception):
    def __init__(self, check: str, reason: str):
        self.check = check
        self.reason = reason
        super().__init__(f"{check}: {reason}")


# Vocabulary sets shared with tools/verify_cdr_browser.js. The parity test in
# tests/test_verifier_enum_parity.py asserts the two implementations stay
# identical; add a value in both places or not at all.
KINDS = frozenset({
    "case_document", "policy", "clinical_record",
    "guideline", "precedent", "context",
    "ai_output", "ontology_entity", "ontology_assertion",
    "pack_knowledge",
    "subject_data", "patient_data", "pathology", "imaging", "genomic",
    "literature", "retrieved_passage", "pattern",
    # Pack-declared source kinds (regulation/contract/security/robotics).
    "regulation", "framework", "standard", "database",
})
AUTHORITIES = frozenset({
    "grounding", "binding", "advisory", "precedent", "contextual",
})
AVAIL = frozenset({
    "available", "referenced", "generated",
    "retrieved_but_excluded", "unavailable",
})
EVIDENCE_KINDS = frozenset({
    "case_document", "policy", "clinical_record",
    "guideline", "precedent", "context",
})
SUPPORTED_CANONICALIZATIONS = frozenset({
    "sorted-keys-compact-rfc8785-subset",
})


def verifier_requirements(cdo: dict) -> dict:
    """The pack's declared check requirements from the signed CDO.

    A CDR signed before the declaration carries no requirements: the
    verifier then falls back to evidence-driven behaviour (check a
    present transcript, require pre-AI only when AI policies exist)
    and names any check it could not run.
    """
    req = cdo.get("verifier_requirements") or {}
    return {
        "transcript_required": bool(req.get("transcript_required", False)),
        "pre_ai_plan_required": bool(req.get("pre_ai_plan_required", False)),
        "ai_policies_required": bool(req.get("ai_policies_required", False)),
        "attribution_required": bool(req.get("attribution_required", False)),
        "mandate_required": bool(req.get("mandate_required", False)),
        "decision_links_required": bool(req.get("decision_links_required", False)),
    }




def verify_system_bindings(receipt: dict, cdo_hash: str, passed: list, skipped: list) -> None:
    """ADR 0061 P4: system receipt signature and frozen DQI snapshot binding."""
    system = receipt.get("system_receipt") or {}
    if not system:
        skipped.append("System receipt (absent; legacy record)")
        return

    body = system.get("body") or {}
    proof = body.get("proof") or {}
    sig = system.get("signature") or proof.get("signature") or ""
    pub_b64 = system.get("signer_public_key") or proof.get("signer_public_key") or ""
    if not sig.startswith("ed25519:") or not pub_b64:
        raise Failure("System receipt signature", "missing Ed25519 signature or public key")
    # Prefer the exact canonical string produced by the signer (ADR 0028).
    # A browser download parses Python's "1.0" into the number 1 and
    # serializes it back as "1", so re-serializing here drifts on any
    # receipt carrying a whole-number float. The shipped string is what
    # the signer hashed. Mirror the JS verifier, which already does this.
    signable_body = {k: v for k, v in body.items() if k != "proof"}
    shipped = system.get("body_canonical")
    if isinstance(shipped, str) and shipped:
        try:
            parsed = json.loads(shipped)
        except (TypeError, ValueError):
            raise Failure(
                "System receipt signature", "body_canonical is not valid JSON"
            )
        # The shipped string must still describe this body. Parsing both
        # sides erases the 1.0/1 distinction, so a float difference is
        # not a tamper; a real content change is.
        if canonical_hash(canonical_numbers(parsed)) != canonical_hash(
            canonical_numbers(signable_body)
        ):
            raise Failure(
                "System receipt signature",
                "receipt body was altered after export",
            )
        signable = shipped.encode("utf-8")
    else:
        signable = canonical_json(signable_body).encode("utf-8")
    try:
        pub = Ed25519PublicKey.from_public_bytes(_b64(pub_b64))
        pub.verify(_b64(sig.split("ed25519:", 1)[1]), signable)
    except InvalidSignature:
        raise Failure("System receipt signature", "the system receipt signature does not verify")
    except Exception as e:
        raise Failure("System receipt signature", str(e))
    passed.append("System receipt signature")

    # 4a-i. The system receipt binds the chair's key and actor under the
    # platform key. Cross-check them against the envelope so a substituted
    # chair identity cannot ride on a valid system receipt. This is a
    # stopgap: it only applies when a system receipt is present. A record
    # without one is still accepted as legacy, and the envelope fields
    # remain outside the chair signature.
    _ext = body.get("extensions") or {}
    _chair = receipt.get("chair") or {}
    for _field in ("key_id", "actor_id"):
        _bound = _ext.get(_field)
        _claimed = _chair.get(_field)
        if _bound and not _claimed:
            raise Failure(
                "System receipt chair binding",
                f"the system receipt binds {_field} but the receipt omits it",
            )
        if _bound and _claimed and _bound != _claimed:
            raise Failure(
                "System receipt chair binding",
                f"system receipt binds {_field} {str(_bound)[:16]}… but the "
                f"receipt claims {str(_claimed)[:16]}…",
            )

    snap = receipt.get("dqi_snapshot") or {}
    snap_payload = snap.get("payload") or {}
    claimed = ((body.get("extensions") or {}).get("metadata") or {}).get("dqi_snapshot_hash")
    if not claimed:
        skipped.append("Frozen DQI snapshot (no snapshot hash in receipt; legacy)")
        return
    if not snap:
        raise Failure("Frozen DQI snapshot", "receipt binds a snapshot hash but none was supplied")
    if canonical_hash(snap_payload) != snap.get("content_hash"):
        raise Failure("Frozen DQI snapshot", "snapshot payload does not hash to its content_hash")
    if canonical_hash(snap_payload) != claimed:
        raise Failure("Frozen DQI snapshot", "snapshot hash does not match the signed receipt binding")
    if snap_payload.get("schema_version") != "dqi_snapshot.v1":
        raise Failure("Frozen DQI snapshot", f"unsupported snapshot schema: {snap_payload.get('schema_version')!r}")
    if snap_payload.get("input_hash") != cdo_hash:
        raise Failure("Frozen DQI snapshot", "snapshot was computed from a different CDO hash")
    try:
        score = float(snap_payload.get("score", -1))
    except (TypeError, ValueError):
        score = -1
    if not 0.0 <= score <= 1.0:
        raise Failure("Frozen DQI snapshot", "snapshot score is outside [0, 1]")
    passed.append("Frozen DQI snapshot")

    # 4c-ii. Signed mandate bound at signing (ADR 0051/0061). The envelope
    # is verified with the standalone mandate verifier; the hash must match
    # the value embedded in the signed receipt metadata.
    mandate_id = claims_meta = None
    claims_meta = ((body.get("extensions") or {}).get("metadata") or {})
    mandate_id = claims_meta.get("mandate_id")
    mandate_hash_claim = claims_meta.get("mandate_hash")
    if not mandate_id:
        skipped.append("Signed mandate (none bound at signing)")
    else:
        mandate = receipt.get("mandate") or {}
        envelope = mandate.get("envelope") or {}
        if not mandate_hash_claim or not envelope:
            raise Failure("Signed mandate", "a mandate was bound but no envelope was supplied")
        if canonical_hash(envelope) != mandate_hash_claim:
            raise Failure("Signed mandate", "mandate hash does not match the signed receipt")
        if mandate.get("revoked"):
            raise Failure("Signed mandate", "the mandate was revoked")
        if envelope.get("payload", {}).get("mandate_id") != mandate_id:
            raise Failure("Signed mandate", "mandate id mismatch between receipt and envelope")
        try:
            from tools.verify_mandate import verify as verify_mandate
        except ImportError:  # standalone execution from tools/
            from verify_mandate import verify as verify_mandate
        _signed_at, _ = _receipt_signed_at(receipt)
        result = verify_mandate(
            envelope, at=_parse_iso(_signed_at) if _signed_at else None,
        )
        if not result.get("valid"):
            raise Failure("Signed mandate", "; ".join(result.get("errors") or []))
        passed.append("Signed mandate")

    # 4c-iii. Outcome receipt join key (ADR 0051): decision_cdo_hash must
    # point back to this CDO, and the outcome payload must hash truly.
    outcome = receipt.get("outcome_receipt") or {}
    if not outcome:
        skipped.append("Outcome receipt (absent; decision may predate outcome)")
    else:
        op = outcome.get("payload") or {}
        if canonical_hash(op) != outcome.get("content_hash"):
            raise Failure("Outcome receipt", "outcome payload does not hash to its content_hash")
        if op.get("decision_cdo_hash") != cdo_hash:
            raise Failure("Outcome receipt", "decision_cdo_hash does not match this CDO")
        cdo_artifact_id = (
            ((receipt.get("cdo_payload") or {}).get("metadata") or {}).get("artifact_id")
            or (receipt.get("record") or {}).get("artifact_id")
        )
        if cdo_artifact_id and op.get("decision_artifact_id") != cdo_artifact_id:
            raise Failure("Outcome receipt", "decision_artifact_id does not match this record")
        passed.append("Outcome receipt")


def verify_execution_evidence(cdo: dict, passed: list, skipped: list) -> None:
    """The resolved execution record is inside the chair-signed CDO."""
    if "agent_execution" not in cdo:
        skipped.append("Execution evidence (absent; legacy record)")
        return
    assessment = (cdo.get("agent_execution") or {}).get("evidence_assessment") or {}
    items = assessment.get("items") or []
    if assessment.get("rubric_version") and not isinstance(items, list):
        raise Failure("Execution evidence", "evidence_assessment.items is not a list")
    for item in items:
        if not isinstance(item, dict) or not item.get("reasons"):
            raise Failure("Execution evidence", "an evidence item carries no reasons")
    passed.append("Execution evidence")



def _sha256_hex(data):
    import hashlib as _hl
    return _hl.sha256(data).hexdigest()


def _merkle_root(hashes):
    if not hashes:
        return _sha256_hex(b"empty")
    level = list(hashes)
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [_sha256_hex(bytes.fromhex(level[i]) + bytes.fromhex(level[i + 1]))
                 for i in range(0, len(level), 2)]
    return level[0]


def _verify_inclusion(chunk_hash, path, root):
    current = chunk_hash
    for step in path:
        pair = (step["hash"] + current) if step["side"] == "left" else (current + step["hash"])
        current = _sha256_hex(bytes.fromhex(pair))
    return current == root

def _receipt_signed_at(receipt: dict) -> tuple[str, bool]:
    """The most trustworthy signing timestamp on the receipt.

    The system receipt's ``context.timestamp`` is covered by the platform
    signature. ``attestation.attested_at`` is only lower-bounded, so it is
    returned as a fallback with ``trusted=False``; a rotation window must not
    rely on it.
    """
    body = ((receipt.get("system_receipt") or {}).get("body") or {})
    ts = (body.get("context") or {}).get("timestamp")
    if isinstance(ts, str) and ts:
        return ts, True
    return str((receipt.get("attestation") or {}).get("attested_at") or ""), False


def _anchor_entry_for(
    entries: list, pub_b64: str, signed_at: str, trusted: bool,
) -> dict:
    """Find the anchor entry for this key that was valid at signing time.

    Match on the public key, not the key id: the receipt's ``key_id`` is the
    ``governance_actor_keys`` UUID, while the anchor's index is derived from
    the key bytes. The public key is the cryptographic identity.

    A rotation produces two entries for two different keys; a revoked entry
    with ``valid_until`` still verifies records signed before that time. A
    validity window is only checked against a trusted timestamp (the system
    receipt's signed ``context.timestamp``). Without one, the window is
    unverifiable and the check fails closed.
    """
    matches = [e for e in entries if e.get("public_key_b64") == pub_b64]
    if not matches:
        raise Failure(
            "Signer anchor",
            f"public key {pub_b64[:16]}… not found in anchor",
        )
    at = _parse_iso(signed_at) if signed_at else None
    saw_window = False
    for entry in matches:
        valid_from = _parse_iso(entry.get("valid_from") or entry.get("created_at"))
        valid_until = _parse_iso(entry.get("valid_until") or entry.get("revoked_at"))
        has_window = valid_from is not None or valid_until is not None
        if not has_window:
            if entry.get("status") == "active" and not entry.get("revoked_at"):
                return entry
            continue
        saw_window = True
        if not trusted or at is None:
            continue
        if valid_from is not None and at < valid_from:
            continue
        if valid_until is not None and at >= valid_until:
            continue
        return entry
    if saw_window and not trusted:
        raise Failure(
            "Signer anchor",
            "no trusted signing time; cannot check the key's validity window",
        )
    raise Failure(
        "Signer anchor",
        "no anchor entry for this key was valid at the record's signing time",
    )


def _anchor_freshness(
    entry: dict,
    anchor: dict,
    signed_at: str,
    trusted: bool,
) -> dict:
    """Structured anchor binding, revocation and signing-window detail."""
    revoked_raw = entry.get("revoked_at")
    valid_from_raw = entry.get("valid_from") or entry.get("created_at")
    valid_until_raw = entry.get("valid_until") or revoked_raw
    revoked_at = _parse_iso(revoked_raw)
    at = _parse_iso(signed_at) if signed_at else None
    revoked_after_signing = bool(revoked_at and at and at < revoked_at)
    revoked_at_or_before_signing = bool(revoked_at and at and at >= revoked_at)
    currently_revoked = bool(revoked_raw or entry.get("status") == "revoked")
    freshness = "current"
    if currently_revoked:
        freshness = (
            "revoked_after_signing"
            if revoked_after_signing
            else "revoked"
        )
    return {
        "status": "verified",
        "matched": True,
        "key_id": entry.get("key_id"),
        "owner": entry.get("owner"),
        "institution": entry.get("institution"),
        "key_status": entry.get("status"),
        "valid_from": valid_from_raw,
        "valid_until": valid_until_raw,
        "revoked_at": revoked_raw,
        "signed_at": signed_at or None,
        "signed_at_trusted": bool(trusted),
        "valid_at_signing": True,
        "revoked_at_or_before_signing": revoked_at_or_before_signing,
        "revoked_after_signing": revoked_after_signing,
        "currently_revoked": currently_revoked,
        "freshness": freshness,
        "anchor_issued_at": anchor.get("issued_at"),
        "anchor_schema_version": anchor.get("schema_version"),
        "trust_note": (
            "Anchor is installation-published, not an external root of trust; "
            "verify its digest over a trusted channel or pin --anchor-sha256."
        ),
    }


def verify_signer_anchor(
    receipt: dict, anchor: dict | None, passed: list, skipped: list
) -> dict:
    """Bind the receipt's signing key to an owner/institution.

    An anchor is optional: without one the verifier can still prove bytes
    and signature, but cannot say who the key belongs to. With one, a
    third party can check the binding without trusting the receipt issuer.
    Returns structured binding/freshness detail for callers that report it.
    """
    if anchor is None:
        skipped.append("Signer anchor (no anchor document supplied)")
        return {
            "status": "not_checked",
            "matched": False,
            "reason": "no_anchor_supplied",
        }
    if anchor.get("schema_version") != "signer-anchor.v1":
        raise Failure("Signer anchor", "unsupported anchor schema")
    chair = receipt.get("chair") or {}
    pub_b64 = chair.get("public_key_b64")
    if not pub_b64:
        raise Failure("Signer anchor", "receipt has no chair public_key_b64")
    signed_at, trusted = _receipt_signed_at(receipt)
    entry = _anchor_entry_for(
        anchor.get("keys") or [],
        pub_b64,
        signed_at,
        trusted,
    )
    if not entry.get("owner") or not entry.get("institution"):
        raise Failure("Signer anchor", "anchor entry lacks owner or institution binding")
    passed.append("Signer anchor")
    return _anchor_freshness(entry, anchor, signed_at, trusted)


def _is_sha256_hex(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(c in "0123456789abcdefABCDEF" for c in value)
    )


def _parse_iso(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def assurance_summary(receipt: dict, passed: list[str] | None = None) -> dict:
    """The structured assurance level and policy version of a receipt.

    `legacy` is a cdo.v1 record. `key_bound` is a cdo.v2 record whose
    signed payload names the signing key. `anchored` is a key_bound
    record verified with a signer anchor. `unknown` is a v2 record
    without a readable block; verification would already have failed.
    """
    cdo = receipt.get("cdo_payload") or {}
    if cdo.get("schema_version") == "cdo.v2":
        block = cdo.get("signature_requirements") or {}
        if not block:
            return {"assurance_level": "unknown", "policy_version": "unknown"}
        level = "anchored" if "Signer anchor" in (passed or []) else "key_bound"
        return {
            "assurance_level": level,
            "policy_version": block.get("policy_version") or "signature_requirements.v1",
        }
    return {"assurance_level": "legacy", "policy_version": "legacy"}


def check_cdo_signature_requirements(receipt: dict, cdo: dict) -> bool:
    """Check the `cdo.v2` signature_requirements block.

    Returns True when the record is v2 and the block is valid; False for
    v1 legacy. Raises Failure for a v2 record with a missing or
    mismatched block. Pure and offline: no app import, no database.
    """
    if cdo.get("schema_version") != "cdo.v2":
        return False
    _sig_req = cdo.get("signature_requirements")
    if not isinstance(_sig_req, dict):
        raise Failure(
            "signature_requirements",
            "cdo.v2 requires the signature_requirements block",
        )
    _schema = _sig_req.get("schema_version")
    if _schema not in (
        "signature_requirements.v1", "signature_requirements.v2",
    ):
        raise Failure(
            "signature_requirements.schema_version",
            "expected signature_requirements.v1 or .v2",
        )
    for _field in (
        "actor_id", "key_id", "public_key_sha256", "algorithm",
        "attestation_claim", "policy_version",
    ):
        if not _sig_req.get(_field):
            raise Failure(
                f"signature_requirements.{_field}",
                "the field is missing",
            )
    if _sig_req.get("attestation_claim") != "chair_signed":
        raise Failure(
            "signature_requirements.attestation_claim",
            "expected 'chair_signed'",
        )
    _chair = receipt.get("chair") or {}
    if _sig_req.get("actor_id") != _chair.get("actor_id"):
        raise Failure(
            "signature_requirements.actor_id",
            "does not match the receipt chair",
        )
    if _sig_req.get("key_id") != _chair.get("key_id"):
        raise Failure(
            "signature_requirements.key_id",
            "does not match the receipt key",
        )
    _algo = str(_chair.get("signature_algorithm") or "ed25519").lower()
    if str(_sig_req.get("algorithm")).lower() != _algo:
        raise Failure(
            "signature_requirements.algorithm",
            "does not match the receipt signature algorithm",
        )
    if _schema == "signature_requirements.v2":
        _suite_id = str(_sig_req.get("suite") or "").lower()
        _suite = _SIGNATURE_SUITES.get(_suite_id)
        if _suite is None:
            raise Failure(
                "signature_requirements.suite",
                f"unknown signature suite {_suite_id!r}",
            )
        if _suite_id != _algo:
            raise Failure(
                "signature_requirements.suite",
                "suite does not match the receipt signature algorithm",
            )
        _suite_required(
            _sig_req,
            _suite,
            ("algorithm", "param_set", "prehash", "context", "signed_message"),
        )
    try:
        _pub = base64.b64decode(
            _chair.get("public_key_b64") or "", validate=True,
        )
    except Exception:
        raise Failure(
            "signature_requirements.public_key_sha256",
            "the receipt public key is not valid base64",
        )
    _digest = hashlib.sha256(_pub).hexdigest()
    if _sig_req.get("public_key_sha256") != _digest:
        raise Failure(
            "signature_requirements.public_key_sha256",
            "does not match the receipt public key",
        )
    if _schema == "signature_requirements.v2" and (
        _sig_req.get("key_bundle_sha256") != _digest
    ):
        raise Failure(
            "signature_requirements.key_bundle_sha256",
            "does not match the receipt public key",
        )
    return True


def verify_pq_co_signature(
    receipt: dict, passed: list, skipped: list,
) -> None:
    """Dual-signed receipt: verify the institution's ML-DSA co-signature."""
    block = receipt.get("pq_co_signature")
    sig_req = ((receipt.get("cdo_payload") or {}).get(
        "signature_requirements"
    ) or {})
    policy_mode = str(sig_req.get("policy_mode") or "classical").lower()
    if not block:
        if policy_mode == "hybrid":
            raise Failure(
                "PQ co-signature",
                "the receipt declares the hybrid policy but carries no "
                "institution ML-DSA co-signature",
            )
        skipped.append("PQ co-signature (absent)")
        return
    if not isinstance(block, dict):
        raise Failure("PQ co-signature", "must be an object")
    if block.get("schema_version") != "pq_co_signature.v1":
        raise Failure("PQ co-signature", "expected pq_co_signature.v1")
    cdo = receipt.get("cdo_payload") or {}
    cdo_hash = receipt.get("cdo_hash") or (
        (receipt.get("attestation") or {}).get("signed_payload_hash")
    )
    if block.get("signed_payload_hash") != cdo_hash:
        raise Failure("PQ co-signature", "signed_payload_hash does not match")
    suite_id = str(block.get("suite") or "").lower()
    suite = _SIGNATURE_SUITES.get(suite_id)
    if suite is None:
        raise Failure("PQ co-signature", f"unknown suite {suite_id!r}")
    try:
        public_raw = _b64(block.get("public_key_b64") or "")
        signature = _b64(block.get("signature_b64") or "")
    except Exception as exc:
        raise Failure("PQ co-signature", str(exc))
    if block.get("key_bundle_sha256") != hashlib.sha256(
        public_raw
    ).hexdigest():
        raise Failure("PQ co-signature", "key_bundle_sha256 does not match")
    canonical = receipt.get("cdo_payload_canonical")
    if not isinstance(canonical, str) or not canonical:
        canonical = canonical_json(cdo)
    if hashlib.sha256(canonical.encode("utf-8")).hexdigest() != cdo_hash:
        raise Failure("PQ co-signature", "canonical CDO does not match cdo_hash")
    try:
        if suite["signed_message"] == "cdo_hash":
            from cryptography.hazmat.primitives.asymmetric.ed25519 import (
                Ed25519PublicKey,
            )
            Ed25519PublicKey.from_public_bytes(public_raw).verify(
                signature, bytes.fromhex(cdo_hash)
            )
        else:
            from cryptography.hazmat.primitives.asymmetric.mldsa import (
                MLDSA65PublicKey,
            )
            key = MLDSA65PublicKey.from_public_bytes(public_raw)
            context = (suite.get("context") or "").encode("utf-8")
            if suite.get("prehash") is None:
                key.verify(signature, canonical.encode("utf-8"), context=context)
            else:
                mu = _hash_ml_dsa_mu(
                    public_raw, canonical.encode("utf-8"), context
                )
                key.verify_mu(signature, mu)
    except InvalidSignature:
        raise Failure("PQ co-signature", "signature does not verify")
    except Exception as exc:
        raise Failure("PQ co-signature", str(exc))
    passed.append(f"PQ co-signature ({suite_id})")


def verify_archive_countersignature(
    receipt: dict, passed: list, skipped: list,
) -> None:
    """G3: optional post-hoc countersignature over the signed receipt."""
    block = receipt.get("archive_countersignature")
    if not block:
        skipped.append("Archive countersignature (absent)")
        return
    if not isinstance(block, dict):
        raise Failure("Archive countersignature", "must be an object")
    if block.get("schema_version") != "archive_countersignature.v1":
        raise Failure(
            "Archive countersignature",
            "expected archive_countersignature.v1",
        )
    receipt_id = receipt.get("receipt_id")
    cdo_hash = receipt.get("cdo_hash") or (
        (receipt.get("attestation") or {}).get("signed_payload_hash")
    )
    original_sig = (receipt.get("attestation") or {}).get("signature_b64")
    if block.get("receipt_id") != receipt_id:
        raise Failure("Archive countersignature", "receipt_id does not match")
    if block.get("cdo_hash") != cdo_hash:
        raise Failure("Archive countersignature", "cdo_hash does not match")
    try:
        original_raw = _b64(original_sig or "")
    except Exception as exc:
        raise Failure("Archive countersignature", str(exc))
    if block.get("original_signature_sha256") != hashlib.sha256(
        original_raw
    ).hexdigest():
        raise Failure(
            "Archive countersignature", "original signature does not match"
        )
    suite_id = str(block.get("suite") or "").lower()
    suite = _SIGNATURE_SUITES.get(suite_id)
    if suite is None:
        raise Failure(
            "Archive countersignature", f"unknown suite {suite_id!r}"
        )
    try:
        public_raw = _b64(block.get("public_key_b64") or "")
    except Exception as exc:
        raise Failure("Archive countersignature", str(exc))
    if block.get("key_bundle_sha256") != hashlib.sha256(public_raw).hexdigest():
        raise Failure(
            "Archive countersignature", "key_bundle_sha256 does not match"
        )
    binding = {
        key: block.get(key)
        for key in (
            "schema_version", "receipt_id", "cdo_hash",
            "original_signature_sha256", "suite", "key_id",
            "public_key_b64", "key_bundle_sha256", "countersigned_at",
            "anchor_ref",
        )
    }
    canonical = canonical_json(binding)
    binding_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if block.get("binding_hash") != binding_hash:
        raise Failure(
            "Archive countersignature", "binding_hash does not match"
        )
    try:
        signature = _b64(block.get("signature_b64") or "")
    except Exception as exc:
        raise Failure("Archive countersignature", str(exc))
    context = b"PV-ARCHIVE-v1"
    try:
        if suite["signed_message"] == "cdo_hash":
            from cryptography.hazmat.primitives.asymmetric.ed25519 import (
                Ed25519PublicKey,
            )
            Ed25519PublicKey.from_public_bytes(public_raw).verify(
                signature, bytes.fromhex(binding_hash)
            )
        else:
            from cryptography.hazmat.primitives.asymmetric.mldsa import (
                MLDSA65PublicKey,
            )
            key = MLDSA65PublicKey.from_public_bytes(public_raw)
            if suite.get("prehash") is None:
                key.verify(signature, canonical.encode("utf-8"), context=context)
            else:
                mu = _hash_ml_dsa_mu(
                    public_raw, canonical.encode("utf-8"), context
                )
                key.verify_mu(signature, mu)
    except InvalidSignature:
        raise Failure(
            "Archive countersignature", "signature does not verify"
        )
    except Exception as exc:
        raise Failure("Archive countersignature", str(exc))
    passed.append("Archive countersignature")



_EVIDENCE_MODES = frozenset({"exact", "text", "date", "number"})
_EVIDENCE_OUTCOMES = frozenset({"resolved", "uncertain", "flagged"})
_EVIDENCE_STATEMENT = (
    "Relative to the pack-declared fields and recorded claims only; "
    "not a completeness or correctness claim about the underlying record."
)
_EVIDENCE_DATE_RE = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})"
    r"(?:[T ](\d{2}):(\d{2})(?::(\d{2})(?:\.[0-9]+)?)?"
    r"(?:Z|[+-]\d{2}:?\d{2})?)?$"
)
_EVIDENCE_NUMBER_RE = re.compile(r"^([+-]?)(\d+)(?:\.(\d+))?$")


def _evidence_normalize_value(value, comparison):
    raw = str(value if value is not None else "")
    mode = str(comparison or "text").strip().lower()
    if mode == "exact":
        return raw.strip()
    if mode == "date":
        candidate = raw.strip()
        match = _EVIDENCE_DATE_RE.fullmatch(candidate)
        if match:
            year, month, day, hour, minute, second = match.groups()
            if (
                1 <= int(month) <= 12
                and 1 <= int(day) <= 31
                and (hour is None or (
                    0 <= int(hour) <= 23
                    and 0 <= int(minute) <= 59
                    and (second is None or 0 <= int(second) <= 59)
                ))
            ):
                if hour is None:
                    return f"{year}-{month}-{day}"
                return f"{year}-{month}-{day}T{hour}:{minute}:{second or '00'}"
        return " ".join(raw.split()).lower()
    if mode == "number":
        candidate = re.sub(r"\s+", "", raw).replace(",", "")
        match = _EVIDENCE_NUMBER_RE.fullmatch(candidate)
        if match:
            sign, int_part, frac = match.groups()
            int_part = int_part.lstrip("0") or "0"
            frac = (frac or "").rstrip("0")
            is_zero = int_part == "0" and not frac
            prefix = "-" if sign == "-" and not is_zero else ""
            return f"{prefix}{int_part}" + (f".{frac}" if frac else "")
        return " ".join(raw.split()).lower()
    return " ".join(raw.split()).lower()


def _validate_evidence_authority_fields(
    *,
    authority,
    scope,
    intake_class,
    subtype,
    evidence_kind,
    authority_source,
    check: str,
    require_marker: bool = False,
):
    """ADR 0094: validate optional evidence-authority metadata fail-closed."""
    allowed_authority = {"binding", "grounding", "precedent", "advisory", "contextual"}
    allowed_intake = {"authoritative", "emergent"}
    allowed_scope = {"case", "environment"}
    if authority not in (None, "") and authority not in allowed_authority:
        raise Failure(check, f"authority {authority!r} is not one of the five")
    if scope not in (None, "") and scope not in allowed_scope:
        raise Failure(check, f"scope {scope!r} is not case or environment")
    if intake_class not in (None, "") and intake_class not in allowed_intake:
        raise Failure(check, f"intake_class {intake_class!r} is invalid")
    if authority == "binding" and intake_class == "emergent":
        raise Failure(check, "intake_class emergent cannot pair with authority binding")
    if (
        intake_class == "authoritative"
        and authority in {"advisory", "precedent", "contextual"}
        and not str(subtype or "").strip()
    ):
        raise Failure(
            check,
            "authoritative intake_class with advisory/precedent/contextual requires subtype",
        )
    marker_present = authority_source is not None
    new_fields_present = any(
        v not in (None, "") for v in (intake_class, evidence_kind)
    ) or marker_present
    if not new_fields_present and not require_marker:
        return
    if not isinstance(authority_source, dict):
        raise Failure(check, "authority_source must be an object")
    origin = str(authority_source.get("origin") or "")
    if origin not in {"pack", "legacy_fallback"}:
        raise Failure(check, f"authority_source.origin {origin!r} is invalid")
    if origin == "pack":
        for key in ("pack_id", "pack_version", "pack_hash"):
            if not str(authority_source.get(key) or "").strip():
                raise Failure(check, f"authority_source.{key} is required for pack origin")
        if authority not in allowed_authority or intake_class not in allowed_intake:
            raise Failure(
                check,
                "pack authority_source requires authority and intake_class",
            )
    else:
        if any(authority_source.get(k) for k in ("pack_id", "pack_version", "pack_hash")):
            raise Failure(check, "legacy_fallback authority_source must not carry pack identity")
        if intake_class == "authoritative":
            raise Failure(check, "legacy_fallback authority_source must not claim authoritative intake")


def _evidence_authority_from_meta(meta):
    if not isinstance(meta, dict):
        return None
    return meta.get("evidence_authority")


def _evidence_claim_doc(raw):
    return {
        "claim_id": raw.get("claim_id"),
        "field_key": raw.get("field_key"),
        "value": raw.get("value"),
        "normalized_value": raw.get("normalized_value"),
        "source_kind": raw.get("source_kind") or "manual",
        "source_id": raw.get("source_id"),
        "source_label": raw.get("source_label"),
        "document_id": raw.get("document_id"),
        "excerpt": raw.get("excerpt"),
        "claimed_at": raw.get("claimed_at"),
        "actor_id": raw.get("actor_id"),
        "metadata": raw.get("metadata") or {},
    }


def _evidence_adj_doc(raw):
    return {
        "adjudication_id": raw.get("adjudication_id"),
        "field_key": raw.get("field_key"),
        "outcome": raw.get("outcome"),
        "chosen_value": raw.get("chosen_value"),
        "chosen_normalized_value": raw.get("chosen_normalized_value"),
        "reason": raw.get("reason"),
        "actor_id": raw.get("actor_id"),
        "conflict_signature": raw.get("conflict_signature"),
        "claim_ids": sorted(str(x) for x in (raw.get("claim_ids") or [])),
        "created_at": raw.get("created_at"),
    }


def _evidence_claim_attestation_doc(raw):
    return {
        "attestation_id": raw.get("attestation_id"),
        "field_key": raw.get("field_key"),
        "claim_id": raw.get("claim_id"),
        "claim_content_hash": raw.get("claim_content_hash"),
        "actor_id": raw.get("actor_id"),
        "actor_role": raw.get("actor_role"),
        "note": raw.get("note"),
        "attested_at": raw.get("attested_at"),
    }


def _evidence_field_signature(claims):
    ordered = sorted(
        claims,
        key=lambda c: (str(c.get("claim_id") or ""),
                       str(c.get("normalized_value") or "")),
    )
    return canonical_hash([
        [str(c.get("claim_id") or ""), str(c.get("normalized_value") or "")]
        for c in ordered
    ])


def _evidence_latest_adj(adjudications):
    if not adjudications:
        return None
    return max(
        adjudications,
        key=lambda a: (str(a.get("created_at") or ""),
                       str(a.get("adjudication_id") or "")),
    )


def verify_evidence_reconciliation(block, passed):
    """Pack-declared evidence claims, conflicts, adjudications and gaps.

    Optional/additive: legacy receipts without the block verify unchanged.
    The check recomputes every claim/adjudication/attestation hash,
    re-derives the conflict set and readiness, and enforces any pack-declared
    attestation requirement.
    """
    if not isinstance(block, dict):
        raise Failure("evidence_reconciliation", "expected an object")
    if block.get("schema_version") != "evidence_reconciliation.v1":
        raise Failure("evidence_reconciliation.schema_version",
                      "expected evidence_reconciliation.v1")
    schema = block.get("schema")
    if not isinstance(schema, dict):
        raise Failure("evidence_reconciliation.schema", "expected an object")
    raw_fields = schema.get("fields")
    if not isinstance(raw_fields, list):
        raise Failure("evidence_reconciliation.schema", "fields must be a list")
    if canonical_hash(schema) != block.get("schema_hash"):
        raise Failure("evidence_reconciliation.schema_hash",
                      "schema does not hash to its claimed schema_hash")
    specs = {}
    for raw in raw_fields:
        if not isinstance(raw, dict):
            raise Failure("evidence_reconciliation.schema", "field must be an object")
        key = str(raw.get("key") or "")
        if not key or key in specs:
            raise Failure("evidence_reconciliation.schema",
                          "field keys must be non-empty and unique")
        comparison = str(raw.get("comparison") or "text").lower()
        if comparison not in _EVIDENCE_MODES:
            raise Failure("evidence_reconciliation.schema",
                          f"unknown comparison mode {comparison!r}")
        raw_kinds = raw.get("evidence_kinds")
        evidence_kinds = None
        if raw_kinds is not None:
            if (
                not isinstance(raw_kinds, list)
                or not raw_kinds
                or any(not isinstance(k, str) or not k.strip() for k in raw_kinds)
                or len({k.strip() for k in raw_kinds}) != len(raw_kinds)
            ):
                raise Failure(
                    "evidence_reconciliation.schema",
                    "evidence_kinds must be a non-empty unique list of kind names",
                )
            evidence_kinds = [k.strip() for k in raw_kinds]
        spec = {
            "key": key,
            "label": raw.get("label") or key,
            "description": raw.get("description") or "",
            "comparison": comparison,
            "required": bool(raw.get("required")),
            **({"evidence_kinds": evidence_kinds} if evidence_kinds is not None else {}),
        }
        raw_roles = raw.get("attester_roles")
        if raw_roles is not None:
            if (
                not isinstance(raw_roles, list)
                or not raw_roles
                or any(not isinstance(r, str) or not r.strip() for r in raw_roles)
                or len({r.strip().lower() for r in raw_roles}) != len(raw_roles)
            ):
                raise Failure(
                    "evidence_reconciliation.schema",
                    "attester_roles must be a non-empty unique list of role names",
                )
            normalized_roles = [r.strip().lower() for r in raw_roles]
            spec["attester_roles"] = normalized_roles
            spec["attestation_required"] = bool(raw.get("attestation_required"))
        elif raw.get("attestation_required"):
            raise Failure(
                "evidence_reconciliation.schema",
                "attestation_required requires non-empty attester_roles",
            )
        specs[key] = spec

    raw_claims = block.get("claims")
    if not isinstance(raw_claims, list):
        raise Failure("evidence_reconciliation.claims", "claims must be a list")
    claims = []
    seen_claims = set()
    for raw in raw_claims:
        if not isinstance(raw, dict):
            raise Failure("evidence_reconciliation.claims", "claim must be an object")
        doc = _evidence_claim_doc(raw)
        cid = str(doc.get("claim_id") or "")
        if not cid or cid in seen_claims:
            raise Failure("evidence_reconciliation.claims",
                          "claim ids must be non-empty and unique")
        seen_claims.add(cid)
        if canonical_hash(doc) != raw.get("content_hash"):
            raise Failure("evidence_reconciliation.claims",
                          f"claim {cid[:16]}… does not hash to its content_hash")
        _ea = _evidence_authority_from_meta(doc.get("metadata"))
        if _ea is not None:
            if not isinstance(_ea, dict):
                raise Failure("evidence_reconciliation.claims.evidence_authority",
                              "evidence_authority must be an object")
            _validate_evidence_authority_fields(
                authority=_ea.get("authority"),
                scope=_ea.get("scope"),
                intake_class=_ea.get("intake_class"),
                subtype=_ea.get("subtype"),
                evidence_kind=_ea.get("evidence_kind"),
                authority_source=_ea.get("authority_source"),
                check="evidence_reconciliation.claims.evidence_authority",
                require_marker=True,
            )
        key = str(doc.get("field_key") or "")
        spec = specs.get(key)
        if spec is None:
            raise Failure("evidence_reconciliation.claims",
                          f"claim references undeclared field {key!r}")
        if (
            spec.get("evidence_kinds") is not None
            and isinstance(_ea, dict)
            and _ea.get("evidence_kind")
            and _ea.get("evidence_kind") not in spec["evidence_kinds"]
        ):
            raise Failure(
                "evidence_reconciliation.claims.evidence_authority",
                f"evidence_kind {_ea.get('evidence_kind')!r} is not allowed "
                f"for field {key!r}",
            )
        expected_norm = _evidence_normalize_value(
            doc.get("value"), spec["comparison"]
        )
        if doc.get("normalized_value") != expected_norm:
            raise Failure("evidence_reconciliation.claims",
                          f"claim {cid[:16]}… carries a non-canonical value")
        claims.append({**doc, "content_hash": raw.get("content_hash")})

    raw_adjs = block.get("adjudications")
    if not isinstance(raw_adjs, list):
        raise Failure("evidence_reconciliation.adjudications",
                      "adjudications must be a list")
    adjudications = []
    seen_adjs = set()
    for raw in raw_adjs:
        if not isinstance(raw, dict):
            raise Failure("evidence_reconciliation.adjudications",
                          "adjudication must be an object")
        doc = _evidence_adj_doc(raw)
        aid = str(doc.get("adjudication_id") or "")
        if not aid or aid in seen_adjs:
            raise Failure("evidence_reconciliation.adjudications",
                          "adjudication ids must be non-empty and unique")
        seen_adjs.add(aid)
        if canonical_hash(doc) != raw.get("content_hash"):
            raise Failure("evidence_reconciliation.adjudications",
                          f"adjudication {aid[:16]}… does not hash to its content_hash")
        key = str(doc.get("field_key") or "")
        spec = specs.get(key)
        if spec is None:
            raise Failure("evidence_reconciliation.adjudications",
                          f"adjudication references undeclared field {key!r}")
        if doc.get("outcome") not in _EVIDENCE_OUTCOMES:
            raise Failure("evidence_reconciliation.adjudications",
                          f"unknown adjudication outcome {doc.get('outcome')!r}")
        if not str(doc.get("reason") or "").strip():
            raise Failure("evidence_reconciliation.adjudications",
                          "adjudication reason must be non-empty")
        if not str(doc.get("actor_id") or "").strip():
            raise Failure("evidence_reconciliation.adjudications",
                          "adjudication actor_id must be non-empty")
        chosen = doc.get("chosen_value")
        chosen_norm = doc.get("chosen_normalized_value")
        if chosen is not None:
            if chosen_norm != _evidence_normalize_value(chosen, spec["comparison"]):
                raise Failure("evidence_reconciliation.adjudications",
                              "chosen value is not canonically normalized")
        elif chosen_norm is not None:
            raise Failure("evidence_reconciliation.adjudications",
                          "chosen_normalized_value without chosen_value")
        if doc.get("outcome") == "resolved":
            if not str(chosen or "").strip():
                raise Failure("evidence_reconciliation.adjudications",
                              "resolved adjudication requires a chosen value")
            distinct = {
                str(c.get("normalized_value") or "")
                for c in claims
                if str(c.get("field_key") or "") == key
            }
            if chosen_norm not in distinct:
                raise Failure("evidence_reconciliation.adjudications",
                              "resolved value is not one of the field's claims")
        adjudications.append({**doc, "content_hash": raw.get("content_hash")})

    claims_by_id = {str(c.get("claim_id") or ""): c for c in claims}

    raw_claim_atts = block.get("claim_attestations", [])
    if raw_claim_atts is None:
        raw_claim_atts = []
    if not isinstance(raw_claim_atts, list):
        raise Failure("evidence_reconciliation.claim_attestations",
                      "claim_attestations must be a list")
    claim_attestations = []
    seen_claim_atts = set()
    for raw in raw_claim_atts:
        if not isinstance(raw, dict):
            raise Failure("evidence_reconciliation.claim_attestations",
                          "claim attestation must be an object")
        doc = _evidence_claim_attestation_doc(raw)
        aid = str(doc.get("attestation_id") or "")
        if not aid or aid in seen_claim_atts:
            raise Failure("evidence_reconciliation.claim_attestations",
                          "claim attestation ids must be non-empty and unique")
        seen_claim_atts.add(aid)
        if canonical_hash(doc) != raw.get("content_hash"):
            raise Failure("evidence_reconciliation.claim_attestations",
                          f"claim attestation {aid[:16]}… does not hash to its content_hash")
        key = str(doc.get("field_key") or "")
        spec = specs.get(key)
        if spec is None:
            raise Failure("evidence_reconciliation.claim_attestations",
                          f"claim attestation references undeclared field {key!r}")
        if not spec.get("attester_roles"):
            raise Failure("evidence_reconciliation.claim_attestations",
                          f"field {key!r} has no pack-declared attester_roles")
        claim = claims_by_id.get(str(doc.get("claim_id") or ""))
        if claim is None:
            raise Failure("evidence_reconciliation.claim_attestations",
                          f"claim attestation references unknown claim {doc.get('claim_id')!r}")
        if str(claim.get("field_key") or "") != key:
            raise Failure("evidence_reconciliation.claim_attestations",
                          "claim attestation field does not match claim field")
        if str(doc.get("claim_content_hash") or "") != str(claim.get("content_hash") or ""):
            raise Failure("evidence_reconciliation.claim_attestations",
                          "claim attestation does not bind the claim content hash")
        if not str(doc.get("actor_id") or "").strip():
            raise Failure("evidence_reconciliation.claim_attestations",
                          "claim attestation actor_id must be non-empty")
        if not str(doc.get("note") or "").strip():
            raise Failure("evidence_reconciliation.claim_attestations",
                          "claim attestation note must be non-empty")
        if str(doc.get("actor_role") or "") not in spec["attester_roles"]:
            raise Failure("evidence_reconciliation.claim_attestations",
                          f"actor_role {doc.get('actor_role')!r} is not allowed for field {key!r}")
        claim_attestations.append({**doc, "content_hash": raw.get("content_hash")})

    by_field = {}
    for claim in claims:
        by_field.setdefault(str(claim.get("field_key") or ""), []).append(claim)
    adj_by_field = {}
    for adj in adjudications:
        adj_by_field.setdefault(str(adj.get("field_key") or ""), []).append(adj)

    expected_fields = []
    expected_conflicts = []
    field_states = []
    for key in sorted(specs):
        spec = specs[key]
        field_claims = sorted(
            by_field.get(key, []),
            key=lambda c: (str(c.get("claim_id") or ""),
                           str(c.get("normalized_value") or "")),
        )
        claim_ids = [str(c.get("claim_id") or "") for c in field_claims]
        distinct_values = sorted({
            str(c.get("normalized_value") or "") for c in field_claims
        })
        signature = _evidence_field_signature(field_claims)
        is_conflict = len(distinct_values) > 1
        latest_adj = _evidence_latest_adj(adj_by_field.get(key, []))
        effective = (
            latest_adj
            if latest_adj is not None
            and str(latest_adj.get("conflict_signature") or "") == signature
            else None
        )
        if not field_claims:
            state = "missing"
            value = None
        elif is_conflict:
            state = "conflict_open"
            value = None
        else:
            state = "consistent"
            value = distinct_values[0]
        adjudication_id = None
        if effective is not None:
            state = str(effective.get("outcome") or "flagged")
            adjudication_id = str(effective.get("adjudication_id") or "")
            chosen = effective.get("chosen_normalized_value")
            value = str(chosen) if chosen is not None and chosen != "" else None
        conflict_id = f"conf-{signature[:12]}" if is_conflict else None
        field_out = {
            "key": key,
            "label": spec["label"],
            "description": spec["description"],
            "comparison": spec["comparison"],
            "required": spec["required"],
            "claim_count": len(field_claims),
            "distinct_values": distinct_values,
            "state": state,
            "conflict_id": conflict_id,
            "value": value,
            "adjudication_id": adjudication_id,
        }
        if "attester_roles" in spec or "attestation_required" in spec:
            claim_hashes = {
                str(c.get("claim_id") or ""): str(c.get("content_hash") or "")
                for c in field_claims
            }
            allowed_roles = set(spec.get("attester_roles") or [])
            valid_att = []
            for att in claim_attestations:
                if str(att.get("field_key") or "") != key:
                    continue
                cid = str(att.get("claim_id") or "")
                if not cid or cid not in claim_hashes:
                    continue
                if str(att.get("claim_content_hash") or "") != claim_hashes[cid]:
                    continue
                if allowed_roles and str(att.get("actor_role") or "") not in allowed_roles:
                    continue
                if not str(att.get("actor_id") or "").strip():
                    continue
                valid_att.append(att)
            field_out.update({
                "attestation_required": bool(spec.get("attestation_required")),
                "attestation_count": len(valid_att),
                "attestation_actor_ids": sorted({
                    str(a.get("actor_id") or "") for a in valid_att
                }),
                "attestation_satisfied": bool(valid_att),
            })
        expected_fields.append(field_out)
        field_states.append([key, state, value])
        if is_conflict:
            expected_conflicts.append({
                "conflict_id": conflict_id,
                "field_key": key,
                "label": spec["label"],
                "signature": signature,
                "claim_ids": claim_ids,
                "distinct_values": distinct_values,
                "status": state if state in _EVIDENCE_OUTCOMES else "open",
                "adjudication_id": adjudication_id,
                "chosen_normalized_value": (
                    value if effective is not None else None
                ),
            })

    missing_required = sorted(
        f["key"] for f in expected_fields
        if f["required"] and f["claim_count"] == 0
    )
    has_attestation_contract = any(
        "attester_roles" in spec or "attestation_required" in spec
        for spec in specs.values()
    )
    missing_attestations = sorted(
        f["key"] for f in expected_fields
        if f.get("attestation_required")
        and f.get("claim_count", 0) > 0
        and not f.get("attestation_satisfied")
    ) if has_attestation_contract else []
    open_conflicts = sum(1 for c in expected_conflicts if c["status"] == "open")
    resolved_conflicts = sum(1 for c in expected_conflicts if c["status"] == "resolved")
    uncertain_fields = sorted(
        f["key"] for f in expected_fields if f["state"] == "uncertain"
    )
    flagged_fields = sorted(
        f["key"] for f in expected_fields if f["state"] == "flagged"
    )
    resolved_fields = sorted(
        f["key"] for f in expected_fields if f["state"] == "resolved"
    )
    has_gaps = bool(
        missing_required or missing_attestations or open_conflicts
        or uncertain_fields or flagged_fields
    )
    expected_readiness = {
        "declared_fields": len(expected_fields),
        "present_fields": sum(1 for f in expected_fields if f["claim_count"] > 0),
        "missing_required": missing_required,
        "conflict_count": len(expected_conflicts),
        "open_conflicts": open_conflicts,
        "resolved_conflicts": resolved_conflicts,
        "uncertain_fields": uncertain_fields,
        "flagged_fields": flagged_fields,
        "resolved_fields": resolved_fields,
        "has_required_gaps": bool(missing_required or missing_attestations),
        "has_open_conflicts": bool(open_conflicts),
        "status": "gaps_open" if has_gaps else "no_open_gaps",
        "statement": _EVIDENCE_STATEMENT,
    }
    if has_attestation_contract:
        expected_readiness["missing_attestations"] = missing_attestations
        expected_readiness["has_missing_attestations"] = bool(missing_attestations)
    if canonical_hash(expected_fields) != canonical_hash(block.get("fields")):
        raise Failure("evidence_reconciliation.fields",
                      "field states do not match the signed claims and adjudications")
    if canonical_hash(expected_conflicts) != canonical_hash(block.get("conflicts")):
        raise Failure("evidence_reconciliation.conflicts",
                      "conflict register does not match the signed claims")
    if canonical_hash(expected_readiness) != canonical_hash(block.get("readiness")):
        raise Failure("evidence_reconciliation.readiness",
                      "readiness summary does not match the signed claims")
    state_hash_payload = {
        "schema_hash": block.get("schema_hash"),
        "claim_hashes": sorted(str(c.get("content_hash") or "") for c in claims),
        "adjudication_hashes": sorted(
            str(a.get("content_hash") or "") for a in adjudications
        ),
        "field_states": field_states,
    }
    if claim_attestations:
        state_hash_payload["claim_attestation_hashes"] = sorted(
            str(a.get("content_hash") or "") for a in claim_attestations
        )
    expected_state_hash = canonical_hash(state_hash_payload)
    if expected_state_hash != block.get("state_hash"):
        raise Failure("evidence_reconciliation.state_hash",
                      "evidence state hash does not match the signed block")
    att = block.get("attestation")
    if att is not None:
        if not isinstance(att, dict):
            raise Failure("evidence_reconciliation.attestation",
                          "attestation must be an object")
        att_doc = {
            "attestation_id": att.get("attestation_id"),
            "pack_id": att.get("pack_id"),
            "schema_hash": att.get("schema_hash"),
            "state_hash": att.get("state_hash"),
            "actor_id": att.get("actor_id"),
            "note": att.get("note"),
            "snapshot": att.get("snapshot"),
            "attested_at": att.get("attested_at"),
        }
        if canonical_hash(att_doc) != att.get("content_hash"):
            raise Failure("evidence_reconciliation.attestation",
                          "attestation does not hash to its content_hash")
        if att.get("schema_hash") != block.get("schema_hash"):
            raise Failure("evidence_reconciliation.attestation",
                          "attestation schema hash does not match the block")
        if att.get("state_hash") != expected_state_hash:
            raise Failure("evidence_reconciliation.attestation",
                          "attestation is stale for the bound evidence state")
        if att.get("pack_id") != (block.get("pack_id") or ""):
            raise Failure("evidence_reconciliation.attestation",
                          "attestation pack id does not match the block")
        if not str(att.get("note") or "").strip():
            raise Failure("evidence_reconciliation.attestation",
                          "attestation note must be non-empty")
        if not str(att.get("actor_id") or "").strip():
            raise Failure("evidence_reconciliation.attestation",
                          "attestation actor_id must be non-empty")
        expected_snapshot = {
            "schema_hash": block.get("schema_hash"),
            "state_hash": expected_state_hash,
            "declared_fields": expected_readiness["declared_fields"],
            "present_fields": expected_readiness["present_fields"],
            "missing_required": list(expected_readiness["missing_required"]),
            "conflict_count": expected_readiness["conflict_count"],
            "open_conflicts": expected_readiness["open_conflicts"],
            "uncertain_fields": list(expected_readiness["uncertain_fields"]),
            "flagged_fields": list(expected_readiness["flagged_fields"]),
            "status": expected_readiness["status"],
        }
        if "missing_attestations" in expected_readiness:
            expected_snapshot["missing_attestations"] = list(
                expected_readiness["missing_attestations"]
            )
        if canonical_hash(expected_snapshot) != canonical_hash(att.get("snapshot")):
            raise Failure("evidence_reconciliation.attestation",
                          "attestation snapshot does not match the bound state")
    elif schema.get("require_attestation"):
        raise Failure("evidence_reconciliation.attestation",
                      "this pack requires a current evidence-readiness attestation")
    passed.append("evidence_reconciliation")


_CONSENT_PURPOSES = frozenset({
    "treatment", "payer", "research", "audit",
    "claimant_only", "respondent_only",
})


def verify_legal_floors(
    cdo: dict, receipt: dict, passed: list, skipped: list,
) -> None:
    """Cross-check declared pack legal floors against the consent projection.

    New receipts carry a platform-signed ``consent_projection`` in the
    system receipt evidence payload. When it is absent, the check is
    skipped so historical records keep their verification semantics.
    """
    system = receipt.get("system_receipt") or {}
    body = system.get("body") or {}
    evidence = body.get("evidence") or {}
    projection = evidence.get("consent_projection")
    if projection is None:
        projection = receipt.get("consent_projection")
    if projection is None:
        skipped.append("Legal floor cross-check (no consent projection; legacy record)")
        return
    if not isinstance(projection, dict):
        raise Failure("Legal floor", "consent projection must be an object")
    if projection.get("schema_version") != "consent_projection.v1":
        raise Failure(
            "Legal floor",
            "unsupported consent projection schema: "
            f"{projection.get('schema_version')!r}",
        )
    consent = cdo.get("consent") if isinstance(cdo.get("consent"), dict) else {}
    metadata = cdo.get("metadata") if isinstance(cdo.get("metadata"), dict) else {}
    meta_purpose = str(metadata.get("purpose") or "treatment").strip().lower()
    decision_purpose = str(
        projection.get("decision_purpose") or meta_purpose
    ).strip().lower()
    if decision_purpose not in _CONSENT_PURPOSES:
        raise Failure(
            "Legal floor",
            f"unknown decision purpose {decision_purpose!r}",
        )
    if decision_purpose != meta_purpose:
        raise Failure(
            "Legal floor",
            f"consent projection purpose {decision_purpose!r} does not match "
            f"metadata.purpose {meta_purpose!r}",
        )
    status = projection.get("status_at_decision")
    if status != "active":
        raise Failure(
            "Legal floor",
            f"consent projection status at decision was {status!r}",
        )
    raw_purposes = projection.get("authorized_purposes")
    if not isinstance(raw_purposes, list):
        raise Failure(
            "Legal floor",
            "consent projection authorized_purposes must be a list",
        )
    authorized = {
        str(value).strip().lower() for value in raw_purposes
        if str(value or "").strip()
    }
    unknown_purposes = sorted(authorized - _CONSENT_PURPOSES)
    if unknown_purposes:
        raise Failure(
            "Legal floor",
            f"consent projection names unknown purpose(s): {unknown_purposes}",
        )
    if not authorized:
        raise Failure(
            "Legal floor",
            "consent projection has no authorized purposes",
        )
    if decision_purpose not in authorized:
        raise Failure(
            "Legal floor",
            f"decision purpose {decision_purpose!r} is not authorized by the "
            f"consent projection {sorted(authorized)}",
        )
    legal_basis = projection.get("legal_basis")
    if not isinstance(legal_basis, str) or not legal_basis.strip():
        raise Failure("Legal floor", "consent projection legal_basis is empty")
    consent_basis = consent.get("legal_basis")
    if (
        isinstance(consent_basis, str) and consent_basis.strip()
        and consent_basis != legal_basis
    ):
        raise Failure(
            "Legal floor",
            "consent projection legal_basis disagrees with the signed consent block",
        )
    if (
        consent.get("ref_kind") and projection.get("ref_kind")
        and consent.get("ref_kind") != projection.get("ref_kind")
    ):
        raise Failure(
            "Legal floor",
            "consent projection ref_kind disagrees with the signed consent block",
        )

    raw_packs = metadata.get("packs")
    if isinstance(raw_packs, list):
        packs = [str(value).strip() for value in raw_packs if str(value or "").strip()]
    elif metadata.get("pack"):
        packs = [str(metadata["pack"]).strip()]
    else:
        packs = []
    raw_floors = metadata.get("pack_legal_bases")
    if raw_floors is None:
        passed.append("Legal floor")
        return
    if not isinstance(raw_floors, dict) or not raw_floors:
        raise Failure(
            "Legal floor",
            "metadata.pack_legal_bases must be a non-empty object",
        )
    floors: dict[str, str] = {}
    for pack_id, floor in raw_floors.items():
        key = str(pack_id or "").strip()
        if not key:
            raise Failure("Legal floor", "metadata.pack_legal_bases has an empty pack id")
        if not isinstance(floor, str) or not floor.strip():
            raise Failure(
                "Legal floor",
                f"declared legal floor for pack {key!r} is empty",
            )
        floors[key] = floor.strip()
    if packs:
        normalize = lambda value: str(value).strip().replace("_", "-")
        floor_keys = {normalize(key): key for key in floors}
        pack_keys = {normalize(value) for value in packs}
        for pack_id in packs:
            if normalize(pack_id) not in floor_keys:
                raise Failure(
                    "Legal floor",
                    f"pack {pack_id!r} declares no legal floor in "
                    "metadata.pack_legal_bases",
                )
        extra = sorted(set(floor_keys) - pack_keys)
        if extra:
            raise Failure(
                "Legal floor",
                f"metadata.pack_legal_bases names undeclared pack(s): {extra}",
            )
    authorized_floors = projection.get("authorized_floors")
    if authorized_floors is not None:
        if not isinstance(authorized_floors, dict):
            raise Failure(
                "Legal floor",
                "consent projection authorized_floors must be an object",
            )
        normalized_authorized = {
            str(key).strip(): (
                value.strip() if isinstance(value, str) else None
            )
            for key, value in authorized_floors.items()
        }
        for pack_id, floor in floors.items():
            if normalized_authorized.get(pack_id) != floor:
                raise Failure(
                    "Legal floor",
                    f"declared legal floor for pack {pack_id!r} is not "
                    "authorized by the consent projection",
                )
    passed.append("Legal floor")


def deployment_requires_anchor() -> bool:
    """True when the deployment profile requires a signer anchor.

    Production (``APP_ENV=production``/``prod``) fails closed regardless of
    other flags. Elsewhere an explicit ``PV_REQUIRE_ANCHOR=1`` enables the
    same guard; local development keeps anchors optional for fixtures.
    """
    app_env = os.environ.get("APP_ENV", "development").strip().lower()
    if app_env in ("production", "prod"):
        return True
    raw = os.environ.get("PV_REQUIRE_ANCHOR", "").strip().lower()
    return raw in ("1", "true", "yes", "on")


def verify(
    receipt: dict,
    skipped_out: list[str] | None = None,
    anchor: dict | None = None,
    require_anchor: bool | None = None,
    anchor_info_out: dict | None = None,
) -> list[str]:
    """Return a list of check names that passed. Raise Failure on first failure.

    Optional `skipped_out` collects named checks that could not run
    because their evidence is absent and the pack does not require
    them. An auditor can then tell "not required" from "missing".

    ``require_anchor`` is a verifier policy, not a record field. When true,
    or when the deployment profile requires anchors (``APP_ENV=production``
    or ``PV_REQUIRE_ANCHOR=1``), a missing anchor is a failure: the verifier
    will not claim chair attribution without the external key binding. An
    explicit False cannot disable a deployment that requires anchors; local
    development leaves anchors optional when neither is set. The signed
    deployment policy field ``signature_requirements.policy_require_anchor``
    is also enforced when true.

    Optional `anchor_info_out` receives structured anchor binding,
    revocation and signing-window detail when an anchor is verified.
    """
    passed: list[str] = []
    skipped = skipped_out if skipped_out is not None else []
    _deployment_requires_anchor = deployment_requires_anchor()
    _effective_require_anchor = bool(require_anchor) or _deployment_requires_anchor
    _cdo_for_policy = receipt.get("cdo_payload") or {}
    _sig_req_for_policy = _cdo_for_policy.get("signature_requirements") or {}
    _signed_policy_requires_anchor = (
        isinstance(_sig_req_for_policy, dict)
        and _sig_req_for_policy.get("policy_require_anchor") is True
    )
    if (
        _effective_require_anchor or _signed_policy_requires_anchor
    ) and anchor is None:
        raise Failure(
            "Signer anchor",
            "an anchor is required by policy; supply --anchor",
        )
    requirements = verifier_requirements(receipt.get("cdo_payload") or {})

    # 1. Schema versions
    if receipt.get("schema_version") != "cdr.v1":
        raise Failure(
            "Schema version",
            f"expected 'cdr.v1', got {receipt.get('schema_version')!r}",
        )
    cdo = receipt.get("cdo_payload") or {}
    # Prefer the exact canonical bytes if the CDR includes them.
    # They are the bytes that were hashed at signing time and are
    # immune to re-serialization drift (e.g. FastAPI JSON converting
    # whole-number floats 0.0 -> 0). See BACKEND_WIRING_PLAN.md
    # Sprint 0.5.
    cdo_canonical_str = receipt.get("cdo_payload_canonical")
    if cdo_canonical_str is not None:
        _scheme = receipt.get("cdo_payload_canonicalization")
        if _scheme not in SUPPORTED_CANONICALIZATIONS:
            raise Failure(
                "CDO canonicalization",
                f"unsupported or missing scheme {_scheme!r}",
            )
    _cdo_version = cdo.get("schema_version")
    if _cdo_version not in ("cdo.v1", "cdo.v2"):
        raise Failure(
            "CDO schema version",
            f"expected 'cdo.v1' or 'cdo.v2', got {_cdo_version!r}",
        )
    if check_cdo_signature_requirements(receipt, cdo):
        passed.append("Signature requirements")
    ref = cdo.get("process_trace_ref")
    if ref is not None:
        if not isinstance(ref, dict):
            raise Failure("Process trace reference", "process_trace_ref must be an object")
        if ref.get("schema_version") != "process_trace_ref.v1":
            raise Failure(
                "Process trace reference",
                f"unsupported process_trace_ref schema: {ref.get('schema_version')!r}",
            )
        trace_hash = ref.get("trace_hash")
        if (
            not isinstance(trace_hash, str)
            or len(trace_hash) != 64
            or any(ch not in "0123456789abcdef" for ch in trace_hash)
        ):
            raise Failure("Process trace reference", "trace_hash must be a 64-character lowercase hex digest")
        if not ref.get("run_id"):
            raise Failure("Process trace reference", "run_id is required")
        passed.append("Process trace reference")
    skill_refs = cdo.get("skill_refs")
    if skill_refs is not None:
        if not isinstance(skill_refs, list):
            raise Failure("Skill references", "skill_refs must be a list")
        seen_invocations: set[str] = set()
        for index, ref in enumerate(skill_refs):
            label = f"skill_refs[{index}]"
            if not isinstance(ref, dict):
                raise Failure("Skill references", f"{label} must be an object")
            allowed_ref_fields = {
                "schema_version", "invocation_id", "pack_id", "skill_name",
                "version", "content_hash", "pack_hash", "resource_hashes",
                "tool_ceiling", "resolved_tools_hash", "input_hash",
                "output_hash", "actor_id", "invocation_hash",
            }
            unknown_ref_fields = sorted(set(ref) - allowed_ref_fields)
            if unknown_ref_fields:
                raise Failure(
                    "Skill references",
                    f"{label} has unexpected field(s): {unknown_ref_fields}",
                )
            if ref.get("schema_version") != "skill_ref.v1":
                raise Failure(
                    "Skill references",
                    f"{label}.schema_version unsupported: {ref.get('schema_version')!r}",
                )
            for field in (
                "invocation_id", "pack_id", "skill_name", "version",
                "content_hash", "input_hash", "resolved_tools_hash",
            ):
                if not isinstance(ref.get(field), str) or not ref.get(field):
                    raise Failure("Skill references", f"{label}.{field} is required")
            if not _is_sha256_hex(ref.get("content_hash")):
                raise Failure("Skill references", f"{label}.content_hash is not a SHA-256 hex digest")
            if not _is_sha256_hex(ref.get("input_hash")):
                raise Failure("Skill references", f"{label}.input_hash is not a SHA-256 hex digest")
            if ref.get("output_hash") is not None and not _is_sha256_hex(ref.get("output_hash")):
                raise Failure("Skill references", f"{label}.output_hash is not a SHA-256 hex digest")
            if not _is_sha256_hex(ref.get("resolved_tools_hash")):
                raise Failure("Skill references", f"{label}.resolved_tools_hash is not a SHA-256 hex digest")
            resources = ref.get("resource_hashes")
            if not isinstance(resources, list):
                raise Failure("Skill references", f"{label}.resource_hashes must be a list")
            for ridx, resource in enumerate(resources):
                if (
                    not isinstance(resource, dict)
                    or not isinstance(resource.get("path"), str)
                    or not _is_sha256_hex(resource.get("content_hash"))
                ):
                    raise Failure(
                        "Skill references",
                        f"{label}.resource_hashes[{ridx}] is malformed",
                    )
            if not isinstance(ref.get("tool_ceiling"), list):
                raise Failure("Skill references", f"{label}.tool_ceiling must be a list")
            invocation_id = ref["invocation_id"]
            if invocation_id in seen_invocations:
                raise Failure("Skill references", f"duplicate invocation_id {invocation_id!r}")
            seen_invocations.add(invocation_id)
            expected_hash = ref.get("invocation_hash")
            if not _is_sha256_hex(expected_hash):
                raise Failure("Skill references", f"{label}.invocation_hash is required")
            material = {
                key: value for key, value in ref.items()
                if key != "invocation_hash"
            }
            if canonical_hash(material) != expected_hash:
                raise Failure(
                    "Skill references",
                    f"{label}.invocation_hash does not match the referenced fields",
                )
        passed.append("Skill references")
    passed.append("Schema version")

    # 1b. The knowledge state's snapshot — the entries' sorted
    # 2. CDO hash
    if isinstance(cdo_canonical_str, str):
        import hashlib as _hl
        cdo_hash = _hl.sha256(cdo_canonical_str.encode("utf-8")).hexdigest()
        # The canonical string is what was signed; the parsed cdo is what
        # every downstream check reads. They must describe the same object,
        # or a tamper to cdo_payload alone passes every later check while
        # the signature still verifies the untouched canonical string.
        try:
            cdo_from_canon = json.loads(cdo_canonical_str)
        except (TypeError, ValueError):
            raise Failure(
                "CDO hash",
                "cdo_payload_canonical is not valid JSON",
            )
        if canonical_hash(cdo_from_canon) != canonical_hash(cdo):
            raise Failure(
                "CDO hash",
                "cdo_payload does not match cdo_payload_canonical",
            )
    else:
        # Fallback: old CDRs without canonical bytes. Re-canonicalize
        # the dict. This may fail verification for payloads with
        # whole-number floats — that is expected for the four legacy
        # CDRs produced before 2026-10-21.
        cdo_hash = canonical_hash(cdo)
    if cdo_hash != receipt.get("cdo_hash"):
        raise Failure(
            "CDO hash",
            f"recomputed {cdo_hash[:16]}… != claimed {str(receipt.get('cdo_hash'))[:16]}…",
        )
    passed.append("CDO hash")

    # 2a. Environment binding: the top-level, the CDO and the signed system
    # extension must not disagree. One authoritative source per field is the
    # rule; divergence between copies is a routing/scope error.
    _env_values = {
        str(v) for v in (
            receipt.get("environment_id"),
            ((cdo.get("environment") or {}).get("environment_id")),
            ((((receipt.get("system_receipt") or {}).get("body") or {})
              .get("extensions") or {}).get("environment_id")),
        ) if v
    }
    if len(_env_values) > 1:
        raise Failure(
            "Environment binding",
            f"environment ids disagree: {sorted(_env_values)}",
        )
    passed.append("Environment binding")

    # Optional pack-declared evidence reconciliation block. Legacy records
    # without it verify unchanged; when present every claim, conflict,
    # adjudication, readiness gap and attestation is recomputed.
    if isinstance(cdo, dict) and "evidence_reconciliation" in cdo and cdo.get("evidence_reconciliation") is not None:
        verify_evidence_reconciliation(cdo.get("evidence_reconciliation"), passed)

    # 2b. The knowledge state's snapshot — the entries' sorted
    # (kind, source, version, content_hash) tuples. A legacy CDR
    # with no knowledge state (empty snapshot, empty entries)
    # passes — the check is the snapshot's integrity, not its
    # presence.
    ks = (cdo.get("knowledge_state") or {}) if isinstance(cdo, dict) else {}
    claimed_snapshot = ks.get("snapshot_hash") or ""
    _entries = ks.get("entries") or []
    if claimed_snapshot or _entries:
        _tuples = sorted([
            [str(e.get("kind") or ""), str(e.get("source") or ""),
             str(e.get("version") or ""), str(e.get("content_hash") or "")]
            for e in _entries if isinstance(e, dict)
        ])
        _actual = canonical_hash(_tuples)
        if _actual != claimed_snapshot:
            raise Failure(
                "knowledge_state.snapshot_hash",
                f"the entries' hash is {_actual[:16]}…; "
                f"the claimed is "
                f"{claimed_snapshot[:16] if claimed_snapshot else '(empty)'}",
            )
        passed.append("knowledge_state.snapshot_hash")

        # ADR 0043: the entries carry the evidentiary fields, and the
        # vocabulary is checked. The claim this check makes is that the
        # receipt's evidence is well-formed; the claim the content
        # hashes match the source's bytes is the next check, and it
        # requires the chunk text in the entry.
        _KINDS = KINDS
        _AUTHORITIES = AUTHORITIES
        for _e in _entries:
            if not isinstance(_e, dict):
                continue
            _kind = str(_e.get("kind") or "")
            if _kind and _kind not in _KINDS:
                raise Failure(
                    "knowledge_state.entry.kind",
                    f"entry kind {_kind!r} is not a known evidence kind",
                )
            _meta = _e.get("metadata") or {}
            _auth = str(_meta.get("authority") or "")
            if _auth and _auth not in _AUTHORITIES:
                raise Failure(
                    "knowledge_state.entry.authority",
                    f"entry authority {_auth!r} is not one of the five",
                )
            _validate_evidence_authority_fields(
                authority=_meta.get("authority"),
                scope=_meta.get("scope"),
                intake_class=_meta.get("intake_class"),
                subtype=_meta.get("kind_subtype") or _meta.get("subtype"),
                evidence_kind=_meta.get("evidence_kind"),
                authority_source=_meta.get("authority_source"),
                check="knowledge_state.entry.evidence_authority",
            )
            _ch = str(_e.get("content_hash") or "")
            if _kind in EVIDENCE_KINDS and len(_ch) != 64:
                raise Failure(
                    "knowledge_state.entry.content_hash",
                    f"a {_kind} entry must carry a sha256 content_hash; got {_ch[:16]!r}",
                )
            # ADR 0043, the second claim: if the entry carries the
            # chunk's bytes, the hash must be of those bytes. A
            # tampered chunk fails here. Entries without content
            # (older receipts, and the non-evidence kinds) pass.
            _content = _meta.get("content")
            if _content and _kind in (
                "case_document", "policy", "clinical_record",
                "guideline", "precedent", "context",
            ):
                import hashlib as _hl
                _computed = _hl.sha256(
                    str(_content).encode("utf-8")
                ).hexdigest()
                if _computed != _ch:
                    raise Failure(
                        "knowledge_state.entry.content_hash",
                        f"entry {_e.get('source')!r} claims "
                        f"{_ch[:16]}…; the content hashes to "
                        f"{_computed[:16]}…",
                    )
            # Ontology assertions carry assertion_hash as content_hash.
            # Validate it is a well-formed sha256; no raw content
            # verification applies (the hash IS the assertion's identity).
            if _kind == "ontology_assertion" and _ch:
                if len(_ch) != 64:
                    raise Failure(
                        "knowledge_state.entry.content_hash",
                        f"an ontology_assertion entry must carry a "
                        f"sha256 assertion_hash; got {_ch[:16]!r}",
                    )
        passed.append("knowledge_state.entries")

        # ADR 0065: external-resource envelope. Optional field, so
        # historical receipts (which never carried it) verify unchanged.
        claimed_ext = ks.get("external_state_hash")
        if claimed_ext:
            _ext_tuples = sorted([
                [
                    str((e.get("metadata") or {}).get("resource_type") or ""),
                    str((e.get("metadata") or {}).get("resource_id") or ""),
                    str((e.get("metadata") or {}).get("revision") or ""),
                    str((e.get("metadata") or {}).get("asserted_at") or ""),
                    str((e.get("metadata") or {}).get("actor_id") or ""),
                    str((e.get("metadata") or {}).get("source_url") or ""),
                    str(e.get("version") or ""),
                    str(e.get("content_hash") or ""),
                ]
                for e in _entries
                if isinstance(e, dict)
                and str((e.get("metadata") or {}).get("ref_kind") or "") == "external_resource"
            ])
            if canonical_hash(_ext_tuples) != claimed_ext:
                raise Failure(
                    "knowledge_state.external_state_hash",
                    "the external-resource envelope does not match the signed hash",
                )
            passed.append("knowledge_state.external_state_hash")

        # ADR 0067: presentation state. Optional field, so historical
        # receipts and the 16-check kit verify exactly as before.
        pres = cdo.get("presentation_state")
        if pres:
            _exposure = {"PRIORITY", "PRESENCE", "CATEGORICAL", "LOCALIZATION",
                         "QUANTITATIVE", "NARRATIVE", "DIRECTIVE", "AGENTIC"}
            _independence = {"UNEXPOSED", "INDIRECTLY_EXPOSED",
                             "DIRECTLY_EXPOSED", "POST_ACTION"}
            _class = str(pres.get("exposure_class") or "")
            _ind = str(pres.get("independence_class") or "")
            if _class and _class not in _exposure:
                raise Failure("presentation_state.exposure_class",
                              f"unknown exposure class {_class!r}")
            if _ind not in _independence:
                raise Failure("presentation_state.independence_class",
                              f"unknown independence class {_ind!r}")
            _at = pres.get("presented_at")
            if _ind == "UNEXPOSED" and (_at or pres.get("context_signal")):
                raise Failure(
                    "presentation_state.independence_class",
                    "UNEXPOSED cannot carry a presentation or context signal",
                )
            if _ind == "DIRECTLY_EXPOSED" and not _at:
                raise Failure(
                    "presentation_state.independence_class",
                    "DIRECTLY_EXPOSED requires presented_at",
                )
            passed.append("presentation_state")

        # Connectivity declaration — optional additive check. Legacy receipts
        # and the frozen 16-check kit carry no field and verify as before.
        conn = cdo.get("connectivity")
        if conn:
            _modes = {"air_gapped", "hybrid"}
            if conn.get("schema_version") != "connectivity.v1":
                raise Failure("connectivity.schema_version", "expected connectivity.v1")
            _mode, _ceiling = conn.get("mode"), conn.get("policy_ceiling")
            if _mode not in _modes:
                raise Failure("connectivity.mode", f"unknown connectivity mode {_mode!r}")
            if _ceiling not in _modes:
                raise Failure("connectivity.policy_ceiling", f"unknown ceiling {_ceiling!r}")
            if _mode == "hybrid" and _ceiling != "hybrid":
                raise Failure("connectivity.mode", "hybrid exceeds policy ceiling")
            _nc = conn.get("not_claimed")
            if not isinstance(_nc, list) or not all(isinstance(x, str) for x in _nc):
                raise Failure("connectivity.not_claimed", "expected a list of strings")
            passed.append("connectivity")

        # Insurance decision projection — optional additive check. Historical
        # receipts and the frozen 16-check kit carry no field and verify as before.
        ins = cdo.get("insurance")
        if ins:
            if ins.get("schema_version") != "insurance.v1":
                raise Failure("insurance.schema_version", "expected insurance.v1")
            _dtype = ins.get("decision_type")
            if _dtype is not None and _dtype not in {"underwriting", "claims", "renewal", "prior_authorization"}:
                raise Failure("insurance.decision_type", f"unknown decision type {_dtype!r}")
            _nc = ins.get("not_claimed")
            if not isinstance(_nc, list) or not all(isinstance(x, str) for x in _nc):
                raise Failure("insurance.not_claimed", "expected a list of strings")
            passed.append("insurance")

        # Decision links — optional additive check (ADR 0072). The block
        # carries the pack's declared relation set and the target hashes.
        # Target existence is a bundle-level check, not a per-record one.
        _links_block = cdo.get("decision_links")
        if requirements["decision_links_required"] and not _links_block:
            raise Failure(
                "decision_links.required",
                "this pack requires signed decision links; none are present",
            )
        if _links_block:
            if not isinstance(_links_block, dict):
                raise Failure("decision_links", "expected an object")
            if _links_block.get("schema_version") != "decision_links.v1":
                raise Failure("decision_links.schema_version", "expected decision_links.v1")
            _relations = _links_block.get("relations")
            if not isinstance(_relations, list) or not _relations:
                raise Failure("decision_links.relations", "expected a non-empty list")
            for _rel in _relations:
                if not isinstance(_rel, str) or not _rel:
                    raise Failure("decision_links.relations", "expected relation strings")
            try:
                _max_links = int(_links_block.get("max_links") or 10)
            except (TypeError, ValueError):
                raise Failure("decision_links.max_links", "expected an integer")
            if _max_links < 1 or _max_links > 50:
                raise Failure("decision_links.max_links", "must be between 1 and 50")
            _links = _links_block.get("links")
            if not isinstance(_links, list):
                raise Failure("decision_links.links", "expected a list")
            if len(_links) > _max_links:
                raise Failure("decision_links.links", "more links than max_links")
            _seen_targets: set[str] = set()
            for _link in _links:
                if not isinstance(_link, dict):
                    raise Failure("decision_links.links", "expected link objects")
                _target = _link.get("target_cdo_hash")
                if (
                    not isinstance(_target, str)
                    or len(_target) != 64
                    or any(c not in "0123456789abcdef" for c in _target.lower())
                ):
                    raise Failure("decision_links.target", "expected a sha256 hex digest")
                if _target in _seen_targets:
                    raise Failure("decision_links.target", "duplicate target")
                _seen_targets.add(_target)
                if _link.get("relation") not in _relations:
                    raise Failure("decision_links.relation", "relation is not declared")
            passed.append("decision_links")

        # Attribution — optional additive check. It records which packs
        # participated, the case’s authorized pack set at signing, and the
        # authority/mandate behind the actor. Legacy records carry no block.
        _attr = cdo.get("attribution")
        if requirements["attribution_required"] and not _attr:
            raise Failure(
                "attribution.required",
                "this pack requires signed attribution; none is present",
            )
        if _attr:
            if _attr.get("schema_version") != "attribution.v1":
                raise Failure("attribution.schema_version", "expected attribution.v1")
            _packs = _attr.get("packs")
            if not isinstance(_packs, list) or not _packs:
                raise Failure("attribution.packs", "expected a non-empty pack list")
            for _pack in _packs:
                if not isinstance(_pack, dict) or not isinstance(_pack.get("pack_id"), str):
                    raise Failure("attribution.packs", "each pack needs a pack_id")
            _case_auth = _attr.get("case_authorization") or {}
            _mismatch = _attr.get("mismatch") or {}
            if _mismatch.get("detected") and _case_auth.get("complete"):
                raise Failure(
                    "attribution.mismatch",
                    "decision packs are outside the case's authorized set: "
                    + ", ".join(_mismatch.get("unauthorized_packs") or []),
                )
            _auth = _attr.get("authority") or {}
            if requirements["mandate_required"] and _auth.get("status") != "recorded":
                raise Failure(
                    "attribution.mandate",
                    "this pack requires a recorded mandate; none is present",
                )
            if _auth.get("status") == "recorded":
                _mandate = _auth.get("mandate")
                if not isinstance(_mandate, dict):
                    raise Failure("attribution.mandate", "recorded authority has no mandate envelope")
                _payload = _mandate.get("payload") or {}
                if canonical_hash(_payload) != _mandate.get("payload_hash"):
                    raise Failure("attribution.mandate", "mandate payload hash does not match")
                if canonical_hash(_mandate) != _auth.get("mandate_hash"):
                    raise Failure("attribution.mandate", "bound mandate hash does not match")
                _sig = _mandate.get("signature") or ""
                _pub_b64 = _mandate.get("signer_public_key") or ""
                if not _sig.startswith("ed25519:") or not _pub_b64:
                    raise Failure("attribution.mandate", "missing mandate signature or public key")
                try:
                    _pub = Ed25519PublicKey.from_public_bytes(_b64(_pub_b64))
                    _pub.verify(
                        _b64(_sig.split("ed25519:", 1)[1]),
                        bytes.fromhex(_mandate["payload_hash"]),
                    )
                except InvalidSignature:
                    raise Failure("attribution.mandate", "the mandate signature does not verify")
                except Exception as e:
                    raise Failure("attribution.mandate", str(e))
            passed.append("attribution")

        # Completeness attestation — optional additive check. The shipped
        # kit and historical receipts carry no attestation and verify as before.
        _att = ks.get("completeness_attestation")
        if _att:
            _universe = ks.get("declared_universe") or {}
            if not _universe:
                raise Failure(
                    "completeness_attestation",
                    "attestation present but declared universe is missing",
                )
            if canonical_hash(_universe) != _att.get("declared_universe_hash"):
                raise Failure(
                    "completeness_attestation",
                    "declared universe changed after attestation",
                )
            _actual = sorted({
                str((e.get("metadata") or {}).get("ref_id") or e.get("source") or "")
                for e in _entries
                if isinstance(e, dict)
                and e.get("kind") in (
                    "case_document", "policy", "clinical_record",
                    "guideline", "precedent", "context",
                )
            } - {""})
            if _att.get("sequence") != _actual:
                raise Failure(
                    "completeness_attestation",
                    "attested sequence does not match the sealed entries",
                )
            _expected = {str(x) for x in (_universe.get("expected_refs") or [])}
            _missing = _expected - set(_actual)
            if _missing:
                raise Failure(
                    "completeness_attestation",
                    "missing evidence: " + ", ".join(sorted(_missing)[:5]),
                )
            if not _att.get("terminal_marker"):
                raise Failure(
                    "completeness_attestation", "no terminal marker",
                )
            passed.append("completeness_attestation")

        # 2a-ii. Local evidence (L1) — verify the Merkle inclusion chain and
        # companion signature carried in knowledge entries. No file needed.
        _local_seen = 0
        _ocr_seen = 0
        for _e in _entries:
            if not isinstance(_e, dict):
                continue
            _le = ((_e.get("metadata") or {}).get("local_evidence") or {})
            if not _le:
                continue
            _local_seen += 1
            if _le.get("schema_version") != "pv-local-evidence.v1":
                raise Failure("Local evidence", "unsupported local evidence schema")
            _hashes = _le.get("chunk_hashes") or []
            # The entry's top-level content_hash must be the L1 range hash.
            # (The content→hash binding itself is checked above by
            # knowledge_state.entry.content_hash.)
            if (_e.get("content_hash") or "") != _le.get("range_hash"):
                raise Failure("Local evidence", "entry content hash does not match the L1 range hash")
            if _merkle_root(_hashes) != _le.get("canonical_root"):
                raise Failure("Local evidence", "canonical root mismatch")
            _idx = _le.get("chunk_index")
            if _idx is None:
                _idx = 0
            if not isinstance(_idx, int) or _idx < 0 or _idx >= len(_hashes):
                raise Failure("Local evidence", "chunk_index is out of range")
            if not _verify_inclusion(
                _hashes[_idx],
                _le.get("inclusion_proof") or [], _le.get("canonical_root") or "",
            ):
                raise Failure("Local evidence", "Merkle inclusion proof failed")
            if not str(_le.get("signature") or "").startswith("ed25519:"):
                raise Failure("Local evidence", "missing companion signature")
            if _le.get("proof_class") == "ocr":
                _ocr_seen += 1
                # OCR is a distinct, engine-dependent proof class. The
                # verifier must not present it as byte-derivable.
                if _le.get("deterministic") is not False:
                    raise Failure("OCR evidence", "OCR proof must declare deterministic=false")
                if not _le.get("engine_binary_hash") or \
                        _le.get("language_data_hash") in (None, "", "not-pinned"):
                    raise Failure("OCR evidence", "OCR engine or weights are not pinned")
        if _local_seen:
            passed.append(f"Local evidence ({_local_seen} L1 proof(s))")
        if _ocr_seen:
            passed.append(
                f"OCR evidence ({_ocr_seen} proof(s), engine/weights pinned; "
                "non-deterministic — not byte-derivable)"
            )

        # 2b. Provenance completeness — every entry's availability is
        # one of the five declared values, and the counts are
        # internally consistent. The universe itself is whatever the
        # CDO declares; the check is completeness against that
        # declaration, not against an external ideal.
        # The five-state availability vocabulary. Kept in one module-level
        # set so the browser verifier and the parity test can compare it.
        _AVAIL = AVAIL
        for _e in _entries:
            _a = _e.get("availability")
            if _a not in _AVAIL:
                raise Failure(
                    "Provenance completeness",
                    f"entry {str(_e.get('kind', ''))[:32]}… carries "
                    f"unknown availability {_a!r}",
                )
        _u = ks.get("declared_universe")
        if _u:
            _avail_n = int(_u.get("available_count", 0))
            _ret_n = int(_u.get("retrieved_count", 0))
            if _ret_n > _avail_n:
                raise Failure(
                    "Provenance completeness",
                    f"retrieved_count {_ret_n} > available_count {_avail_n}",
                )
        passed.append("Provenance completeness")

    # 2c. Consent reference. Inlined (the verifier is offline and
    # standalone; it cannot import from tools/). Must stay in sync
    # with tools/_verify_consent.py:check_consent.
    _consent = cdo.get("consent") or {}
    _ref_kind = _consent.get("ref_kind")
    _status = _consent.get("status_at_decision")
    if _ref_kind == "fhir_consent":
        # Only an active consent can ground a decision. A blacklist of
        # bad values failed open on expired, null, or misspelled statuses.
        if _status != "active":
            raise Failure(
                "Consent",
                f"consent status at decision was {_status!r}",
            )
        if _consent.get("ref_hash"):
            passed.append("Consent reference (unresolved)")
        else:
            passed.append("Consent reference")
    else:
        passed.append("Consent (pack basis)")

    # 3. Signed payload hash
    attestation = receipt.get("attestation") or {}
    if cdo_hash != attestation.get("signed_payload_hash"):
        raise Failure(
            "Attestation signed payload hash",
            f"CDO hash {cdo_hash[:16]}… != signed_payload_hash "
            f"{str(attestation.get('signed_payload_hash'))[:16]}…",
        )
    passed.append("Attestation signed payload hash")

    # 4. Chair signature — dispatch on the declared suite.
    chair = receipt.get("chair") or {}
    pub_b64 = chair.get("public_key_b64")
    sig_b64 = attestation.get("signature_b64")
    _sig_req = cdo.get("signature_requirements") or {}
    _suite_id = str(
        _sig_req.get("suite")
        or chair.get("signature_algorithm")
        or "ed25519"
    ).lower()
    _sig_label = (
        "Ed25519 signature" if _suite_id == "ed25519"
        else f"Signature ({_suite_id})"
    )
    if not pub_b64 or not sig_b64:
        raise Failure(
            _sig_label,
            "missing public_key_b64 or signature_b64",
        )
    _suite = _SIGNATURE_SUITES.get(_suite_id)
    if _suite is None:
        raise Failure("Signature suite", f"unknown signature suite {_suite_id!r}")
    try:
        if _suite["signed_message"] == "cdo_hash":
            pub = Ed25519PublicKey.from_public_bytes(_b64(pub_b64))
            pub.verify(_b64(sig_b64), bytes.fromhex(cdo_hash))
        else:
            from cryptography.hazmat.primitives.asymmetric.mldsa import (
                MLDSA65PublicKey,
            )
            raw_pub = _b64(pub_b64)
            canonical = receipt.get("cdo_payload_canonical")
            if not isinstance(canonical, str) or not canonical:
                canonical = canonical_json(cdo)
            context = (_suite.get("context") or "").encode("utf-8")
            key = MLDSA65PublicKey.from_public_bytes(raw_pub)
            if _suite.get("prehash") is None:
                key.verify(
                    _b64(sig_b64), canonical.encode("utf-8"), context=context
                )
            else:
                mu = _hash_ml_dsa_mu(
                    raw_pub, canonical.encode("utf-8"), context
                )
                key.verify_mu(_b64(sig_b64), mu)
    except InvalidSignature:
        raise Failure(
            _sig_label,
            "signature does not verify against the provided public key",
        )
    except Failure:
        raise
    except Exception as e:
        raise Failure(_sig_label, str(e))
    passed.append(_sig_label)

    verify_pq_co_signature(receipt, passed, skipped)
    verify_archive_countersignature(receipt, passed, skipped)

    # 4b. Optional signer anchor: key -> owner/institution binding.
    _anchor_info = verify_signer_anchor(receipt, anchor, passed, skipped)
    if anchor_info_out is not None:
        anchor_info_out.clear()
        anchor_info_out.update(_anchor_info)

    # 4a. Audio manifest (ADR 0032 §8). When the system receipt binds an
    # audio manifest hash, the exported artifact must hash to it. This
    # proves the room's audio capture was part of the signed record.
    audio_claim = (receipt.get("system_receipt") or {}).get("body", {}).get(
        "extensions", {}
    ).get("audio_manifest_hash")
    audio_manifest = receipt.get("audio_manifest") or {}
    if not audio_claim:
        skipped.append("Audio manifest (none bound at signing)")
    elif not audio_manifest:
        raise Failure("Audio manifest", "the receipt binds audio but no manifest was supplied")
    else:
        if canonical_hash(audio_manifest.get("payload") or {}) != audio_manifest.get("content_hash"):
            raise Failure("Audio manifest", "manifest payload does not hash to its content_hash")
        if audio_manifest.get("content_hash") != audio_claim:
            raise Failure("Audio manifest", "manifest hash does not match the signed receipt binding")
        _captures = (audio_manifest.get("payload") or {}).get("captures") or []
        if not isinstance(_captures, list):
            raise Failure("Audio manifest", "captures is not a list")
        segments = []
        for cap in _captures:
            if not isinstance(cap, dict) or not isinstance(
                cap.get("segments") or [], list,
            ):
                raise Failure(
                    "Audio manifest",
                    "a capture is missing its segments list",
                )
            segments.extend(cap.get("segments") or [])
        for segment in segments:
            if not segment.get("audio_hash") or len(str(segment["audio_hash"])) != 64:
                raise Failure("Audio manifest", "a segment is missing its sha256 audio_hash")
            if segment.get("attribution_provenance") not in {"client", "diarized", "unknown"}:
                raise Failure("Audio manifest", "a segment has invalid attribution provenance")
        passed.append("Audio manifest")

    verify_system_bindings(receipt, cdo_hash, passed, skipped)
    verify_legal_floors(cdo, receipt, passed, skipped)
    verify_execution_evidence(cdo, passed, skipped)

    # 5. Transcript hash
    transcript = receipt.get("transcript") or {}
    if not transcript and requirements["transcript_required"]:
        raise Failure(
            "Transcript hash",
            "the pack requires a transcript but the receipt carries none",
        )
    if not transcript:
        skipped.append("Transcript hash (absent; not required by pack)")
        skipped.append("Transcript binding (absent; not required by pack)")
    else:
        t_hash = canonical_hash(transcript.get("payload") or {})
        if t_hash != transcript.get("content_hash"):
            raise Failure(
                "Transcript hash",
                "recomputed transcript hash does not match the receipt",
            )
        passed.append("Transcript hash")

        # 6. Transcript binding
        cdo_delib = cdo.get("human_deliberation") or {}
        if cdo_delib.get("transcript_hash") and cdo_delib["transcript_hash"] != t_hash:
            raise Failure(
                "Transcript binding",
                "transcript hash does not match the CDO's deliberation binding",
            )
        passed.append("Transcript binding")

    # 6b. Pre-AI commitment — Events 2 and 3. Inlined (the verifier
    # is offline and standalone). Must stay in sync with
    # tools/_verify_pre_ai.py:check_pre_ai_commitment.
    _ai_rec = cdo.get("ai_recommendation") or {}
    _ai_present = bool(_ai_rec)
    _policies_present = bool(_ai_rec.get("policies"))
    # Requirements describe an AI-assisted decision. A seed-only CDR
    # with no AI participation has no policies or pre-AI plan to check;
    # that is a named skip, not a failure.
    if (
        requirements["ai_policies_required"]
        and _ai_present
        and not _policies_present
    ):
        raise Failure(
            "AI policies",
            "the pack requires AI policies but the AI recommendation records none",
        )
    if _policies_present or (
        requirements["pre_ai_plan_required"] and _ai_present
    ):
        _pac = cdo.get("pre_ai_commitment")
        _pai = cdo.get("pre_ai_assessment")
        if not _pac or not _pai:
            raise Failure(
                "Pre-AI commitment",
                "the CDO carries AI policies but no pre-AI commitment — "
                "the disclosure gate did not fire",
            )
        _canonical_plan_str = json.dumps(
            {"plan_text": _pai.get("plan_text"),
             "plan_structured": _pai.get("plan_structured") or {}},
            sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        )
        _expected_hash = hashlib.sha256(
            _canonical_plan_str.encode("utf-8")
        ).hexdigest()
        if _pac.get("plan_hash") != _expected_hash:
            raise Failure(
                "Pre-AI commitment",
                f"plan_hash {str(_pac.get('plan_hash', ''))[:16]}… != "
                f"recomputed {_expected_hash[:16]}…",
            )
        _committed = _pac.get("committed_at")
        _captured = (cdo.get("knowledge_state") or {}).get("captured_at")
        if _committed and _captured and _committed >= _captured:
            raise Failure(
                "Pre-AI commitment",
                f"committed_at {_committed} does not precede "
                f"knowledge_state.captured_at {_captured}",
            )
        passed.append("Pre-AI commitment")
    else:
        skipped.append(
            "Pre-AI commitment (no AI policies; not required by pack)"
            if not requirements["pre_ai_plan_required"]
            else "Pre-AI commitment (no AI participation; requirement not applicable)"
        )

    # 7. Record hash
    record = receipt.get("record") or {}
    if record:
        record_canonical_str = record.get("payload_canonical")
        if isinstance(record_canonical_str, str):
            import hashlib as _hl
            r_hash = _hl.sha256(record_canonical_str.encode("utf-8")).hexdigest()
        else:
            # Fallback for legacy CDRs produced before the
            # payload_canonical field existed. Re-canonicalization may
            # drift on whole-number floats; those CDRs fail as
            # expected and no retrofit is attempted.
            r_hash = canonical_hash(record.get("payload") or {})
        if r_hash != record.get("content_hash"):
            raise Failure(
                "Record hash",
                "recomputed record hash does not match the receipt",
            )
        # Cross-check: if payload_canonical is present, it must describe
        # the same object as payload. Otherwise a consumer reading
        # record.payload sees different bytes than the verifier hashed.
        # This closes the F3 tamper gap: mutating payload while leaving
        # payload_canonical intact was previously undetected.
        if isinstance(record_canonical_str, str):
            try:
                payload_from_canon = json.loads(record_canonical_str)
            except Exception:
                raise Failure("Record hash", "payload_canonical is not valid JSON")
            if payload_from_canon != record.get("payload"):
                raise Failure("Record hash", "record.payload does not match record.payload_canonical")
        passed.append("Record hash")

    # 7b. Record binding: the record payload is a signed projection of the
    # CDO; if it is present it must describe the same object.
    _record_payload = (receipt.get("record") or {}).get("payload")
    if _record_payload is not None:
        if canonical_hash(_record_payload) != canonical_hash(cdo):
            raise Failure(
                "Record binding",
                "record.payload does not match cdo_payload",
            )
        passed.append("Record binding")

    # 8. Version chain
    vc = receipt.get("version_chain") or cdo.get("version_chain") or {}
    version = vc.get("version")
    prior = vc.get("prior_cdo_hash")
    if version == 1 and prior is not None:
        raise Failure(
            "Version chain",
            "version 1 must have prior_cdo_hash == null",
        )
    if version and version > 1 and not prior:
        raise Failure(
            "Version chain",
            f"version {version} must have a prior_cdo_hash",
        )
    passed.append("Version chain")

    # 9b. Attestation timestamp present and >= decided_at
    # Per ADR 0029: the CDR's attestation block carries the
    # authoritative signing time (the CDO's own attestation.attested_at
    # is null for cdo.v1). This check ensures the timestamp is
    # present and not before the decision was made.
    attested_at = (receipt.get("attestation") or {}).get("attested_at")
    if not attested_at:
        raise Failure(
            "Attestation timestamp",
            "attestation.attested_at is missing from the CDR",
        )
    decided_at = ((receipt.get("cdo_payload") or {})
                  .get("human_decision") or {}).get("decided_at")
    attested_dt = _parse_iso(attested_at)
    if attested_dt is None:
        raise Failure(
            "Attestation timestamp",
            "attestation.attested_at is not a valid ISO timestamp",
        )
    if decided_at:
        decided_dt = _parse_iso(decided_at)
        if decided_dt is None:
            raise Failure(
                "Attestation timestamp",
                "human_decision.decided_at is not a valid ISO timestamp",
            )
        if attested_dt < decided_dt:
            raise Failure(
                "Attestation timestamp",
                f"attested_at {attested_at[:19]} is before decided_at {decided_at[:19]}",
            )
    passed.append("Attestation timestamp")

    # 9. AI provenance graph (optional, present from Chapter 4.7)
    provenance = cdo.get("ai_provenance") or {}
    if provenance:
        nodes = provenance.get("nodes") or []
        # Sanity: every node has a node_id and a kind.
        for n in nodes:
            if not n.get("node_id") or not n.get("kind"):
                raise Failure(
                    "AI provenance graph",
                    f"node missing node_id or kind: {n}",
                )
            # A claimed hash must be a real SHA-256, not a placeholder.
            # Absence is an adequacy finding, not an integrity failure.
            for field in ("system_prompt_hash", "prompt_hash"):
                value = n.get(field)
                if value and not _is_sha256_hex(value):
                    raise Failure(
                        "AI provenance graph",
                        f"node {n.get('node_id')} {field} is not a "
                        "64-hex SHA-256",
                    )
            # Temporal ordering: commitment < knowledge capture <=
            # generation <= chair attestation. Only checked when the
            # node carries a timestamp; older nodes have none.
            generated_at = n.get("generated_at")
            if generated_at:
                generated_dt = _parse_iso(generated_at)
                if generated_dt is None:
                    raise Failure(
                        "AI provenance graph",
                        f"node {n.get('node_id')} generated_at is not ISO 8601: "
                        f"{generated_at!r}",
                    )
                commitment_dt = _parse_iso(
                    (cdo.get("pre_ai_commitment") or {}).get("committed_at")
                )
                captured_dt = _parse_iso(
                    (cdo.get("knowledge_state") or {}).get("captured_at")
                )
                attested_dt = _parse_iso(
                    (receipt.get("attestation") or {}).get("attested_at")
                )
                for label, other in (
                    ("pre_ai_commitment.committed_at", commitment_dt),
                    ("knowledge_state.captured_at", captured_dt),
                ):
                    if other is not None and generated_dt < other:
                        raise Failure(
                            "AI provenance graph",
                            f"node {n.get('node_id')} generated_at "
                            f"{generated_at} is before {label}",
                        )
                if attested_dt is not None and generated_dt > attested_dt:
                    raise Failure(
                        "AI provenance graph",
                        f"node {n.get('node_id')} generated_at "
                        f"{generated_at} is after attestation",
                    )

        # Direct pack hash, when the writer recorded it. A malformed or
        # contradictory hash is an integrity failure; absence is reported
        # by the adequacy review as a transitive-only linkage.
        meta = cdo.get("metadata") or {}
        ai_rec = cdo.get("ai_recommendation") or {}
        pack_hashes = [
            value for value in (
                meta.get("pack_hash"), ai_rec.get("pack_hash"),
            ) if value
        ]
        for value in pack_hashes:
            if not _is_sha256_hex(value):
                raise Failure(
                    "AI provenance graph",
                    f"pack_hash {str(value)[:16]}… is not a 64-hex SHA-256",
                )
        if len({str(value) for value in pack_hashes}) > 1:
            raise Failure(
                "AI provenance graph",
                "metadata.pack_hash and ai_recommendation.pack_hash disagree",
            )
        passed.append("AI provenance graph")

    return passed


# ─────────────────────────────────────────────────────────────
# Adequacy & completeness review — ADVISORY, not part of the 16
# integrity checks. Must stay in lockstep with the JS functions
# auditAdequacy / auditCompleteness in verify_cdr_browser.js.
# ─────────────────────────────────────────────────────────────

THERAPY_CLASSES = {
    "targeted": ["targeted therapy", "targeted", "tki", "osimertinib", "egfr"],
    "cytotoxic": ["carboplatin", "cisplatin", "pemetrexed", "chemotherapy", "cytotoxic"],
    "immunotherapy": ["immunotherapy", "pd-l1", "pembrolizumab", "checkpoint"],
}


def _therapy_classes(text: Any) -> list[str]:
    lowered = str(text if text is not None else "").lower()
    return [name for name, tokens in THERAPY_CLASSES.items()
            if any(token in lowered for token in tokens)]


def _matched_therapy_tokens(text: Any) -> list[str]:
    lowered = str(text if text is not None else "").lower()
    out: list[str] = []
    for tokens in THERAPY_CLASSES.values():
        for token in tokens:
            if token in lowered and token not in out:
                out.append(token)
    return out


def audit_adequacy(receipt: dict) -> dict:
    """Deterministic review prompts about the sealed claim's adequacy."""
    cdo = receipt.get("cdo_payload") or {}
    findings: list[dict] = []

    def add(fid: str, message: str) -> None:
        findings.append({"id": fid, "message": message})

    commitment = cdo.get("pre_ai_commitment") or {}
    meta = commitment.get("metadata") or {}
    structured = meta.get("plan_structured")
    if (isinstance(structured, dict) and not structured and meta.get("plan_hash")):
        add("empty_structured_plan",
            "Pre-AI commitment has a plan hash but an empty structured plan; "
            "the committed plan cannot be inspected offline.")

    content = (cdo.get("human_decision") or {}).get("content") or {}
    adopted = content.get("adopted_items") or []
    if not isinstance(adopted, list):
        adopted = []
    details = content.get("decision_details") or {}
    regimen = details.get("regimen") or {}
    order_text = " ".join(str(x) for x in [
        regimen.get("name"), regimen.get("intent"), content.get("recommendation"),
        (details.get("structured_order") or {}).get("fhir_code"),
    ] if x is not None and x != "")

    for item in adopted:
        text = item.get("text") or ""
        a = _therapy_classes(text)
        o = _therapy_classes(order_text)
        if a and o and all(c not in o for c in a):
            add("adopted_item_order_conflict",
                f'Adopted item "{text}" signals {", ".join(a)} but the operative '
                f'order names {", ".join(o)} '
                f'[{", ".join(_matched_therapy_tokens(order_text))}] '
                f'— lexical contradiction for human review.')
            break

    rec = cdo.get("ai_recommendation") or {}
    cites = any(x.get("ai_proposal_seq") is not None for x in adopted)
    if cites and rec.get("content") in (None, ""):
        add("null_ai_content_with_adopted_citation",
            "Adopted items cite AI proposal sequences, but the sealed AI "
            "recommendation content is null; the cited proposal cannot be "
            "inspected offline.")

    if adopted and all(not x.get("evidence_citations") for x in adopted):
        add("no_evidence_citations",
            "Adopted items carry no evidence citations in the sealed record.")

    # Prompt and pack identity gaps. These are advisory: an older CDR
    # can verify while the review still names what it cannot check.
    provenance = cdo.get("ai_provenance") or {}
    for node in provenance.get("nodes") or []:
        if not isinstance(node, dict) or node.get("kind") != "generative_model":
            continue
        node_id = node.get("node_id") or "(unnamed)"
        missing = [
            field for field in ("system_prompt_hash", "prompt_hash")
            if not node.get(field)
        ]
        if missing:
            add(
                "prompt_hashes_not_recorded",
                f"Generative node {node_id} does not record "
                f"{', '.join(missing)}; the exact prompt bytes cannot be "
                "checked offline.",
            )
        if not node.get("generated_at"):
            add(
                "ai_provenance_timestamp_absent",
                f"Generative node {node_id} carries no generated_at; the "
                "verifier cannot order generation against the pre-AI "
                "commitment or the chair's attestation.",
            )

    metadata = cdo.get("metadata") or {}
    ai_recommendation = cdo.get("ai_recommendation") or {}
    if not (
        metadata.get("pack_hash")
        or ai_recommendation.get("pack_hash")
    ):
        add(
            "pack_hash_transitive",
            "The CDO does not carry pack_hash directly; it is reachable "
            "only through ai_bom_ref, which is not embedded in the CDR.",
        )

    return {"findings": findings, "reviewed": 4}


def audit_completeness(receipt: dict) -> dict:
    """Deterministic review prompts about omission / terminal evidence."""
    cdo = receipt.get("cdo_payload") or {}
    findings: list[dict] = []

    def add(fid: str, message: str) -> None:
        findings.append({"id": fid, "message": message})

    payload = ((receipt.get("transcript") or {}).get("payload") or {})
    segments = payload.get("segments") or []
    if not isinstance(segments, list):
        segments = []
    seqs = sorted(s["seq"] for s in segments
                  if isinstance(s, dict) and isinstance(s.get("seq"), int))
    if len(seqs) > 1:
        gaps = [f"{seqs[i - 1]} -> {seqs[i]}" for i in range(1, len(seqs))
                if seqs[i] != seqs[i - 1] + 1]
        if gaps:
            add("transcript_sequence_gap",
                "Transcript excerpt has a sequence gap: " + ", ".join(gaps))

    has_terminal = any(
        s.get("role") in ("chair", "system") or s.get("event_type") or s.get("decision")
        for s in segments if isinstance(s, dict)
    ) or bool(receipt.get("outcome_receipt"))
    if not has_terminal:
        add("no_terminal_marker",
            "No terminal marker in the sealed transcript excerpt; absence of "
            "later records cannot be excluded from this document alone.")

    _ks = cdo.get("knowledge_state") or {}
    if not _ks.get("declared_universe"):
        add("no_declared_universe",
            "No declared universe of expected actions; completeness cannot be asserted.")
    elif not _ks.get("completeness_attestation"):
        add("no_completeness_attestation",
            "Declared universe present but no completeness attestation is bound to it.")

    return {"findings": findings, "reviewed": 3}


def main():
    path = None
    anchor = None
    anchor_sha256 = None
    require_anchor = None
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--anchor":
            if i + 1 >= len(args):
                print("ERROR: --anchor requires a path", file=sys.stderr)
                sys.exit(2)
            try:
                with open(args[i + 1]) as f:
                    anchor = json.load(f)
            except (OSError, json.JSONDecodeError) as e:
                print(f"ERROR: could not load anchor document: {e}", file=sys.stderr)
                sys.exit(2)
            i += 2
        elif arg == "--anchor-sha256":
            if i + 1 >= len(args):
                print("ERROR: --anchor-sha256 requires a hex digest", file=sys.stderr)
                sys.exit(2)
            anchor_sha256 = args[i + 1].strip().lower()
            i += 2
        elif arg == "--require-anchor":
            require_anchor = True
            i += 1
        elif arg.startswith("-"):
            print(f"ERROR: unknown option: {arg}", file=sys.stderr)
            sys.exit(2)
        elif path is None:
            path = arg
            i += 1
        else:
            print(f"ERROR: unexpected argument: {arg}", file=sys.stderr)
            sys.exit(2)
    if path is None:
        print(
            "Usage: python verify_cdr.py receipt.json "
            "[--anchor anchor.json [--anchor-sha256 HEX]] [--require-anchor]",
            file=sys.stderr,
        )
        sys.exit(2)
    if anchor_sha256:
        if anchor is None:
            print("ERROR: --anchor-sha256 requires --anchor", file=sys.stderr)
            sys.exit(2)
        # Pin the anchor's trust content, not its volatile issued_at. This is
        # the offline analogue of pinning the well-known URL's TLS certificate.
        content = {
            "schema_version": anchor.get("schema_version"),
            "keys": anchor.get("keys"),
        }
        actual = hashlib.sha256(
            canonical_json(content).encode("utf-8")
        ).hexdigest()
        if actual != anchor_sha256:
            print(
                "ERROR: anchor does not match the pinned --anchor-sha256",
                file=sys.stderr,
            )
            sys.exit(2)

    try:
        with open(path) as f:
            receipt = json.load(f)
    except FileNotFoundError:
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        sys.exit(2)
    except json.JSONDecodeError as e:
        print(f"ERROR: invalid JSON: {e}", file=sys.stderr)
        sys.exit(2)

    cdo = receipt.get("cdo_payload") or {}
    case = receipt.get("case") or {}
    chair = receipt.get("chair") or {}

    print("DECISION RECEIPT")
    print(f"  case:       {case.get('case_id') or cdo.get('case_identity', {}).get('case_id') or '(unknown)'}")
    print(f"  chair:      {chair.get('actor_id') or '(unknown)'} (Ed25519)")
    print(f"  issued:     {receipt.get('issued_at') or '(unknown)'}")
    print()

    skipped: list[str] = []
    anchor_info: dict[str, Any] = {}
    try:
        passed = verify(
            receipt,
            skipped_out=skipped,
            anchor=anchor,
            require_anchor=require_anchor,
            anchor_info_out=anchor_info,
        )
    except Failure as f:
        # Print the checks that passed before the failure
        print(f"  ✗ {f.check} — {f.reason}")
        print()
        print("DECISION INTEGRITY: INVALID")
        print(f"  Failed at: {f.check}")
        print(f"  Reason: {f.reason}")
        sys.exit(1)

    for check in passed:
        print(f"  ✓ {check}")
    if skipped:
        print()
        print("CHECKS NOT RUN (optional — absent and not required by the pack)")
        for check in skipped:
            print(f"  – {check}")

    # Print the AI provenance node list (from Chapter 4.7).
    provenance = cdo.get("ai_provenance") or {}
    nodes = provenance.get("nodes") or []
    if nodes:
        print()
        print("AI PARTICIPANTS")
        for n in nodes:
            kind = n.get("kind", "?")
            model = n.get("model", "?")
            provider = n.get("provider", "?")
            version = n.get("model_version", "")
            model_class = n.get("model_class")
            label = f"{kind}"
            if model_class:
                label += f" ({model_class})"
            print(f"  · {label}: {model} v{version} via {provider}")

    if anchor_info.get("status") == "verified":
        print()
        print("SIGNER ANCHOR")
        print(f"  owner:        {anchor_info.get('owner')}")
        print(f"  institution:  {anchor_info.get('institution')}")
        print(
            f"  key status:   {anchor_info.get('key_status')} "
            f"(revoked_at={anchor_info.get('revoked_at') or 'none'})"
        )
        print(
            f"  signed at:    {anchor_info.get('signed_at')} "
            f"(trusted={anchor_info.get('signed_at_trusted')})"
        )
        print(f"  freshness:    {anchor_info.get('freshness')}")

    print()
    if "Signer anchor" in passed:
        print("IDENTITY: CHAIR ANCHORED")
    else:
        print(
            "IDENTITY: UNPROVEN — supply --anchor to prove chair attribution"
        )
    print("DECISION INTEGRITY: VALID (bytes + signature only)")
    _assurance = assurance_summary(receipt, passed)
    print(f"ASSURANCE: {_assurance['assurance_level']}")
    print(f"POLICY: {_assurance['policy_version']}")

    for label, audit in (
        ("ADEQUACY REVIEW (advisory — not part of integrity)", audit_adequacy(receipt)),
        ("COMPLETENESS REVIEW (advisory — not part of integrity)", audit_completeness(receipt)),
    ):
        print()
        print(label)
        if not audit["findings"]:
            print("  no findings")
        for f in audit["findings"]:
            print(f"  · [{f['id']}] {f['message']}")
    sys.exit(0)


if __name__ == "__main__":
    main()
