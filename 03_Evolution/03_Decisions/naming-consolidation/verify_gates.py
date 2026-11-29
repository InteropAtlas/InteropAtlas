#!/usr/bin/env python3
"""Read-only renderer and evidence gates for the naming consolidation ledger.

This fixture deliberately does not import verify.py.  It freezes source bytes from
Git objects, renders a deterministic projection, and treats missing v8 evidence as
BLOCKED rather than silently filling it from paths, prose, actors, or bundle rows.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from copy import deepcopy
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEDGER_V1 = HERE / "naming-claims.yaml"
LEDGER_V2 = HERE / "naming-claims-v2.yaml"
LEDGER = LEDGER_V2
BLACKBOARD = ROOT / "naming-blackboard"
SERIALIZATION_VERSION = "naming-canonical-json-v0.1"
DERIVATION_VERSION = "exact-anchor-canonical-v0.2"
PARSER_CONTRACT = {
    "anchor": "exact normalized line occurrence",
    "line_endings": "LF",
    "unicode": "NFC",
    "whitespace": "preserve except line ending",
}
FACT_EXTRACT_SPEC = {
    "rule_id": DERIVATION_VERSION,
    "accepted_input": "one exact anchored source line",
    "payload": "NFC source line without line ending",
    "operator": "EXACT_ANCHOR",
}
SHA256_RE = re.compile(r"[0-9a-f]{64}")
REVISION_RE = re.compile(r"[0-9a-f]{40}")
OWNER_SOURCE_PATH_RE = re.compile(
    r"(?:^|/)(?:owner-decision\.md|[^/]*-owner-(?:preferences|review)[^/]*\.zh-CN\.md)$"
)
NOT_CONSOLIDABLE_REASONS = {
    "semantics_too_rich",
    "permission",
    "unsupported_format",
    "tooling_missing",
    "cost_cap",
}


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def hash_object(value: Any) -> str:
    return sha256_bytes(canonical_bytes(value))


def run_git(args: list[str], cwd: Path = ROOT, *, text: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=text,
    )


def git_text(args: list[str], cwd: Path = ROOT) -> str:
    return run_git(args, cwd=cwd).stdout.strip()


def git_lines(args: list[str], cwd: Path = ROOT) -> list[str]:
    output = git_text(args, cwd=cwd)
    return output.splitlines() if output else []


def git_blob(repo: Path, revision: str, path: str) -> bytes:
    return run_git(["show", f"{revision}:{path}"], cwd=repo, text=False).stdout


def normalize_anchor(value: str) -> str:
    value = unicodedata.normalize("NFKC", value.replace("\r\n", "\n").replace("\r", "\n"))
    value = re.sub(r"\\([\\`*_{}\[\]()#+\-.!>])", r"\1", value)
    return "\n".join(re.sub(r"\s+", " ", line.strip()) for line in value.split("\n"))


def nfc_line(value: str) -> str:
    return unicodedata.normalize("NFC", value.rstrip("\r\n"))


def protected_literals(value: str) -> list[str]:
    patterns = (
        r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])",
        r"\b(?:true|false|null)\b",
        r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b",
        r"`([^`]+)`",
    )
    found: list[str] = []
    for pattern in patterns:
        for match in re.findall(pattern, value, flags=re.IGNORECASE):
            if match not in found:
                found.append(match)
    return found


def load_v2_reference() -> dict[str, dict[str, Any]]:
    if not LEDGER_V2.exists():
        return {}
    data = yaml.safe_load(LEDGER_V2.read_bytes())
    if not isinstance(data, dict) or not isinstance(data.get("claims"), list):
        return {}
    return {
        str(claim.get("id")): claim
        for claim in data["claims"]
        if isinstance(claim, dict) and claim.get("id")
    }


def hydrate_legacy_fixture(data: dict[str, Any]) -> dict[str, Any]:
    """Attach v2 witnesses to legacy mutation fixtures without rewriting v1."""

    if str(data.get("schema_version")) != "0.2":
        return data
    reference = load_v2_reference()
    if not reference:
        return data
    hydrated = deepcopy(data)
    for claim in hydrated.get("claims", []):
        if not isinstance(claim, dict):
            continue
        witness = reference.get(str(claim.get("id")))
        if not witness:
            continue
        for field in ("statement_canonical", "statement_nl", "job", "event", "elicitation"):
            claim.setdefault(field, deepcopy(witness.get(field)))
    return hydrated


def expected_layer(claim: dict[str, Any]) -> str:
    if claim.get("superseded_by") and claim.get("reconstructability") == "in_repo":
        return "L3"
    if claim.get("decision_relevance") == "historical":
        return "L3"
    if claim.get("blocking") or claim.get("decision_relevance") == "current":
        return "L0"
    if claim.get("decision_relevance") == "active":
        return "L1"
    return "L2"


@dataclass
class Gate:
    name: str
    status: str = "PASS"
    codes: Counter = field(default_factory=Counter)
    details: list[str] = field(default_factory=list)

    def add(self, status: str, code: str, detail: str) -> None:
        priority = {"PASS": 0, "BLOCKED": 1, "FAIL": 2}
        if priority[status] > priority[self.status]:
            self.status = status
        self.codes[code] += 1
        self.details.append(detail)

    def as_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "codes": dict(sorted(self.codes.items())),
            "count": len(self.details),
            "details": self.details,
        }


class FrozenSnapshot:
    def __init__(self, data: dict[str, Any], gates: dict[str, Gate]) -> None:
        self.data = data
        self.gates = gates
        self.repositories = {"outer": ROOT, "naming-blackboard": BLACKBOARD}
        self.snapshot_sources = self._load_snapshot_sources()
        self.blobs: dict[tuple[str, str, str], bytes] = {}

    def _load_snapshot_sources(self) -> dict[str, dict[str, str]]:
        raw_sources = self.data.get("snapshot_source")
        if not isinstance(raw_sources, list):
            self.gates["structure"].add(
                "BLOCKED", "BLOCKED_SNAPSHOT_SOURCE", "snapshot_source 必须是来源列表"
            )
            return {}
        sources: dict[str, dict[str, str]] = {}
        for item in raw_sources:
            if not isinstance(item, dict):
                self.gates["structure"].add(
                    "BLOCKED", "BLOCKED_SNAPSHOT_SOURCE", "snapshot_source 条目必须是对象"
                )
                continue
            source_id = str(item.get("source_id", ""))
            revision = str(item.get("resolved_revision", ""))
            root_hash = str(item.get("root_hash", ""))
            repo = self.repositories.get(source_id)
            if repo is None or not repo.is_dir():
                self.gates["dangling_anchor"].add(
                    "FAIL", "DANGLING_SOURCE_REPOSITORY", f"snapshot_source: {source_id!r} 不存在"
                )
                continue
            if not REVISION_RE.fullmatch(revision):
                self.gates["structure"].add(
                    "BLOCKED", "BLOCKED_IMMUTABLE_REVISION", f"snapshot_source: {source_id} revision 无效"
                )
                continue
            ancestor = subprocess.run(
                ["git", "merge-base", "--is-ancestor", revision, "HEAD"],
                cwd=repo,
                check=False,
                capture_output=True,
            ).returncode
            if ancestor != 0:
                self.gates["structure"].add(
                    "BLOCKED",
                    "BLOCKED_SNAPSHOT_NOT_ANCESTOR",
                    f"snapshot_source: {source_id}@{revision} 不是 HEAD 祖先",
                )
                continue
            try:
                actual_root_hash = git_text(["rev-parse", f"{revision}^{{tree}}"], repo)
            except subprocess.CalledProcessError:
                self.gates["dangling_anchor"].add(
                    "FAIL", "DANGLING_SOURCE_REVISION", f"snapshot_source: {source_id}@{revision} 不存在"
                )
                continue
            if root_hash != actual_root_hash:
                self.gates["hash_mismatch"].add(
                    "FAIL",
                    "SNAPSHOT_ROOT_HASH_MISMATCH",
                    f"snapshot_source: {source_id} {root_hash} != {actual_root_hash}",
                )
            sources[source_id] = {
                "resolved_revision": revision,
                "root_hash": root_hash,
                "observed_at": str(item.get("observed_at", "")),
                "resolver_version": str(item.get("resolver_version", "")),
            }
        return sources

    def _freshness_state(self, repo: Path, revision: str, path: str, pinned: bytes) -> str:
        try:
            head = git_blob(repo, "HEAD", path)
        except subprocess.CalledProcessError:
            head = b""
        try:
            working_tree = (repo / path).read_bytes()
        except OSError:
            working_tree = b""
        if pinned == head == working_tree:
            return "current"
        if pinned != head and head == working_tree:
            return "stale_at_head"
        if pinned == head and head != working_tree:
            return "working_tree_drift"
        if pinned == working_tree and pinned != head:
            return "head_drift_worktree_matches_snapshot"
        return "stale_at_head_and_working_tree_drift"

    def source_blob(
        self, claim: dict[str, Any], source: dict[str, Any]
    ) -> tuple[bytes | None, str | None, str | None]:
        claim_id = str(claim.get("id", "<missing>"))
        repository = source.get("source_repo")
        raw_path = str(source.get("path", ""))
        if repository == "naming-blackboard":
            path = raw_path.removeprefix("naming-blackboard/")
        elif repository == "outer":
            path = raw_path
        else:
            self.gates["dangling_anchor"].add(
                "FAIL", "DANGLING_SOURCE_REPOSITORY", f"{claim_id}: 未知 source_repo={repository!r}"
            )
            return None, None, None

        snapshot_source = self.snapshot_sources.get(str(repository))
        if snapshot_source is None:
            self.gates["structure"].add(
                "BLOCKED", "BLOCKED_SNAPSHOT_SOURCE", f"{claim_id}: 缺 {repository} snapshot_source"
            )
            return None, None, None
        revision = snapshot_source["resolved_revision"]
        declared_revision = str(source.get("source_revision", ""))
        if not REVISION_RE.fullmatch(declared_revision) or declared_revision != revision:
            self.gates["structure"].add(
                "BLOCKED",
                "BLOCKED_IMMUTABLE_REVISION",
                f"{claim_id}: source_revision={declared_revision!r} 未绑定 snapshot_source={revision}",
            )
            return None, None, None
        repo = self.repositories[str(repository)]

        key = (repository, revision, path)
        if key not in self.blobs:
            try:
                self.blobs[key] = git_blob(repo, revision, path)
            except subprocess.CalledProcessError:
                self.gates["dangling_anchor"].add(
                    "FAIL", "DANGLING_SOURCE_PATH", f"{claim_id}: {repository}@{revision}:{path} 不存在"
                )
                return None, None, None
        freshness_state = self._freshness_state(repo, revision, path, self.blobs[key])
        declared_freshness = claim.get("freshness_state")
        if declared_freshness != freshness_state:
            self.gates["structure"].add(
                "BLOCKED",
                "BLOCKED_FRESHNESS_STATE_MISMATCH",
                f"{claim_id}: freshness_state={declared_freshness!r}，三向实测={freshness_state}",
            )
        if freshness_state != "current" and (
            claim.get("decay_class") == "volatile"
            or claim.get("decision_relevance") in {"current", "active"}
        ):
            self.gates["structure"].add(
                "BLOCKED",
                "BLOCKED_STALE_CURRENT_ASSERTION",
                f"{claim_id}: {repository}@{revision}:{path} 当前状态={freshness_state}",
            )
        return self.blobs[key], revision, freshness_state

    def manifest(self, ledger_sha256: str) -> dict[str, Any]:
        sources = [
            {
                "repository": repository,
                "revision": revision,
                "path": path,
                "sha256": sha256_bytes(blob),
            }
            for (repository, revision, path), blob in sorted(self.blobs.items())
        ]
        return {
            "ledger_path": str(LEDGER.relative_to(ROOT)),
            "ledger_sha256": ledger_sha256,
            "snapshot_sources": {
                source_id: {
                    "resolved_revision": source["resolved_revision"],
                    "root_hash": source["root_hash"],
                }
                for source_id, source in sorted(self.snapshot_sources.items())
            },
            "sources": sources,
        }


def validate_anchor(
    claim: dict[str, Any], snapshot: FrozenSnapshot, gates: dict[str, Gate]
) -> tuple[dict[str, Any] | None, str | None]:
    claim_id = str(claim.get("id", "<missing>"))
    source = claim.get("source")
    if not isinstance(source, dict):
        gates["structure"].add("BLOCKED", "BLOCKED_SOURCE_SET", f"{claim_id}: source 不是对象")
        return None, None
    blob, revision, freshness_state = snapshot.source_blob(claim, source)
    if blob is None or revision is None or freshness_state is None:
        return None, None
    try:
        text = blob.decode("utf-8")
    except UnicodeDecodeError:
        gates["dangling_anchor"].add("FAIL", "SOURCE_DECODE_ERROR", f"{claim_id}: 来源不是 UTF-8")
        return None, None
    quote = normalize_anchor(str(source.get("anchor_quote", "")))
    matches = [
        number
        for number, line in enumerate(text.splitlines(), 1)
        if normalize_anchor(line) == quote
    ]
    occurrence = source.get("anchor_occurrence", 1)
    if not isinstance(occurrence, int) or occurrence < 1 or len(matches) < occurrence:
        gates["dangling_anchor"].add(
            "FAIL", "DANGLING_ANCHOR", f"{claim_id}: 锚定引文第 {occurrence!r} 次不存在"
        )
        return None, None
    actual_line = matches[occurrence - 1]
    declared = re.fullmatch(r"L(\d+)", str(source.get("line_anchor", "")))
    if not declared or abs(actual_line - int(declared.group(1))) > 3:
        gates["dangling_anchor"].add(
            "FAIL",
            "DANGLING_LINE_ANCHOR",
            f"{claim_id}: {source.get('line_anchor')} 与冻结快照 L{actual_line} 超出 ±3",
        )
    actual_span_hash = sha256_bytes(quote.encode("utf-8"))
    declared_hash = source.get("sha256")
    if declared_hash != actual_span_hash:
        gates["hash_mismatch"].add(
            "FAIL", "ANCHOR_HASH_MISMATCH", f"{claim_id}: {declared_hash} != {actual_span_hash}"
        )
    exact_line = nfc_line(text.splitlines()[actual_line - 1])
    source_id = f"{source.get('source_repo')}:{source.get('path')}"
    fact_record_id = "fact:" + hash_object(
        {
            "source_id": source_id,
            "revision": revision,
            "line": actual_line,
            "payload": exact_line,
            "rule_id": DERIVATION_VERSION,
        }
    )
    source_projection = {
        "source_id": source_id,
        "revision": revision,
        "path": source.get("path"),
        "selector": f"line:{actual_line}",
        "anchor_occurrence": occurrence,
        "span_sha256": actual_span_hash,
        "source_sha256": sha256_bytes(blob),
        "freshness_state": freshness_state,
        "observation_provenance": source.get("observation_provenance")
        or claim.get("observation_provenance"),
        "elicitation": source.get("elicitation") or claim.get("elicitation"),
    }
    fact_record = {
        "fact_record_id": fact_record_id,
        "extractor_rule_id": DERIVATION_VERSION,
        "source_id": source_id,
        "revision": revision,
        "selector": f"line:{actual_line}",
        "span_sha256": actual_span_hash,
        "canonical_payload": exact_line,
    }
    return source_projection, fact_record


def validate_conflicts(data: dict[str, Any], gate: Gate) -> None:
    claims = data.get("claims", [])
    by_id = {claim.get("id"): claim for claim in claims if isinstance(claim, dict)}
    for claim in claims:
        claim_id = claim.get("id")
        for other_id in claim.get("conflict_with", []):
            other = by_id.get(other_id)
            if other is None:
                gate.add("FAIL", "CONFLICT_TARGET_MISSING", f"{claim_id}: 冲突目标不存在 {other_id}")
            elif claim_id not in other.get("conflict_with", []):
                gate.add("FAIL", "ASYMMETRIC_CONFLICT", f"{claim_id} -> {other_id} 非对称")

        superseded_by = claim.get("superseded_by")
        if not superseded_by:
            continue
        if not isinstance(superseded_by, str) or not superseded_by.startswith("NMC-"):
            continue
        successor = by_id.get(superseded_by)
        if successor is None:
            gate.add(
                "FAIL",
                "SUPERSESSION_TARGET_MISSING",
                f"{claim_id}: superseded_by 目标不存在 {superseded_by}",
            )
            continue
        if superseded_by not in claim.get("conflict_with", []):
            gate.add(
                "FAIL",
                "SUPERSESSION_CONFLICT_LINK_MISSING",
                f"{claim_id}: superseded_by={superseded_by} 却未保留 conflict_with 关系",
            )
        current_tier = claim.get("authority_tier")
        successor_tier = successor.get("authority_tier")
        if not isinstance(current_tier, int) or not isinstance(successor_tier, int):
            gate.add(
                "FAIL",
                "AUTHORITY_TIER_INVALID",
                f"{claim_id} -> {superseded_by}: authority_tier 必须为整数",
            )
        elif successor_tier > current_tier:
            gate.add(
                "FAIL",
                "AUTHORITY_INVERTED_SUPERSESSION",
                f"{claim_id}(tier={current_tier}) 不得被更低权威 {superseded_by}(tier={successor_tier}) 覆盖",
            )


def validate_evidence(claim: dict[str, Any], gate: Gate) -> None:
    claim_id = claim.get("id", "<missing>")
    if claim.get("layer") == "L0" and not (
        claim.get("evidence_state") in {"verified_in_repo", "verified_external_revision"}
        and claim.get("assertion_mode") in {"fact", "conditional"}
    ):
        gate.add("FAIL", "EVIDENCE_MASQUERADE_L0", f"{claim_id}: 未验证证据进入 L0")
    if claim.get("evidence_state") == "external_unread" and (
        claim.get("layer") == "L0" or claim.get("assertion_mode") == "fact"
    ):
        gate.add("FAIL", "EVIDENCE_MASQUERADE_UNREAD", f"{claim_id}: external_unread 冒充事实")
    if claim.get("authority_role") == "primary_source" and claim.get("authority_tier", 99) > 3:
        gate.add("FAIL", "EVIDENCE_MASQUERADE_AUTHORITY", f"{claim_id}: primary_source 权威级过低")
    if claim.get("claim_type") == "owner_explicit":
        source = claim.get("source")
        source_path = str(source.get("path", "")) if isinstance(source, dict) else ""
        if claim.get("inference_type") == "controller_inference":
            gate.add(
                "FAIL",
                "EVIDENCE_MASQUERADE_OWNER_INFERENCE",
                f"{claim_id}: controller_inference 不得标为 owner_explicit",
            )
        if claim.get("authority_role") != "owner_explicit":
            gate.add(
                "FAIL",
                "EVIDENCE_MASQUERADE_OWNER_ROLE",
                f"{claim_id}: owner_explicit 缺 authority_role=owner_explicit",
            )
        if claim.get("source_of_truth_class") != "owner_record":
            gate.add(
                "FAIL",
                "EVIDENCE_MASQUERADE_OWNER_SOURCE_CLASS",
                f"{claim_id}: owner_explicit 缺 source_of_truth_class=owner_record",
            )
        if not OWNER_SOURCE_PATH_RE.search(source_path):
            gate.add(
                "FAIL",
                "EVIDENCE_MASQUERADE_OWNER_SOURCE_PATH",
                f"{claim_id}: {source_path or '<missing>'} 不是已识别的 Owner 一手材料路径",
            )


def validate_dispositions(data: dict[str, Any], gate: Gate) -> None:
    gaps = {
        gap.get("id"): gap
        for gap in data.get("gaps", [])
        if isinstance(gap, dict) and isinstance(gap.get("id"), str)
    }
    outstanding = {
        item.get("id"): item
        for item in data.get("outstanding", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
    for claim in data.get("claims", []):
        if not isinstance(claim, dict):
            continue
        disposition = claim.get("disposition")
        operator = disposition.get("operator") if isinstance(disposition, dict) else disposition
        if operator != "not_consolidable":
            continue

        claim_id = claim.get("id", "<missing>")
        if not isinstance(disposition, dict):
            gate.add(
                "FAIL",
                "NOT_CONSOLIDABLE_UNSTRUCTURED",
                f"{claim_id}: not_consolidable 必须是结构化处置记录，不能只填枚举字符串",
            )
            continue
        if not isinstance(claim.get("scope"), str) or not claim["scope"].strip():
            gate.add("FAIL", "NOT_CONSOLIDABLE_SCOPE_MISSING", f"{claim_id}: 缺明确 scope")
        reason_code = disposition.get("reason_code")
        if reason_code not in NOT_CONSOLIDABLE_REASONS:
            gate.add(
                "FAIL",
                "NOT_CONSOLIDABLE_REASON_INVALID",
                f"{claim_id}: reason_code={reason_code!r} 不在 v8 闭集",
            )
        if not SHA256_RE.fullmatch(str(disposition.get("content_sha256", ""))):
            gate.add(
                "FAIL", "NOT_CONSOLIDABLE_CONTENT_HASH_MISSING", f"{claim_id}: 缺被读取内容 sha256"
            )
        inspected_ranges = disposition.get("inspected_ranges")
        if not isinstance(inspected_ranges, list) or not inspected_ranges or not all(
            isinstance(selector, str) and selector.strip() for selector in inspected_ranges
        ):
            gate.add(
                "FAIL",
                "NOT_CONSOLIDABLE_INSPECTED_RANGE_MISSING",
                f"{claim_id}: 缺非空 inspected_ranges",
            )
        reason_evidence = disposition.get("reason_evidence")
        evidence_valid = (
            isinstance(reason_evidence, dict)
            and isinstance(reason_evidence.get("predicate"), str)
            and bool(reason_evidence["predicate"].strip())
            and isinstance(reason_evidence.get("checker_version_or_reviewer"), str)
            and bool(reason_evidence["checker_version_or_reviewer"].strip())
            and bool(SHA256_RE.fullmatch(str(reason_evidence.get("evidence_hash", ""))))
        )
        if not evidence_valid:
            gate.add(
                "FAIL",
                "NOT_CONSOLIDABLE_REASON_EVIDENCE_MISSING",
                f"{claim_id}: 缺可机检 reason_evidence",
            )

        gap_id = disposition.get("gap_id")
        outstanding_id = disposition.get("outstanding_id")
        gap_open = gap_id in gaps and gaps[gap_id].get("status") in {"open", "outstanding", "blocked"}
        outstanding_open = (
            outstanding_id in outstanding
            and outstanding[outstanding_id].get("status") in {"open", "outstanding", "blocked"}
        )
        if not gap_open and not outstanding_open:
            gate.add(
                "FAIL",
                "NOT_CONSOLIDABLE_CLOSURE_MISSING",
                f"{claim_id}: 必须引用 open GAP 或仍 outstanding 的闭包记录",
            )


def validate_provenance(
    claim_id: str,
    claim: dict[str, Any],
    source_projection: dict[str, Any],
    gates: dict[str, Gate],
) -> None:
    job = claim.get("job")
    event = claim.get("event")
    if not isinstance(job, dict) or not job:
        gates["provenance"].add(
            "BLOCKED", "BLOCKED_PROVENANCE_JOB_MISSING", f"{claim_id}: 缺 git 可证实 job"
        )
    if not isinstance(event, dict) or not event:
        gates["provenance"].add(
            "BLOCKED", "BLOCKED_PROVENANCE_EVENT_MISSING", f"{claim_id}: 缺 git 可证实 event"
        )
    if isinstance(job, dict) and isinstance(event, dict):
        job_commit = job.get("commit")
        event_commit = event.get("commit")
        if not isinstance(job_commit, str) or not REVISION_RE.fullmatch(job_commit):
            gates["provenance"].add(
                "FAIL", "PROVENANCE_JOB_COMMIT_INVALID", f"{claim_id}: job.commit 非 40 位 git hash"
            )
        if event_commit != job_commit:
            gates["provenance"].add(
                "FAIL", "PROVENANCE_COMMIT_MISMATCH", f"{claim_id}: job/event commit 不一致"
            )
        event_id = event.get("event_id")
        if not isinstance(event_id, str) or not event_id:
            gates["provenance"].add(
                "FAIL", "PROVENANCE_EVENT_ID_MISSING", f"{claim_id}: event_id 为空"
            )
        if job.get("kind") == "git_source_introduction_commit":
            gates["derived_closure"].add(
                "BLOCKED",
                "BLOCKED_ORIGIN_EXECUTION_JOB_UNRECONSTRUCTABLE",
                f"{claim_id}: git 只能证明引入 commit，不能重建原始执行 job/root",
            )

    elicitation = claim.get("elicitation") or source_projection.get("elicitation")
    if not isinstance(elicitation, dict):
        gates["elicitation"].add(
            "BLOCKED", "BLOCKED_UNPROVEN_ELICITATION", f"{claim_id}: 缺 elicitation intake"
        )
        gates["display_evidence"].add(
            "BLOCKED", "BLOCKED_UNPROVEN_ELICITATION", f"{claim_id}: 缺展示 hash/no-display receipt"
        )
        return
    status = elicitation.get("status")
    if status in {"unknown", "unreconstructable"}:
        gates["elicitation"].add(
            "BLOCKED",
            "BLOCKED_ELICITATION_UNRECONSTRUCTABLE",
            f"{claim_id}: 历史材料无法重建是否受既有发布物诱发",
        )
        gates["display_evidence"].add(
            "BLOCKED",
            "BLOCKED_ELICITATION_UNRECONSTRUCTABLE",
            f"{claim_id}: 无历史 presentation/no-display witness",
        )
        return
    if status not in {"spontaneous", "elicited"}:
        gates["elicitation"].add(
            "FAIL", "ELICITATION_STATUS_INVALID", f"{claim_id}: 未知 status={status!r}"
        )
        return
    witness = elicitation.get("intake_witness")
    if not isinstance(witness, dict):
        gates["elicitation"].add(
            "FAIL", "ELICITATION_WITNESS_MISSING", f"{claim_id}: 已断言 {status} 但无 intake witness"
        )
        return
    witness_hash = witness.get("record_sha256")
    if not isinstance(witness_hash, str) or not SHA256_RE.fullmatch(witness_hash):
        gates["elicitation"].add(
            "FAIL", "ELICITATION_WITNESS_INVALID", f"{claim_id}: intake witness hash 无效"
        )


def render_statement(
    claim: dict[str, Any], fact_record: dict[str, Any] | None, gate: Gate
) -> dict[str, Any] | None:
    claim_id = claim.get("id", "<missing>")
    if fact_record is None:
        gate.add("BLOCKED", "BLOCKED_FACT_EXTRACTION", f"{claim_id}: 无可用冻结 fact record")
        return None
    payload = fact_record["canonical_payload"]
    return {
        "derivation_version": DERIVATION_VERSION,
        "anchor_fact_refs": [fact_record["fact_record_id"]],
        "operator": "EXACT_ANCHOR",
        "observed_scope": [],
        "exposure_dependency": [],
        "proposition_ast": {
            "operator": "EXACT_ANCHOR",
            "fact_record_id": fact_record["fact_record_id"],
            "canonical_sentence": payload,
            "protected_literals": protected_literals(payload),
        },
    }


def validate_statement_binding(
    claim: dict[str, Any],
    derived: dict[str, Any] | None,
    fact_gate: Gate,
    semantic_gate: Gate,
) -> None:
    claim_id = str(claim.get("id", "<missing>"))
    declared = claim.get("statement_canonical")
    if declared is None:
        fact_gate.add(
            "BLOCKED",
            "BLOCKED_STATEMENT_CANONICAL_MISSING",
            f"{claim_id}: 缺 statement_canonical",
        )
    elif derived is not None and declared != derived:
        fact_gate.add(
            "FAIL",
            "STATEMENT_CANONICAL_MISMATCH",
            f"{claim_id}: statement_canonical 与冻结 anchor 机械重导不一致",
        )

    statement_nl = claim.get("statement_nl")
    if not isinstance(statement_nl, dict):
        fact_gate.add("BLOCKED", "BLOCKED_STATEMENT_NL_MISSING", f"{claim_id}: 缺 statement_nl")
        return
    text = statement_nl.get("text")
    text_hash = statement_nl.get("text_sha256")
    if not isinstance(text, str):
        fact_gate.add("FAIL", "STATEMENT_NL_TEXT_INVALID", f"{claim_id}: statement_nl.text 非字符串")
        return
    actual_hash = sha256_bytes(unicodedata.normalize("NFC", text).encode("utf-8"))
    if text_hash != actual_hash:
        fact_gate.add(
            "FAIL", "STATEMENT_NL_HASH_MISMATCH", f"{claim_id}: statement_nl.text_sha256 不匹配"
        )
    legacy_statement = claim.get("statement")
    if legacy_statement != text:
        fact_gate.add(
            "FAIL",
            "STATEMENT_NL_ALIAS_MISMATCH",
            f"{claim_id}: legacy statement 与冻结 statement_nl.text 不一致",
        )
    bound_literals = statement_nl.get("bound_literals")
    if not isinstance(bound_literals, list):
        fact_gate.add(
            "BLOCKED", "BLOCKED_LITERAL_BINDINGS_MISSING", f"{claim_id}: 缺 bound_literals"
        )
    else:
        missing = [literal for literal in bound_literals if literal not in text]
        if missing:
            fact_gate.add(
                "FAIL",
                "PROTECTED_LITERAL_MISMATCH",
                f"{claim_id}: statement_nl 丢失受保护字面量 {missing}",
            )
    if not statement_nl.get("semantic_review_id"):
        semantic_gate.add(
            "BLOCKED",
            "BLOCKED_STATEMENT_NL_SEMANTIC_REVIEW",
            f"{claim_id}: 无独立 T07 双向蕴含 witness",
        )


def render_claim(
    claim: dict[str, Any], snapshot: FrozenSnapshot, gates: dict[str, Gate]
) -> dict[str, Any]:
    claim_id = str(claim.get("id", "<missing>"))
    validate_evidence(claim, gates["evidence_masquerade"])
    source_projection, fact_record = validate_anchor(claim, snapshot, gates)
    source_set = [source_projection] if source_projection else []
    if source_projection:
        validate_provenance(claim_id, claim, source_projection, gates)
    statement_canonical = render_statement(claim, fact_record, gates["renderer"])
    validate_statement_binding(
        claim,
        statement_canonical,
        gates["fact_reversal"],
        gates["semantic_review"],
    )
    scope = claim.get("scope")
    scope_hash = sha256_bytes(unicodedata.normalize("NFC", scope).encode("utf-8")) if isinstance(scope, str) else None
    projection = {
        "claim_id": claim_id,
        "statement_canonical": statement_canonical,
        "claim_type": claim.get("claim_type"),
        "assertion_mode": claim.get("assertion_mode"),
        "authority_tier": claim.get("authority_tier"),
        "expected_layer": expected_layer(claim),
        "protection_class": claim.get("protection_class"),
        "blocking": claim.get("blocking"),
        "owner_blocking": claim.get("owner_blocking"),
        "requires_owner": claim.get("requires_owner"),
        "is_stop_condition": claim.get("is_stop_condition"),
        "recovery_entry": claim.get("recovery_entry"),
        "evidence_state": claim.get("evidence_state"),
        "freshness_state": (
            source_projection.get("freshness_state")
            if source_projection
            else claim.get("freshness_state")
        ),
        "inference_type": claim.get("inference_type"),
        "scope_sha256": scope_hash,
        "exception_set": sorted(claim.get("exception_set", [])),
        "falsifier_set": sorted(claim.get("falsifier_set", [])),
        "conflict_with": sorted(claim.get("conflict_with", [])),
        "source_set": source_set,
        "support_set": sorted(claim.get("support_set", [])),
        "counterexample_set": sorted(claim.get("counterexample_set", [])),
        "abstraction_floor": claim.get("abstraction_floor"),
        "retrieval_policy": claim.get("retrieval_policy"),
        "disposition": claim.get("disposition"),
        "predecessor_claim_version_id": claim.get("predecessor_claim_version_id"),
    }
    missing_contract_fields = [
        key
        for key in (
            "protection_class",
            "is_stop_condition",
            "freshness_state",
            "inference_type",
            "retrieval_policy",
            "disposition",
        )
        if projection[key] is None
    ]
    if missing_contract_fields:
        gates["structure"].add(
            "BLOCKED",
            "BLOCKED_SCHEMA_0_3",
            f"{claim_id}: canonical projection 缺 {missing_contract_fields}",
        )
    return projection


def enumerate_bundle_members(bundle: dict[str, Any], outer: list[str], external: list[str]) -> list[str]:
    members = external if bundle.get("repository") == "naming-blackboard" else outer
    prefix = str(bundle.get("path_prefix", ""))
    if prefix == ".":
        return members
    return [path for path in members if path.startswith(prefix)]


def validate_orphans(data: dict[str, Any], gate: Gate) -> list[dict[str, Any]]:
    outer = git_lines(["ls-files"])
    external = git_lines(["ls-files"], BLACKBOARD) if BLACKBOARD.is_dir() else []
    claim_coverage: defaultdict[tuple[str, str], list[str]] = defaultdict(list)
    for claim in data.get("claims", []):
        source = claim.get("source", {})
        repository = source.get("source_repo")
        path = str(source.get("path", ""))
        if repository == "naming-blackboard":
            path = path.removeprefix("naming-blackboard/")
        claim_coverage[(repository, path)].append(str(claim.get("id")))
    reports = []
    for bundle in data.get("bundles", []):
        members = enumerate_bundle_members(bundle, outer, external)
        repository = bundle.get("repository")
        uncovered = [path for path in members if not claim_coverage[(repository, path)]]
        reports.append(
            {
                "bundle_id": bundle.get("id"),
                "repository": repository,
                "enumerated_members": len(members),
                "claim_covered_members": len(members) - len(uncovered),
                "orphan_members": len(uncovered),
                "orphan_paths": uncovered,
            }
        )
        if not members:
            gate.add(
                "BLOCKED", "BLOCKED_EMPTY_BUNDLE_ENUMERATION", f"{bundle.get('id')}: git ls-files 无成员"
            )
        for path in uncovered:
            gate.add(
                "BLOCKED",
                "BLOCKED_ORPHAN_FILE",
                f"{repository}:{path} 仅被 bundle 自登记，未被 Claim 或逐文件证据覆盖",
            )
    return reports


def document_role(path: Path) -> str | None:
    try:
        head = "\n".join(path.read_text(encoding="utf-8").splitlines()[:12])
    except (OSError, UnicodeDecodeError):
        return None
    match = re.search(r"Document Role:\s*([a-z_]+)", head)
    return match.group(1) if match else None


def validate_state_domains(gate: Gate) -> list[dict[str, Any]]:
    active = {"active_current_projection", "candidate_generated_view", "redirect_only"}
    history = {"historical_generated_view", "historical_snapshot"}
    inventory = []
    for relative in git_lines(["ls-files"]):
        name = Path(relative).name
        scoped = relative.startswith("03_Evolution/03_Decisions/naming-consolidation/")
        if relative not in {"NAMING_INDEX.md", "NAMING_RECOVERY.md"} and not (
            scoped and (name.startswith("digest-") or name == "NAMING_STATUS.md")
        ):
            continue
        role = document_role(ROOT / relative)
        if role in active:
            domain = "active"
        elif role in history:
            domain = "history"
        else:
            domain = "unclassified"
            gate.add(
                "BLOCKED",
                "BLOCKED_UNCLASSIFIED_DOMAIN",
                f"{relative}: 状态结构缺可识别 Document Role",
            )
        inventory.append({"path": relative, "role": role, "domain": domain})
    return inventory


def build_epoch_projection(
    data: dict[str, Any], manifest: dict[str, Any], claim_projections: list[dict[str, Any]], gates: dict[str, Gate]
) -> dict[str, Any]:
    fact_record_hashes = sorted(
        source["span_sha256"]
        for projection in claim_projections
        for source in projection["source_set"]
    )
    epoch = {
        "snapshot_id": "snapshot:" + hash_object(manifest),
        "issued_by": data.get("epoch_projection", {}).get("issued_by") if isinstance(data.get("epoch_projection"), dict) else None,
        "consolidation_derived": True,
        "published_artifact_ids": [],
        "published_artifact_registry_hash": None,
        "event_intake_registry_hash": None,
        "presentation_registry_hash": None,
        "derivation_closure_hash": None,
        "input_manifest_sha256": hash_object(manifest),
        "enumerator_artifact_hash": hash_object(
            {
                "outer": git_lines(["ls-files"]),
                "naming-blackboard": git_lines(["ls-files"], BLACKBOARD) if BLACKBOARD.is_dir() else [],
            }
        ),
        "parser_contract_hash": hash_object(PARSER_CONTRACT),
        "fact_extract_spec_hash": hash_object(FACT_EXTRACT_SPEC),
        "fact_record_set_hash": hash_object(fact_record_hashes),
        "schema_version": data.get("schema_version"),
        "canonical_serialization_version": SERIALIZATION_VERSION,
        "cost_contract_hash": None,
    }
    for field, code in (
        ("issued_by", "BLOCKED_IDENTITY_WITNESS"),
        ("published_artifact_registry_hash", "BLOCKED_UNPROVEN_INDEPENDENCE"),
        ("event_intake_registry_hash", "BLOCKED_UNPROVEN_ELICITATION"),
        ("presentation_registry_hash", "BLOCKED_UNPROVEN_ELICITATION"),
        ("derivation_closure_hash", "BLOCKED_UNPROVEN_INDEPENDENCE"),
        ("cost_contract_hash", "BLOCKED_COST_CONTRACT"),
    ):
        if epoch[field] is None:
            gates["epoch_projection"].add("BLOCKED", code, f"epoch_projection.{field} 未证明")
    if data.get("schema_version") != "0.3":
        gates["epoch_projection"].add(
            "BLOCKED", "BLOCKED_SCHEMA_0_3", f"账本 schema_version={data.get('schema_version')!r}，要求 0.3"
        )
    return epoch


def main() -> int:
    ledger_bytes = LEDGER.read_bytes()
    ledger_sha256 = sha256_bytes(ledger_bytes)
    data = yaml.safe_load(ledger_bytes)
    if not isinstance(data, dict):
        print(json.dumps({"verdict": "FAIL", "error": "ledger root 不是对象"}, ensure_ascii=False))
        return 1
    gates = {
        name: Gate(name)
        for name in (
            "dangling_anchor",
            "hash_mismatch",
            "asymmetric_conflict",
            "orphan_file",
            "evidence_masquerade",
            "unclassified_domain",
            "renderer",
            "fact_reversal",
            "semantic_review",
            "structure",
            "disposition",
            "provenance",
            "derived_closure",
            "elicitation",
            "display_evidence",
            "epoch_projection",
        )
    }
    data = hydrate_legacy_fixture(data)
    claims = data.get("claims", [])
    if not isinstance(claims, list):
        gates["structure"].add("FAIL", "SCHEMA_ERROR", "claims 不是列表")
        claims = []
    ids = [claim.get("id") for claim in claims if isinstance(claim, dict)]
    if None in ids or len(ids) != len(set(ids)):
        gates["structure"].add("FAIL", "SCHEMA_ERROR", "claim id 缺失或重复")

    validate_conflicts(data, gates["asymmetric_conflict"])
    validate_dispositions(data, gates["disposition"])
    snapshot = FrozenSnapshot(data, gates)
    claim_projections = [
        render_claim(claim, snapshot, gates)
        for claim in sorted(claims, key=lambda item: str(item.get("id", "")))
        if isinstance(claim, dict)
    ]
    manifest = snapshot.manifest(ledger_sha256)
    bundle_reports = validate_orphans(data, gates["orphan_file"])
    state_inventory = validate_state_domains(gates["unclassified_domain"])
    epoch_projection = build_epoch_projection(data, manifest, claim_projections, gates)
    epoch_projection_hash = hash_object(epoch_projection)
    canonical_projection_hash = hash_object(claim_projections)

    statuses = {name: gate.status for name, gate in gates.items()}
    if "FAIL" in statuses.values():
        verdict = "FAIL"
        exit_code = 1
    elif "BLOCKED" in statuses.values():
        verdict = "BLOCKED"
        exit_code = 2
    else:
        verdict = "PASS"
        exit_code = 0
    output = {
        "fixture": "naming-consolidation-readonly-renderer-v0.1",
        "verdict": verdict,
        "ledger_sha256": ledger_sha256,
        "canonical_projection_hash": canonical_projection_hash,
        "epoch_projection_hash": epoch_projection_hash,
        "input_manifest": manifest,
        "canonical_projection": claim_projections,
        "epoch_projection": epoch_projection,
        "gates": {name: gate.as_dict() for name, gate in gates.items()},
        "bundle_enumeration": bundle_reports,
        "state_inventory": state_inventory,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
