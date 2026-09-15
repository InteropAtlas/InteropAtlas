#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

import yaml


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEDGER = HERE / "naming-claims.yaml"
STATUS = HERE / "NAMING_STATUS.md"
ARCHIVE = HERE / "archive-manifest.md"
GAPS = HERE / "gaps.md"
ERROR_KEYS = (
    "dangling_anchor",
    "hash_mismatch",
    "asymmetric_conflict",
    "orphan_file",
    "evidence_masquerade",
    "schema_error",
    "view_mismatch",
)


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKC", value.replace("\r\n", "\n").replace("\r", "\n"))
    value = re.sub(r"\\([\\`*_{}\[\]()#+\-.!>])", r"\1", value)
    return "\n".join(re.sub(r"\s+", " ", line.strip()) for line in value.split("\n"))


def git_lines(args: list[str], cwd: Path = ROOT) -> list[str]:
    result = subprocess.run(["git", *args], cwd=cwd, check=True, text=True, capture_output=True)
    return [line for line in result.stdout.splitlines() if line]


def outer_files() -> list[str]:
    return git_lines(["ls-files", "--cached", "--others", "--exclude-standard"])


def external_files() -> list[str]:
    repo = ROOT / "naming-blackboard"
    return git_lines(["ls-files"], repo) if repo.is_dir() else []


def claim_source_path(source: dict) -> Path:
    if source["source_repo"] == "naming-blackboard":
        return ROOT / "naming-blackboard" / source["path"].removeprefix("naming-blackboard/")
    return ROOT / source["path"]


def expected_layer(claim: dict) -> str:
    if claim.get("superseded_by") and claim.get("reconstructability") == "in_repo":
        return "L3"
    if claim["decision_relevance"] == "historical":
        return "L3"
    if claim["blocking"] or claim["decision_relevance"] == "current":
        return "L0"
    if claim["decision_relevance"] == "active":
        return "L1"
    return "L2"


def verify_claims(data: dict, errors: dict[str, list[str]]) -> None:
    claims = data.get("claims", [])
    by_id = {claim.get("id"): claim for claim in claims}
    if len(by_id) != len(claims) or None in by_id:
        errors["schema_error"].append("claim id 缺失或重复")
    required = {
        "id", "statement", "claim_type", "assertion_mode", "authority_tier",
        "authority_role", "source_of_truth_class", "facet", "artifact_class",
        "decay_class", "decision_relevance", "layer", "blocking", "requires_owner",
        "owner_blocking", "evidence_state", "conflict_with", "source", "scope",
        "invalidation_condition", "lineage",
    }
    for claim in claims:
        claim_id = claim.get("id", "<missing>")
        missing = sorted(required - set(claim))
        if missing:
            errors["schema_error"].append(f"{claim_id}: 缺字段 {missing}")
            continue
        if claim["owner_blocking"] != (claim["blocking"] and claim["requires_owner"]):
            errors["schema_error"].append(f"{claim_id}: owner_blocking 派生错误")
        if claim["layer"] != expected_layer(claim):
            errors["schema_error"].append(f"{claim_id}: layer 应为 {expected_layer(claim)}")
        if claim["claim_type"] not in {"fact", "assessment"}:
            errors["schema_error"].append(f"{claim_id}: claim_type 非法")
        if claim["assertion_mode"] not in {"fact", "conditional", "gap"}:
            errors["schema_error"].append(f"{claim_id}: assertion_mode 非法")
        if claim["authority_tier"] not in {1, 2, 3, 4, 5}:
            errors["schema_error"].append(f"{claim_id}: authority_tier 非法")
        if claim["layer"] == "L0" and not (
            claim["evidence_state"] in {"verified_in_repo", "verified_external_revision"}
            and claim["assertion_mode"] in {"fact", "conditional"}
        ):
            errors["evidence_masquerade"].append(f"{claim_id}: 未验证证据进入 L0")
        if claim["evidence_state"] == "external_unread" and (
            claim["layer"] == "L0" or claim["assertion_mode"] == "fact"
        ):
            errors["evidence_masquerade"].append(f"{claim_id}: external_unread 冒充事实")
        if claim["authority_role"] == "primary_source" and claim["authority_tier"] > 3:
            errors["evidence_masquerade"].append(f"{claim_id}: primary_source 权威级过低")

        source = claim["source"]
        path = claim_source_path(source)
        if not path.is_file():
            errors["dangling_anchor"].append(f"{claim_id}: 来源不存在 {source['path']}")
            continue
        quote = normalize(str(source["anchor_quote"]))
        lines = path.read_text(encoding="utf-8").splitlines()
        matches = [number for number, line in enumerate(lines, 1) if normalize(line) == quote]
        occurrence = int(source.get("anchor_occurrence", 1))
        if occurrence < 1 or len(matches) < occurrence:
            errors["dangling_anchor"].append(f"{claim_id}: 锚定引文第 {occurrence} 次不存在")
            continue
        actual_line = matches[occurrence - 1]
        declared = re.fullmatch(r"L(\d+)", str(source["line_anchor"]))
        if not declared or abs(actual_line - int(declared.group(1))) > 3:
            errors["dangling_anchor"].append(
                f"{claim_id}: {source['line_anchor']} 与实际 L{actual_line} 超出 ±3"
            )
        actual_hash = hashlib.sha256(quote.encode("utf-8")).hexdigest()
        if actual_hash != source["sha256"]:
            errors["hash_mismatch"].append(f"{claim_id}: {source['sha256']} != {actual_hash}")
        for other_id in claim["conflict_with"]:
            other = by_id.get(other_id)
            if other is None:
                errors["asymmetric_conflict"].append(f"{claim_id}: 冲突目标不存在 {other_id}")
            elif claim_id not in other.get("conflict_with", []):
                errors["asymmetric_conflict"].append(f"{claim_id} -> {other_id} 非对称")


