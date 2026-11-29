#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""3b — Atomic publish (§2.2, K3 / T20, M13).

Protocol-level, single-filesystem demo. Implements the staging transaction +
atomic switch exactly as specified in consolidated-v8 §2.2:

  staging/{sleep_epoch}/
    manifest / unit_registry / fact_records / ledger_candidate
    / receipts / views / audit_report

Publish proceeds in ONE atomic step only when:
  * all hard-gate products are present and valid, AND
  * base_ledger_hash still equals the current active ledger hash (CAS),
then:
  1) single atomic directory rename on the same filesystem (os.replace), OR a
     single publish commit (NOT_RUNNABLE here — Owner/Governance §9.1),
  2) update the unique active_epoch pointer via an atomic temp-file + os.replace
     write (crash-safe; a crash mid-write leaves the OLD pointer intact),
  3) re-read every product and verify sleep_epoch / snapshot_id / ledger_hash
     are consistent.

Any failure keeps the old active_epoch unchanged. No file-by-file overwrite of
active products.

Fault injection (M13 / K3): abort AFTER the ledger is written but BEFORE the
view is written. Readers must observe only a complete old epoch or a complete
new epoch — never a mixed epoch. A negative control demonstrates the mixed-epoch
detector actually fires (so the PASS is meaningful, not vacuous).

