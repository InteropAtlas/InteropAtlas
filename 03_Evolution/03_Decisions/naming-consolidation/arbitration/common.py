"""Shared deterministic helpers for the arbitration / atomic-publish harness.

Protocol-level, single-filesystem demo only. No network, no external failure
domain. Hashing is the only source of nondeterminism control: everything is
derived from explicit inputs so runs are reproducible.
"""

import hashlib
import json
import os
import sys

# Make this module importable whether run from repo root or from this dir.
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)


def sha256_hex(s: str) -> str:
    if isinstance(s, str):
        s = s.encode("utf-8")
    return hashlib.sha256(s).hexdigest()


def short(h: str, n: int = 12) -> str:
    return h[:n]


def claim_version_id(claim_id: str, canonical_projection: str,
                     nl_text_sha256: str, proposal_id: str) -> str:
    """§4.1: sha256(claim_id + canonical_projection + statement_nl.text_sha256 + proposal_id)."""
    return sha256_hex(claim_id + canonical_projection + nl_text_sha256 + proposal_id)


def load_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: str, obj) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
