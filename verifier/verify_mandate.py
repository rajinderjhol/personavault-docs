#!/usr/bin/env python3
"""Independent offline verifier for signed agent mandates.

Does not import PersonaVault. Depends only on `cryptography` and the standard
library. A third party can check a mandate envelope without an account, a
database, or network access.

Usage:
    python verify_mandate.py mandate.json

The verifier checks: envelope schema, canonical payload hash, Ed25519
signature, validity window and a caller-supplied revocation flag. It does
not establish trust in the embedded public key — obtain that out-of-band,
as with a VAP root key.
"""
import base64
import hashlib
import json
import sys
from datetime import datetime, timezone
from typing import Any, Optional

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
except ImportError:
    print("ERROR: the 'cryptography' package is required.", file=sys.stderr)
    print("       pip install cryptography", file=sys.stderr)
    sys.exit(2)

ENVELOPE_SCHEMA = "agent-mandate.v1"
MANDATE_SCHEMA = "mandate.v1"
PREFIX = "ed25519:"


def canonical_hash(data: Any) -> str:
    serialized = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def _parse(value: Any):
    if not value:
        return None
    if isinstance(value, datetime):
        return value
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def verify(envelope: dict, revoked: bool = False, at: Optional[datetime] = None) -> dict:
    checks = {
        "envelope_schema": False,
        "payload_hash": False,
        "signature": False,
        "active": False,
        "not_expired": True,
        "not_revoked": not revoked,
    }
    errors = []

    if not isinstance(envelope, dict):
        return {"valid": False, "verdict": "INVALID", "errors": ["not an object"]}

    checks["envelope_schema"] = envelope.get("schema_version") == ENVELOPE_SCHEMA
    if not checks["envelope_schema"]:
        errors.append("unsupported envelope schema")

    payload = envelope.get("payload") or {}
    if not isinstance(payload, dict) or payload.get("schema_version") != MANDATE_SCHEMA:
        errors.append("unsupported mandate schema")
        payload = {}

    checks["payload_hash"] = (
        isinstance(payload, dict)
        and envelope.get("payload_hash") == canonical_hash(payload)
    )
    if not checks["payload_hash"]:
        errors.append("payload hash mismatch")

    sig = envelope.get("signature") or ""
    if not isinstance(sig, str) or not sig.startswith(PREFIX):
        errors.append("missing Ed25519 signature")
    else:
        try:
            pub = base64.b64decode(envelope.get("signer_public_key") or "", validate=True)
            signature = base64.b64decode(sig[len(PREFIX):], validate=True)
            digest = bytes.fromhex(envelope.get("payload_hash") or "")
            if len(digest) != 32:
                raise ValueError("payload_hash must be a 32-byte digest")
            Ed25519PublicKey.from_public_bytes(pub).verify(signature, digest)
            checks["signature"] = True
        except Exception as e:
            errors.append(f"signature verification failed: {e}")

    # Check the mandate's validity at the signing time, not "now": a sealed
    # historical record must verify even after the mandate has expired.
    now = at or datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    start = _parse(payload.get("valid_from"))
    end = _parse(payload.get("valid_until"))
    checks["active"] = start is None or start <= now
    checks["not_expired"] = end is None or end >= now
    if not checks["active"]:
        errors.append("mandate not yet active")
    if not checks["not_expired"]:
        errors.append("mandate expired")
    if not checks["not_revoked"]:
        errors.append("mandate revoked")

    valid = all(checks.values())
    return {
        "valid": valid,
        "verdict": "VALID" if valid else "INVALID",
        "mandate_id": payload.get("mandate_id"),
        "principal_id": payload.get("principal_id"),
        "capability": payload.get("capability"),
        "purpose": payload.get("purpose"),
        "key_id": envelope.get("key_id"),
        "checks": checks,
        "errors": errors,
    }


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: python verify_mandate.py mandate.json", file=sys.stderr)
        return 2
    try:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            envelope = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: cannot read mandate: {e}", file=sys.stderr)
        return 2

    result = verify(envelope)
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