def enumerate_bundle(bundle: dict, outer: list[str], external: list[str]) -> list[str]:
    members = external if bundle["repository"] == "naming-blackboard" else outer
    prefix = bundle["path_prefix"]
    return members if prefix == "." else [path for path in members if path.startswith(prefix)]


def verify_coverage(data: dict, errors: dict[str, list[str]]) -> list[dict]:
    outer, external = outer_files(), external_files()
    coverage: defaultdict[tuple[str, str], list[str]] = defaultdict(list)
    scanned: set[tuple[str, str]] = set()
    reports = []
    for bundle in data.get("bundles", []):
        members = enumerate_bundle(bundle, outer, external)
        reports.append({"id": bundle["id"], "members": len(members)})
        if not members:
            errors["orphan_file"].append(f"{bundle['id']}: path_prefix 无枚举成员")
        for member in members:
            key = (bundle["repository"], member)
            scanned.add(key)
            coverage[key].append(bundle["id"])
    for claim in data.get("claims", []):
        source = claim["source"]
        repo, path = source["source_repo"], source["path"]
        if repo == "naming-blackboard":
            path = path.removeprefix("naming-blackboard/")
        coverage[(repo, path)].append(claim["id"])
    for key in sorted(scanned):
        if not coverage[key]:
            errors["orphan_file"].append(f"{key[0]}:{key[1]} 未落入 claim/bundle")
    return reports


def document_role(path: Path) -> str | None:
    if not path.is_file():
        return None
    head = "\n".join(path.read_text(encoding="utf-8").splitlines()[:12])
    match = re.search(r"Document Role:\s*([a-z_]+)", head)
    return match.group(1) if match else None


def state_inventory() -> list[dict]:
    paths = []
    for path in outer_files():
        name = Path(path).name
        scoped = path.startswith("03_Evolution/03_Decisions/naming-consolidation/")
        if path in {"NAMING_INDEX.md", "NAMING_RECOVERY.md"} or (
            scoped and (name.startswith("digest-") or name == "NAMING_STATUS.md")
        ):
            paths.append(path)
    active = {"active_current_projection", "candidate_generated_view", "redirect_only"}
    history = {"historical_generated_view", "historical_snapshot"}
    inventory = []
    for path in sorted(paths):
        role = document_role(ROOT / path)
        if role in active:
            domain, reason = "active", f"头标声明 {role}"
        elif role in history:
            domain, reason = "history", f"头标声明 {role}，不再断言当下状态"
        else:
            domain = "unclassified"
            reason = "现场检测到状态结构但无 Document Role；Phase A 禁止改写该根文件"
        inventory.append({"path": path, "role": role, "domain": domain, "reason": reason})
    return inventory