Honesty boundary (§9.1): CAS + atomic rename hold within this filesystem.
"Generate single publish commit" and "external failure-domain hash hosting"
are Owner/Governance authorized items and are NOT implemented here — marked
NOT_RUNNABLE / 授权未决 in the report. This is a protocol demo, not a
production-grade atomic publisher.
"""

import json
import os
import shutil
import sys

from common import sha256_hex, write_json

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)


class MixedEpochError(Exception):
    pass


class FaultInjection(Exception):
    """Simulated crash at a controlled point (during staging, or in the
    pointer-write window after the atomic rename)."""
    pass


# Hard-gate product list (§2.2 staging layout).
PRODUCTS = ["manifest", "unit_registry", "fact_records",
            "ledger_candidate", "receipts", "views", "audit_report"]


class Publisher:
    def __init__(self, root):
        self.root = root
        self.published_dir = os.path.join(root, "published")
        self.staging_dir = os.path.join(root, "staging")
        self.pointer = os.path.join(self.published_dir, "active_epoch.txt")
        os.makedirs(self.published_dir, exist_ok=True)
        os.makedirs(self.staging_dir, exist_ok=True)

    # ---- helpers ----------------------------------------------------------
    def _epoch_path(self, sleep_epoch):
        return os.path.join(self.published_dir, sleep_epoch)

    def current_active_epoch(self):
        if not os.path.exists(self.pointer):
            return None
        with open(self.pointer, "r", encoding="utf-8") as f:
            return f.read().strip()

    def active_ledger_hash(self):
        ep = self.current_active_epoch()
        if ep is None:
            return None
        lp = os.path.join(self._epoch_path(ep), "ledger_candidate")
        if not os.path.exists(lp):
            return None
        with open(lp, "r", encoding="utf-8") as f:
            return json.load(f).get("ledger_hash")

    def _write_product(self, base, name, payload):
        path = os.path.join(base, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    # ---- staging ----------------------------------------------------------
    def stage(self, sleep_epoch, snapshot_id, ledger_hash, fault_inject=None):
        """Write all staging products. `fault_inject` = 'after_ledger' simulates
        a crash right after ledger_candidate is written, before views/audit."""
        stage_dir = os.path.join(self.staging_dir, sleep_epoch)
        if os.path.exists(stage_dir):
            shutil.rmtree(stage_dir)
        os.makedirs(stage_dir, exist_ok=True)

        manifest = {"sleep_epoch": sleep_epoch, "snapshot_id": snapshot_id,
                    "ledger_hash": ledger_hash, "products": PRODUCTS}
        unit_registry = {"sleep_epoch": sleep_epoch, "snapshot_id": snapshot_id,
                         "ledger_hash": ledger_hash, "units": ["U1", "U2"]}
        fact_records = {"sleep_epoch": sleep_epoch, "snapshot_id": snapshot_id,
                        "ledger_hash": ledger_hash, "facts": ["F1"]}
        ledger_candidate = {"sleep_epoch": sleep_epoch, "snapshot_id": snapshot_id,
                            "ledger_hash": ledger_hash}
        receipts = {"sleep_epoch": sleep_epoch, "snapshot_id": snapshot_id,
                    "ledger_hash": ledger_hash, "receipts": ["R1"]}

        self._write_product(stage_dir, "manifest", manifest)
        self._write_product(stage_dir, "unit_registry", unit_registry)
        self._write_product(stage_dir, "fact_records", fact_records)
        self._write_product(stage_dir, "ledger_candidate", ledger_candidate)
        self._write_product(stage_dir, "receipts", receipts)

        # M13 fault injection: crash now, before views / audit_report.
        if fault_inject == "after_ledger":
            raise FaultInjection(
                "simulated crash after ledger_candidate, before views/audit_report")

        views = {"sleep_epoch": sleep_epoch, "snapshot_id": snapshot_id,
                 "ledger_hash": ledger_hash, "views": ["V-public"]}
        audit_report = {"sleep_epoch": sleep_epoch, "snapshot_id": snapshot_id,
                        "ledger_hash": ledger_hash, "audit": "ok"}
        self._write_product(stage_dir, "views", views)
        self._write_product(stage_dir, "audit_report", audit_report)
        return stage_dir

    def _archive_existing(self, sleep_epoch):
        """Preserve an already-published epoch instead of deleting it.

        §4.1 rule 4 (history retention): re-publishing the SAME epoch must not
        erase the prior published state. We move it into published/_history rather
        than shutil.rmtree it. The unique active_epoch pointer still points at the
        new epoch after the atomic switch below.
        """
        dest = self._epoch_path(sleep_epoch)
        if not os.path.exists(dest):
            return
        hist_dir = os.path.join(self.published_dir, "_history")
        os.makedirs(hist_dir, exist_ok=True)
        i = 0
        while os.path.exists(os.path.join(hist_dir, "%s__%d" % (sleep_epoch, i))):
            i += 1
        os.rename(dest, os.path.join(hist_dir, "%s__%d" % (sleep_epoch, i)))

    # ---- publish (atomic switch) ------------------------------------------
    def publish(self, sleep_epoch, expected_base_ledger_hash, fault_inject=None):
        """All-or-nothing publish. `fault_inject='after_rename_before_pointer'`
        simulates a crash in the pointer-write window (after the atomic rename,
        before the pointer is updated)."""
        stage_dir = os.path.join(self.staging_dir, sleep_epoch)

        # Hard gate 1: every product present.
        missing = [p for p in PRODUCTS
                   if not os.path.exists(os.path.join(stage_dir, p))]
        if missing:
            return {"outcome": "GATE_FAIL_MISSING",
                    "detail": "missing products: %s" % missing,
                    "active_epoch_unchanged": True}

        # Hard gate 2: base_ledger_hash CAS vs current active ledger.
        cur = self.active_ledger_hash()
        if expected_base_ledger_hash != cur:
            return {"outcome": "CAS_FAIL",
                    "detail": "expected %s but active ledger is %s"
                              % (expected_base_ledger_hash, cur),
                    "active_epoch_unchanged": True}

        # Atomic switch: single rename on the same filesystem.
        self._archive_existing(sleep_epoch)      # preserve history, never rmtree
        os.replace(stage_dir, self._epoch_path(sleep_epoch))   # atomic rename

        # Fault injection: crash in the pointer-write window (rename done, pointer
        # not yet updated). The atomic pointer write below means a crash here
        # leaves the OLD pointer intact, so no active epoch is lost.
        if fault_inject == "after_rename_before_pointer":
            raise FaultInjection(
                "simulated crash after rename, before atomic pointer update")

        # Atomic pointer write: temp file + os.replace. A crash mid-write leaves
        # the previous pointer file untouched (no epoch loss), unlike an
        # open('w') truncate-and-write which could corrupt/empty the pointer.
        tmp = self.pointer + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(sleep_epoch)
        os.replace(tmp, self.pointer)

        # Post-publish re-read verification.
        consistent = self._verify_epoch(sleep_epoch)
        return {"outcome": "PUBLISHED", "sleep_epoch": sleep_epoch,
                "consistent": consistent,
                "active_epoch_unchanged": False}

    # ---- readers / verification ------------------------------------------
    def _read_products(self, sleep_epoch):
        ep = self._epoch_path(sleep_epoch)
        out = {}
        for p in PRODUCTS:
            pp = os.path.join(ep, p)
            if os.path.exists(pp):
                with open(pp, "r", encoding="utf-8") as f:
                    out[p] = json.load(f)
        return out

    def _verify_epoch(self, sleep_epoch):
        """Re-read all products; explicitly flag INCOMPLETE (missing product file)
        or MIXED (sleep_epoch/snapshot_id/ledger_hash disagreement). Never silently
        skips a missing product."""
        ep = self._epoch_path(sleep_epoch)
        missing = [p for p in PRODUCTS
                   if not os.path.exists(os.path.join(ep, p))]
        if missing:
            raise MixedEpochError(
                "INCOMPLETE epoch %s: missing products %s" % (sleep_epoch, missing))
        prods = self._read_products(sleep_epoch)
        ref = None
        for name, data in prods.items():
            key = (data.get("sleep_epoch"), data.get("snapshot_id"),
                   data.get("ledger_hash"))
            if ref is None:
                ref = key
            elif key != ref:
                raise MixedEpochError(
                    "MIXED epoch %s: %s vs %s" % (sleep_epoch, ref, key))
        return True

    def read_active_epoch(self):
        """Reader path: what an external reader observes for the active epoch.
        Raises MixedEpochError if a mixed epoch is observable."""
        ep = self.current_active_epoch()
        if ep is None:
            return {"active_epoch": None, "status": "no_active"}
        self._verify_epoch(ep)  # raises if mixed
        prods = self._read_products(ep)
        return {"active_epoch": ep, "status": "complete",
                "sleep_epoch": prods["manifest"]["sleep_epoch"],
                "snapshot_id": prods["manifest"]["snapshot_id"],
                "ledger_hash": prods["manifest"]["ledger_hash"]}

    def stage_incomplete_partial(self, sleep_epoch, snapshot_id, ledger_hash):
        """Reproduce the FORBIDDEN file-by-file overwrite pattern, to prove the
        mixed-epoch detector fires (negative control)."""
        ep = self._epoch_path(sleep_epoch)
        os.makedirs(ep, exist_ok=True)
        # old epoch's manifest already present; we only drop a NEW ledger + NEW view
        self._write_product(ep, "ledger_candidate",
                            {"sleep_epoch": sleep_epoch, "snapshot_id": snapshot_id,
                             "ledger_hash": ledger_hash})
        self._write_product(ep, "views",
                            {"sleep_epoch": "DIFFERENT-EPOCH", "snapshot_id": "BAD",
                             "ledger_hash": "BAD"})


def run() -> dict:
    import tempfile
    sandbox = tempfile.mkdtemp(prefix="arbitration_atomic_")
    pub = Publisher(sandbox)
    results = {"spec": "consolidated-v8 §2.2 (K3/T20, M13)", "scenarios": {}}

    # Bootstrap an OLD published epoch (EPOCH-OLD) readers currently see.
    # First publish has no prior active ledger, so the base_ledger_hash CAS
    # against None succeeds (nothing to conflict with).
    OLD_SE = "EPOCH-OLD"
    OLD_SNAP = "SNAP-OLD"
    OLD_HASH = sha256_hex("ledger-old")
    pub.stage(OLD_SE, OLD_SNAP, OLD_HASH)
    pub.publish(OLD_SE, expected_base_ledger_hash=None)

    # ---- Scenario 1: normal successful atomic publish ---------------------
    NEW_SE = "EPOCH-NEW"
    NEW_SNAP = "SNAP-NEW"
    NEW_HASH = sha256_hex("ledger-new")
    pub.stage(NEW_SE, NEW_SNAP, NEW_HASH)
    r_pub = pub.publish(NEW_SE, expected_base_ledger_hash=OLD_HASH)
    reader = pub.read_active_epoch()

    results["scenarios"]["S1_normal_publish"] = {
        "publish_outcome": r_pub["outcome"],
        "consistent": r_pub["consistent"],
        "reader_active_epoch": reader["active_epoch"],
        "reader_sleep_epoch": reader["sleep_epoch"],
        "reader_ledger_hash": reader["ledger_hash"],
        "assertions": {
            "published": r_pub["outcome"] == "PUBLISHED",
            "post_publish_consistent": r_pub["consistent"] is True,
            "active_switched_to_new": reader["active_epoch"] == NEW_SE,
            "reader_sees_complete_epoch": reader["status"] == "complete",
        },
    }

    # ---- Scenario 2: stale base_ledger_hash => CAS fails, old unchanged ----
    NEW2_SE = "EPOCH-NEW2"
    NEW2_HASH = sha256_hex("ledger-new2")
    pub.stage(NEW2_SE, "SNAP-NEW2", NEW2_HASH)
    r_pub2 = pub.publish(NEW2_SE, expected_base_ledger_hash="WRONG-STALE-HASH")
    reader2 = pub.read_active_epoch()
    results["scenarios"]["S2_stale_cas"] = {
        "publish_outcome": r_pub2["outcome"],
        "active_epoch_unchanged": r_pub2.get("active_epoch_unchanged"),
        "reader_active_epoch": reader2["active_epoch"],
        "assertions": {
            "cas_failed": r_pub2["outcome"] == "CAS_FAIL",
            "old_epoch_preserved": reader2["active_epoch"] == NEW_SE,
        },
    }

    # ---- Scenario 3: M13 fault injection (ledger written, view not) --------
    # Active epoch entering this scenario is EPOCH-NEW (published in S1, never
    # changed by the failed CAS in S2). A crash mid-staging must not alter it.
    FAULT_SE = "EPOCH-FAULT"
    FAULT_HASH = sha256_hex("ledger-fault")
    crashed = False
    try:
        pub.stage(FAULT_SE, "SNAP-FAULT", FAULT_HASH, fault_inject="after_ledger")
    except FaultInjection:
        crashed = True
    # After crash: staging/EPOCH-FAULT is partial & never renamed; active pointer
    # still points at the last fully published epoch (EPOCH-NEW).
    reader3 = pub.read_active_epoch()
    # Confirm the fault staging dir is NOT observable as active.
    fault_published = os.path.exists(pub._epoch_path(FAULT_SE))
    # And that the fault staging dir is partial (missing views/audit_report).
    fault_stage = os.path.join(pub.staging_dir, FAULT_SE)
    fault_partial = (os.path.exists(fault_stage)
                     and not os.path.exists(os.path.join(fault_stage, "views")))
    results["scenarios"]["S3_fault_injection_M13"] = {
        "crashed_after_ledger": crashed,
        "fault_dir_published": fault_published,
        "fault_staging_partial": fault_partial,
        "reader_active_epoch": reader3["active_epoch"],
        "reader_status": reader3["status"],
        "assertions": {
            "crash_simulated": crashed,
            "no_mixed_epoch_observable": reader3["status"] == "complete",
            "reader_sees_old_complete_epoch": reader3["active_epoch"] == NEW_SE,
            "fault_not_published": fault_published is False,
            "fault_staging_incomplete": fault_partial is True,
        },
    }

    # ---- Negative control: detector fires on a real mixed epoch -----------
    MC_SE = "EPOCH-MIXED-CTRL"
    MC_HASH = sha256_hex("ledger-mixed")
    pub.stage_incomplete_partial(MC_SE, "SNAP-MIXED", MC_HASH)
    detector_fired = False
    try:
        pub._verify_epoch(MC_SE)  # should raise MixedEpochError
    except MixedEpochError:
        detector_fired = True
    results["scenarios"]["S4_detector_self_test"] = {
        "detector_fired_on_mixed": detector_fired,
        "assertions": {"detector_meaningful": detector_fired},
    }

    # ---- Scenario 5: pointer-window crash (rename done, pointer not updated) -
    # Secondary/negative injection: proves the pointer-write window is safe under
    # the atomic temp-file + os.replace scheme (no active epoch is lost).
    PW2_SE = "EPOCH-PW2"
    PW2_HASH = sha256_hex("ledger-pw2")
    pub.stage(PW2_SE, "SNAP-PW2", PW2_HASH)
    pw_crashed = False
    try:
        pub.publish(PW2_SE, expected_base_ledger_hash=NEW_HASH,
                    fault_inject="after_rename_before_pointer")
    except FaultInjection:
        pw_crashed = True
    reader5 = pub.read_active_epoch()
    pw2_dir_exists = os.path.exists(pub._epoch_path(PW2_SE))
    results["scenarios"]["S5_pointer_window_crash"] = {
        "crashed_in_pointer_window": pw_crashed,
        "new_epoch_dir_on_disk": pw2_dir_exists,
        "reader_active_epoch": reader5["active_epoch"],
        "reader_status": reader5["status"],
        "assertions": {
            "crash_simulated": pw_crashed,
            "old_epoch_preserved_no_loss": reader5["active_epoch"] == NEW_SE,
            "reader_sees_complete_epoch": reader5["status"] == "complete",
            "new_dir_not_active": pw2_dir_exists is True,
        },
    }

    # ---- Scenario 6: missing-file (INCOMPLETE) epoch detection --------------
    # Delete one product from a freshly published epoch; the detector must raise
    # INCOMPLETE (not silently skip the absent file).
    MF_SE = "EPOCH-MISSING"
    MF_HASH = sha256_hex("ledger-missing")
    pub.stage(MF_SE, "SNAP-MISSING", MF_HASH)
    r_mf = pub.publish(MF_SE, expected_base_ledger_hash=NEW_HASH)
    os.remove(os.path.join(pub._epoch_path(MF_SE), "views"))
    mf_detected = False
    mf_message = ""
    try:
        pub._verify_epoch(MF_SE)
    except MixedEpochError as e:
        mf_detected = True
        mf_message = str(e)
    # read_active_epoch must also refuse the incomplete epoch if pointed at it.
    mf_reader_refused = False
    try:
        with open(pub.pointer, "w", encoding="utf-8") as f:
            f.write(MF_SE)
        pub.read_active_epoch()
    except MixedEpochError:
        mf_reader_refused = True
    finally:
        with open(pub.pointer, "w", encoding="utf-8") as f:
            f.write(NEW_SE)   # restore valid pointer for any later logic
    results["scenarios"]["S6_missing_file_detection"] = {
        "publish_outcome": r_mf["outcome"],
        "verify_raised_incomplete": mf_detected,
        "incomplete_message": mf_message,
        "reader_refused_incomplete": mf_reader_refused,
        "assertions": {
            "missing_file_reported_incomplete": mf_detected,
            "detector_non_empty": mf_detected and "INCOMPLETE" in mf_message,
            "reader_refuses_incomplete": mf_reader_refused,
        },
    }

    results["honesty"] = {
        "atomic_rename_in_filesystem": "RUNNABLE",
        "single_publish_commit": "NOT_RUNNABLE (§9.1 Owner/Governance 授权未决)",
        "external_failure_domain_hash_hosting": "NOT_RUNNABLE (§9.1 授权未决)",
        "scope": "protocol/single-filesystem demo; no production atomic publish claimed",
    }
    return results


def main():
    res = run()
    out_path = os.path.join(_HERE, "results", "atomic-publish-result.json")
    write_json(out_path, res)

    print("=" * 72)
    print("3b ATOMIC PUBLISH  (consolidated-v8 §2.2 / K3 / T20 / M13)")
    print("=" * 72)

    def show(tag, sc):
        print("\n[%s]" % tag)
        for k, v in sc.items():
            if k == "assertions":
                continue
            print("  %-26s : %s" % (k, v))
        for k, v in sc["assertions"].items():
            print("    assert %-26s : %s" % (k, "PASS" if v else "FAIL"))

    show("S1 normal publish", res["scenarios"]["S1_normal_publish"])
    show("S2 stale CAS", res["scenarios"]["S2_stale_cas"])
    show("S3 fault injection M13", res["scenarios"]["S3_fault_injection_M13"])
    show("S4 detector self-test", res["scenarios"]["S4_detector_self_test"])
    show("S5 pointer-window crash", res["scenarios"]["S5_pointer_window_crash"])
    show("S6 missing-file detection", res["scenarios"]["S6_missing_file_detection"])

    print("\n[Honesty boundary — §9.1]")
    for k, v in res["honesty"].items():
        print("  %-38s : %s" % (k, v))

    all_pass = all(v for s in res["scenarios"].values()
                   for v in s["assertions"].values())
    print("\nOVERALL:", "ALL ASSERTIONS PASS" if all_pass else "FAILURES PRESENT")
    print("Result JSON:", out_path)
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
