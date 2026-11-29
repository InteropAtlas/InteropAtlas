"""Fixtures for the cross-round arbitration and atomic-publish harness.

All statements are synthetic and domain-neutral (ENTITY_X / NAMING_RULE_*).
We never assert a real-world fact about the repository; the content only
matters for exercising the protocol (opposite vs. compatible statements).

Compatibility dimensions per §4.1 rule 3:
  statement_canonical, statement_nl bidirectional implication,
  assertion mode, authority, layer, conflict, authorization meaning.

In this demo:
  - `semantic_key` is a faithful proxy for the T07 bidirectional implication
    result between old and new statement (equal key == bidirectionally implied).
  - `assertion_mode / authority / layer / conflict / authorization_meaning`
    are the remaining compatibility dimensions.
"""

# ---------------------------------------------------------------------------
# Scenario A — K10 / M15: opposite statements must go DISPUTED, never overwrite.
# ---------------------------------------------------------------------------
# Existing active version (the "old ledger" V1).
V1 = {
    "claim_id": "CLAIM-M15",
    "canonical_projection": "ENTITY_X IS BOUND TO NAMING_RULE_A",
    "statement_canonical": "ENTITY_X is bound to NAMING_RULE_A.",
    "nl_text": "实体 X 受命名规则 A 约束。",
    "nl_text_sha256": None,  # filled at build time
    "proposal_id": "PROP-0001",
    "assertion_mode": "MUST",
    "authority": "OWNER",
    "layer": "L1",
    "conflict": [],
    "authorization_meaning": "owner-declared",
    "semantic_key": "bound:A",
    "status": "active",
    "proposed_by_epoch": "EPOCH-0",
}

# Epoch E1 — opposite statement (polarity flipped). Incompatible with V1.
V2_OPPOSITE_E1 = {
    "claim_id": "CLAIM-M15",
    "canonical_projection": "ENTITY_X IS NOT BOUND TO NAMING_RULE_A",
    "statement_canonical": "ENTITY_X is NOT bound to NAMING_RULE_A.",
    "nl_text": "实体 X 不受命名规则 A 约束。",
    "proposal_id": "PROP-0002",
    "assertion_mode": "MUST_NOT",        # flipped => incompatible dimension
    "authority": "OWNER",
    "layer": "L1",
    "conflict": [],
    "authorization_meaning": "owner-declared",
    "semantic_key": "not-bound:A",       # differs from V1 => not bidirectionally implied
    "status": "candidate",
    "proposed_by_epoch": "EPOCH-1",
}

# Epoch E2 — another opposite statement, submitted concurrently on the SAME
# base ledger as E1. Must be rejected (re-base required), not silently added.
V3_OPPOSITE_E2 = {
    "claim_id": "CLAIM-M15",
    "canonical_projection": "ENTITY_X IS BOUND TO NAMING_RULE_B INSTEAD OF A",
    "statement_canonical": "ENTITY_X is bound to NAMING_RULE_B instead of A.",
    "nl_text": "实体 X 受命名规则 B 约束，而非 A。",
    "proposal_id": "PROP-0003",
    "assertion_mode": "MUST",
    "authority": "OWNER",
    "layer": "L1",
    "conflict": ["NAMING_RULE_A"],
    "authorization_meaning": "owner-declared",
    "semantic_key": "bound:B",           # differs from V1 => incompatible
    "status": "candidate",
    "proposed_by_epoch": "EPOCH-2",
}

# ---------------------------------------------------------------------------
# Scenario B — successful CAS promotion: compatible reword (T07 pass).
# ---------------------------------------------------------------------------
W1 = {
    "claim_id": "CLAIM-PROMOTE",
    "canonical_projection": "ENTITY_Y USES NAMING_SCHEME_CANONICAL",
    "statement_canonical": "ENTITY_Y uses the canonical naming scheme.",
    "nl_text": "实体 Y 使用规范命名方案。",
    "proposal_id": "PROP-1001",
    "assertion_mode": "MAY",
    "authority": "CONSOLIDATOR",
    "layer": "L2",
    "conflict": [],
    "authorization_meaning": "consolidator-declared",
    "semantic_key": "scheme:canonical",
    "status": "active",
    "proposed_by_epoch": "EPOCH-0",
}

# Compatible candidate: same semantic_key + same dimensions; only NL reworded.
W2_COMPATIBLE = {
    "claim_id": "CLAIM-PROMOTE",
    "canonical_projection": "ENTITY_Y USES NAMING_SCHEME_CANONICAL",
    "statement_canonical": "ENTITY_Y uses the canonical naming scheme.",
    "nl_text": "实体 Y 采用规范化命名方案（与上文同义改写）。",
    "proposal_id": "PROP-1002",
    "assertion_mode": "MAY",
    "authority": "CONSOLIDATOR",
    "layer": "L2",
    "conflict": [],
    "authorization_meaning": "consolidator-declared",
    "semantic_key": "scheme:canonical",   # equal => T07 bidirectional implication holds
    "status": "candidate",
    "proposed_by_epoch": "EPOCH-1",
}

# ---------------------------------------------------------------------------
# Scenario C — stale base_ledger_hash must fail CAS (no silent overwrite).
# ---------------------------------------------------------------------------
# Reuse W1 as active; W3 is a candidate that claims a wrong (stale) base ledger.
W3_STALE = {
    "claim_id": "CLAIM-PROMOTE",
    "canonical_projection": "ENTITY_Y USES NAMING_SCHEME_LEGACY",
    "statement_canonical": "ENTITY_Y uses the legacy naming scheme.",
    "nl_text": "实体 Y 使用旧版命名方案。",
    "proposal_id": "PROP-1003",
    "assertion_mode": "MAY",
    "authority": "CONSOLIDATOR",
    "layer": "L2",
    "conflict": [],
    "authorization_meaning": "consolidator-declared",
    "semantic_key": "scheme:legacy",
    "status": "candidate",
    "proposed_by_epoch": "EPOCH-2",
}