def verify_external_sources(errors: dict[str, list[str]]) -> list[dict]:
    tracked = set(external_files())
    result = []
    for path in ("candidates.md", "handoff.md", "owner-decision.md"):
        present = path in tracked
        result.append({"path": f"naming-blackboard/{path}", "domain": "external", "present": present})
        if not present:
            errors["dangling_anchor"].append(f"外部运行时源缺失 naming-blackboard/{path}")
    return result


def verify_views(data: dict, errors: dict[str, list[str]]) -> None:
    status = STATUS.read_text(encoding="utf-8") if STATUS.is_file() else ""
    if len(status.splitlines()) > 90:
        errors["view_mismatch"].append("NAMING_STATUS.md 超过 90 行")
    expected = {
        claim["id"]: claim["render_path"]
        for claim in data["claims"] if claim.get("capability_packet_item")
    }
    rendered = {}
    current_layer = None
    for line in status.splitlines():
        heading = re.match(r"## (L[0-3])：", line)
        if heading:
            current_layer = heading.group(1)
        match = re.search(r"`([^`]+)`.*<!-- capability:(NMC-\d+) -->", line)
        if match:
            rendered[match.group(2)] = match.group(1)
        claim_match = re.search(r"<!-- claim:(NMC-\d+) -->", line)
        if claim_match:
            claim = next((item for item in data["claims"] if item["id"] == claim_match.group(1)), None)
            if claim and current_layer != expected_layer(claim):
                errors["view_mismatch"].append(
                    f"{claim['id']}: 入口位于 {current_layer}，应为 {expected_layer(claim)}"
                )
            if claim and claim["layer"] in {"L0", "L1"} and not re.search(r"\[[^\]]+@[^\]]+\]", line):
                errors["view_mismatch"].append(f"{claim['id']}: L0/L1 缺来源角色短标")
    if rendered != expected:
        errors["view_mismatch"].append(f"能力清单不等于 RECOVERY claim 集: {rendered} != {expected}")
    archive = ARCHIVE.read_text(encoding="utf-8") if ARCHIVE.is_file() else ""
    for bundle in data.get("bundles", []):
        if bundle["id"] not in archive or bundle["path_prefix"] not in archive:
            errors["view_mismatch"].append(f"archive-manifest 缺 {bundle['id']}")
    gaps = GAPS.read_text(encoding="utf-8") if GAPS.is_file() else ""
    for gap in data.get("gaps", []):
        if gap["id"] not in gaps:
            errors["view_mismatch"].append(f"gaps.md 缺 {gap['id']}")


def main() -> int:
    data = yaml.safe_load(LEDGER.read_text(encoding="utf-8"))
    errors = {key: [] for key in ERROR_KEYS}
    if data.get("canonical_state") is not False or data.get("document_role") != "proposed_traceability_index":
        errors["schema_error"].append("账本治理身份越界")
    verify_claims(data, errors)
    bundles = verify_coverage(data, errors)
    inventory = state_inventory()
    external = verify_external_sources(errors)
    verify_views(data, errors)
    unclassified = [item for item in inventory if item["domain"] == "unclassified"]
    verdict = "FAIL" if any(errors.values()) or unclassified else "PASS"
    print(json.dumps({
        "claims": len(data.get("claims", [])),
        "checks": {key: len(value) for key, value in errors.items()},
        "bundles": bundles,
        "state_inventory": inventory,
        "external_state_sources": external,
        "unclassified": len(unclassified),
        "verdict": verdict,
    }, ensure_ascii=False, indent=2))
    for key, values in errors.items():
        for value in values:
            print(f"ERROR {key}: {value}", file=sys.stderr)
    for item in inventory:
        print(f"STATE {item['domain']}: {item['path']} — {item['reason']}", file=sys.stderr)
    if unclassified:
        print("ERROR unclassified: 非空即不得判绿；需 Owner/Governance 授权后赋角色。", file=sys.stderr)
    return 1 if verdict == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
