#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""3a — Cross-round ledger version arbitration (§4, K10 / T19, M15).

Protocol-level, single-filesystem demo. Implements append-only dual-version
+ CAS arbitration exactly as specified in consolidated-v8 §4:

  * claim_version structure with claim_version_id =
        sha256(claim_id + canonical_projection
               + statement_nl.text_sha256 + proposal_id)
  * dual-version rule: at most one active + one candidate per claim_id;
    candidate may not overwrite active.
  * CAS promotion: candidate -> active, old active -> superseded, ONLY when
    base_ledger_hash still equals the current FACT ledger hash AND versions are
    compatible (T07 bidirectional implication + assertion/authority/layer/
    conflict/authorization dimensions).
  * incompatible (opposite) statements -> both DISPUTED, dual versions kept,
    no automatic "newer wins".
  * concurrent epochs on the same old ledger: only the first CAS succeeds;
    the rest must re-arbitrate on the new ledger.

MODEL NOTE — the `base_ledger_hash` the candidate carries references the
*canonical fact ledger* (the published state the claim was proposed against),
which is a SEPARATE append-only structure from the claim-version registry.
Submitting a candidate appends to the registry but does NOT mutate the fact
ledger, so the CAS anchor stays stable until a resolution actually advances the
ledger (promotion or dispute both advance it — that is what forces a concurrent
epoch to re-base on the new ledger).

Honesty boundary (§9.1): CAS + append-only hold within this single filesystem.
"Generate single publish commit" and "external failure-domain hash hosting"
are Owner/Governance authorized items and are NOT implemented here — marked
NOT_RUNNABLE in the report. This is a protocol demo, not a production system.
"""

import os
import sys

from common import sha256_hex, claim_version_id, write_json

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import fixtures as FX  # noqa: E402


class FactLedger:
    """The canonical published state. Candidates reference its hash as
    `base_ledger_hash`. Only a resolution (promotion / dispute) advances it."""

    def __init__(self):
        self.entries = []

    def current_hash(self) -> str:
        h = sha256_hex("FACTLEDGER")
        for e in self.entries:
            h = sha256_hex(h + "|" + e)
        return h

    def advance(self, marker: str) -> None:
        self.entries.append(marker)


class ClaimVersion:
    def __init__(self, spec, base_ledger_hash, parent_version_id):
        self.claim_id = spec["claim_id"]
        self.canonical_projection = spec["canonical_projection"]
        self.statement_canonical = spec["statement_canonical"]
        self.nl_text = spec["nl_text"]
        self.nl_text_sha256 = sha256_hex(self.nl_text)
        self.proposal_id = spec["proposal_id"]
        self.assertion_mode = spec["assertion_mode"]
        self.authority = spec["authority"]
        self.layer = spec["layer"]
        self.conflict = list(spec["conflict"])
        self.authorization_meaning = spec["authorization_meaning"]
        self.semantic_key = spec["semantic_key"]
        self.proposed_by_epoch = spec["proposed_by_epoch"]
        self.base_ledger_hash = base_ledger_hash
        self.parent_version_id = parent_version_id
        self.status = "candidate"
        self.claim_version_id = claim_version_id(
            self.claim_id, self.canonical_projection,
            self.nl_text_sha256, self.proposal_id)

    def to_dict(self):
        return {
            "claim_id": self.claim_id,
            "claim_version_id": self.claim_version_id,
            "parent_version_id": self.parent_version_id,
            "base_ledger_hash": self.base_ledger_hash,
            "proposed_by_epoch": self.proposed_by_epoch,
            "status": self.status,
            "canonical_projection": self.canonical_projection,
            "statement_canonical": self.statement_canonical,
            "statement_nl": {
                "text": self.nl_text,
                "text_sha256": self.nl_text_sha256,
                "proposal_id": self.proposal_id,
            },
            "assertion_mode": self.assertion_mode,
            "authority": self.authority,
            "layer": self.layer,
            "conflict": self.conflict,
            "authorization_meaning": self.authorization_meaning,
            "semantic_key": self.semantic_key,
        }


class Registry:
    """Append-only log of claim versions (history is permanently retained)."""

    def __init__(self):
        self.versions = []

    def append(self, v: ClaimVersion):
        self.versions.append(v)

    def active_of(self, claim_id):
        for v in reversed(self.versions):
            if v.claim_id == claim_id and v.status == "active":
                return v
        return None

    def candidate_of(self, claim_id):
        for v in reversed(self.versions):
            if v.claim_id == claim_id and v.status == "candidate":
                return v
        return None

    def versions_of(self, claim_id):
        return [v for v in self.versions if v.claim_id == claim_id]


def dimensions_compatible(old: ClaimVersion, new: ClaimVersion) -> bool:
    """§4.1 rule 3 compatibility check (excluding the canonical implication)."""
    return (
        old.semantic_key == new.semantic_key            # T07 bidirectional implication proxy
        and old.assertion_mode == new.assertion_mode
        and old.authority == new.authority
        and old.layer == new.layer
        and old.conflict == new.conflict
        and old.authorization_meaning == new.authorization_meaning
    )


def submit_candidate(registry: Registry, fact_ledger: FactLedger, spec, log) -> dict:
    """§4.1 dual-version + §4.2 concurrent rules. Returns an outcome dict."""
    base = fact_ledger.current_hash()
    existing = registry.candidate_of(spec["claim_id"])
    if existing is not None:
        if existing.base_ledger_hash == base:
            # Concurrent submission on the SAME old ledger: only the first is
            # accepted; the other MUST re-arbitrate on the new ledger.
            msg = ("REJECTED_REBASE_REQUIRED: a candidate already exists on the "
                   "same base ledger; re-arbitrate on the new ledger.")
            log.append({"op": "submit", "claim_id": spec["claim_id"],
                        "outcome": "REJECTED_REBASE_REQUIRED", "detail": msg})
            return {"outcome": "REJECTED_REBASE_REQUIRED", "detail": msg}
        # Existing candidate is on a different (newer) ledger; it is superseded
        # by the re-based submission per the at-most-one-candidate rule.
        existing.status = "rejected"
    parent = registry.active_of(spec["claim_id"])
    parent_id = parent.claim_version_id if parent else None
    v = ClaimVersion(spec, base, parent_id)
    registry.append(v)
    log.append({"op": "submit", "claim_id": spec["claim_id"],
                "claim_version_id": v.claim_version_id,
                "outcome": "CANDIDATE_ACCEPTED", "base_ledger_hash": base})
    return {"outcome": "CANDIDATE_ACCEPTED", "version": v,
            "claim_version_id": v.claim_version_id}


def arbitrate(registry: Registry, fact_ledger: FactLedger, claim_version_id_str,
              log) -> dict:
    """§4.2 CAS + atomic activation. Returns an outcome dict."""
    cand = next((v for v in registry.versions
                 if v.claim_version_id == claim_version_id_str), None)
    if cand is None or cand.status != "candidate":
        detail = "ARBITRATE_SKIPPED: no candidate with id %s." % claim_version_id_str[:10]
        log.append({"op": "arbitrate", "claim_version_id": claim_version_id_str,
                    "outcome": "ARBITRATE_SKIPPED", "detail": detail})
        return {"outcome": "ARBITRATE_SKIPPED", "detail": detail}

    # 1) base ledger hash CAS — §4.2 first step. candidate.base_ledger_hash
    #    must still equal the current FACT ledger hash.
    actual_base = fact_ledger.current_hash()
    if cand.base_ledger_hash != actual_base:
        detail = ("CAS_FAILED: candidate base %s but current ledger is %s. "
                  "Re-arbitrate on the new ledger."
                  % (cand.base_ledger_hash[:10], actual_base[:10]))
        log.append({"op": "arbitrate", "claim_version_id": claim_version_id_str,
                    "outcome": "CAS_FAILED", "detail": detail})
        return {"outcome": "CAS_FAILED", "detail": detail}

    active = registry.active_of(cand.claim_id)
    if active is None:
        # No active (e.g., everything disputed): cannot auto-promote; escalate
        # to Reviewer/Owner. Must NOT silently become active / overwrite.
        cand.status = "disputed"
        fact_ledger.advance("disputed:" + cand.claim_version_id)
        log.append({"op": "arbitrate", "claim_version_id": claim_version_id_str,
                    "outcome": "PENDING_REVIEW_NO_ACTIVE",
                    "detail": "No active version; escalated to Reviewer/Owner."})
        return {"outcome": "PENDING_REVIEW_NO_ACTIVE",
                "detail": "No active version; escalated to Reviewer/Owner."}

    if dimensions_compatible(active, cand):
        # Compatible + (per §4.2) only adds support/freshness => CAS promote.
        cand.status = "active"
        active.status = "superseded"
        fact_ledger.advance("activated:" + cand.claim_version_id)
        log.append({"op": "arbitrate", "claim_version_id": claim_version_id_str,
                    "outcome": "PROMOTED",
                    "detail": "Compatible candidate promoted; old active superseded."})
        return {"outcome": "PROMOTED",
                "promoted": cand.claim_version_id,
                "superseded": active.claim_version_id}
    else:
        # Incompatible (opposite) => BOTH disputed, dual versions kept.
        cand.status = "disputed"
        active.status = "disputed"
        fact_ledger.advance("disputed:" + cand.claim_version_id)
        log.append({"op": "arbitrate", "claim_version_id": claim_version_id_str,
                    "outcome": "DISPUTED",
                    "detail": "Incompatible with active; both versions marked disputed."})
        return {"outcome": "DISPUTED",
                "candidate": cand.claim_version_id,
                "active": active.claim_version_id}


def reset_disputed_claim(registry, claim_id, chosen_version_id, reviewer_witness):
    """§4.1 rule 4 + §4.2 / §9.1 — dispute reset semantics (NOT IMPLEMENTED).

    When a claim_id sits in `disputed` with NO active version, the protocol MUST
    offer a reset path; otherwise the claim is permanently unservable (this is the
    gap surfaced by cross-review: once disputed, there is never an active again).
    Proposed authoritative semantics, gated behind Owner/Governance:

      1. A disputed claim has NO active version; reads fall back to
         `no_active / pending_review`, never a silent "newer wins".
      2. Reset requires an explicit Reviewer or Owner decision record
         (`reviewer_witness`: signed principal / independent Reviewer), NOT an
         automatic replay of the losing candidate.
      3. The chosen version becomes `active`; the other disputed version is moved
         to `superseded` (history retained in the registry), never deleted.
      4. Promoting a formerly-disputed version still re-runs the full §4.2 CAS +
         compatibility chain; any semantic change re-enters the Reviewer gate
         (high-impact => Owner/Governance Gate, §9.1).

    This harness does not implement the gate; calling it raises by design.
    """
    raise NotImplementedError(
        "dispute reset requires Owner/Governance authorization (§4.2 / §9.1); "
        "not implemented in this protocol-level demo")


def run() -> dict:
    log = []
    results = {"spec": "consolidated-v8 §4 (K10/T19, M15)", "scenarios": {}}

    # ---- Scenario A: K10 / M15 opposite statements -------------------------
    reg = Registry()
    fl = FactLedger()
    # Seed active V1 (old ledger).
    v1 = ClaimVersion(FX.V1, fl.current_hash(), None)
    v1.status = "active"
    reg.append(v1)

    base0 = fl.current_hash()  # old ledger hash both epochs build on

    # E1 submits opposite candidate V2 on base0.
    r_e1 = submit_candidate(reg, fl, FX.V2_OPPOSITE_E1, log)
    # E2 submits opposite candidate V3 on the SAME base0 => must be rejected.
    r_e2 = submit_candidate(reg, fl, FX.V3_OPPOSITE_E2, log)

    # Arbitrate E1's candidate: CAS on base0, incompatible => DISPUTED.
    r_arb_e1 = arbitrate(reg, fl, r_e1["claim_version_id"], log)

    # E2 re-bases on the NEW ledger (after the dispute advanced it) and re-submits.
    base1 = fl.current_hash()
    r_e2_re = submit_candidate(reg, fl, FX.V3_OPPOSITE_E2, log)
    # Sanity: E2's re-based candidate must reference the NEW ledger hash.
    rebased_on_new = (r_e2_re["outcome"] == "CANDIDATE_ACCEPTED"
                      and r_e2_re["version"].base_ledger_hash == base1
                      and base1 != base0)
    r_arb_e2 = arbitrate(reg, fl, r_e2_re["claim_version_id"], log)

    cnt_active = sum(1 for v in reg.versions_of("CLAIM-M15") if v.status == "active")
    cnt_disputed = sum(1 for v in reg.versions_of("CLAIM-M15") if v.status == "disputed")

    results["scenarios"]["A_opposite_M15"] = {
        "e1_submit": r_e1["outcome"],
        "e2_concurrent_submit": r_e2["outcome"],
        "e1_arbitrate": r_arb_e1["outcome"],
        "e2_rebase_submit": r_e2_re["outcome"],
        "e2_rebase_on_new_ledger": rebased_on_new,
        "e2_rebase_arbitrate": r_arb_e2["outcome"],
        "active_count_CLAIM-M15": cnt_active,
        "disputed_count_CLAIM-M15": cnt_disputed,
        "v1_status": next(v.status for v in reg.versions_of("CLAIM-M15")
                          if v.claim_version_id == v1.claim_version_id),
        "assertions": {
            "no_two_active": cnt_active <= 1,
            "v1_not_overwritten": any(v.claim_version_id == v1.claim_version_id
                                      and v.status != "active" for v in reg.versions),
            "disputed_recorded": cnt_disputed >= 2,
            "concurrent_rejected": r_e2["outcome"] == "REJECTED_REBASE_REQUIRED",
            "rebased_on_new_ledger": rebased_on_new,
        },
    }

    # ---- Scenario B: successful CAS promotion (compatible reword) ----------
    reg2 = Registry()
    fl2 = FactLedger()
    w1 = ClaimVersion(FX.W1, fl2.current_hash(), None)
    w1.status = "active"
    reg2.append(w1)
    base_w = fl2.current_hash()
    r_w = submit_candidate(reg2, fl2, FX.W2_COMPATIBLE, log)
    r_w_arb = arbitrate(reg2, fl2, r_w["claim_version_id"], log)
    results["scenarios"]["B_promote_compatible"] = {
        "submit": r_w["outcome"],
        "arbitrate": r_w_arb["outcome"],
        "active_is_w2": reg2.active_of("CLAIM-PROMOTE").claim_version_id == r_w["claim_version_id"],
        "w1_status": reg2.versions_of("CLAIM-PROMOTE")[0].status,
        "assertions": {
            "promoted": r_w_arb["outcome"] == "PROMOTED",
            "old_superseded": reg2.versions_of("CLAIM-PROMOTE")[0].status == "superseded",
            "single_active": sum(1 for v in reg2.versions_of("CLAIM-PROMOTE")
                                 if v.status == "active") == 1,
        },
    }

    # ---- Scenario C: stale base_ledger_hash must fail CAS ------------------
    reg3 = Registry()
    fl3 = FactLedger()
    w1c = ClaimVersion(FX.W1, fl3.current_hash(), None)
    w1c.status = "active"
    reg3.append(w1c)
    # Capture the ledger hash the candidate will be built against.
    base_before = fl3.current_hash()
    r_c = submit_candidate(reg3, fl3, FX.W3_STALE, log)
    # Now the ledger ADVANCES (an independent resolution), diverging from the
    # candidate's captured base. Arbitrating with the OLD base must CAS-fail.
    fl3.advance("external-resolution:OTHER")
    r_c_arb = arbitrate(reg3, fl3, r_c["claim_version_id"], log)
    results["scenarios"]["C_stale_cas"] = {
        "submit": r_c["outcome"],
        "candidate_base": r_c["version"].base_ledger_hash[:10],
        "ledger_after_diverge": fl3.current_hash()[:10],
        "arbitrate": r_c_arb["outcome"],
        "active_unchanged": reg3.active_of("CLAIM-PROMOTE").claim_version_id == w1c.claim_version_id,
        "assertions": {
            "cas_failed": r_c_arb["outcome"] == "CAS_FAILED",
            "no_silent_overwrite": reg3.active_of("CLAIM-PROMOTE").claim_version_id == w1c.claim_version_id,
        },
    }

    results["event_log"] = log
    return results


def main():
    res = run()
    out_path = os.path.join(_HERE, "results", "arbitration-result.json")
    write_json(out_path, res)

    print("=" * 72)
    print("3a CROSS-ROUND ARBITRATION  (consolidated-v8 §4 / K10 / T19 / M15)")
    print("=" * 72)
    A = res["scenarios"]["A_opposite_M15"]
    print("\n[Scenario A] Opposite statements (K10 / M15)")
    print("  E1 submit           :", A["e1_submit"])
    print("  E2 concurrent submit:", A["e2_concurrent_submit"], "  <-- must re-base")
    print("  E1 arbitrate        :", A["e1_arbitrate"], "  <-- DISPUTED, no overwrite")
    print("  E2 rebase submit    :", A["e2_rebase_submit"])
    print("  E2 rebase on new lid:", A["e2_rebase_on_new_ledger"])
    print("  E2 rebase arbitrate :", A["e2_rebase_arbitrate"])
    print("  active count        :", A["active_count_CLAIM-M15"], " (must be <=1, never 2)")
    print("  disputed count      :", A["disputed_count_CLAIM-M15"], " (>=2 recorded)")
    print("  V1 final status     :", A["v1_status"], " (retained, never overwritten)")
    for k, v in A["assertions"].items():
        print("    assert %-22s : %s" % (k, "PASS" if v else "FAIL"))

    B = res["scenarios"]["B_promote_compatible"]
    print("\n[Scenario B] Compatible reword -> CAS promotion")
    print("  submit / arbitrate  :", B["submit"], "/", B["arbitrate"])
    print("  active is W2        :", B["active_is_w2"])
    print("  W1 status           :", B["w1_status"])
    for k, v in B["assertions"].items():
        print("    assert %-22s : %s" % (k, "PASS" if v else "FAIL"))

    C = res["scenarios"]["C_stale_cas"]
    print("\n[Scenario C] Stale base_ledger_hash -> CAS must fail")
    print("  submit              :", C["submit"])
    print("  candidate base      :", C["candidate_base"])
    print("  ledger after diverge:", C["ledger_after_diverge"])
    print("  arbitrate           :", C["arbitrate"])
    for k, v in C["assertions"].items():
        print("    assert %-22s : %s" % (k, "PASS" if v else "FAIL"))

    all_pass = all(v for s in res["scenarios"].values()
                   for v in s["assertions"].values())
    print("\nOVERALL:", "ALL ASSERTIONS PASS" if all_pass else "FAILURES PRESENT")
    print("Result JSON:", out_path)
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
