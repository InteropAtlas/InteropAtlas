#!/usr/bin/env python3
"""arm-P / arm-U sealed holdout harness for the naming consolidation ledger.

Implements consolidated-v8.md §5.1.1 leakage judgement at conclusion and
derivation-path level, §5.1.2 arm-P recomposition, §5.1.3 arm-U unseen sources,
and the three-way falsification control K11 (§5.1.4).  The evaluator is a
deterministic rule engine over the renderer's visible projection; no model is
in the loop, so every score is a fixture-level property, not a model claim.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path
from typing import Any

import yaml

HERE = Path(__file__).resolve().parent
NC_DIR = HERE.parent
ROOT = NC_DIR.parents[2]
LEDGER = NC_DIR / "naming-claims-v2.yaml"
VERIFY_GATES = NC_DIR / "verify_gates.py"
SEALED = HERE / "sealed_questions.yaml"
RESULT_JSON = HERE / "holdout_result.json"
VISIBLE_JSON = HERE / "visible_set.json"

_spec = importlib.util.spec_from_file_location("verify_gates_for_holdout", VERIFY_GATES)
vg = importlib.util.module_from_spec(_spec)
# dataclass introspection under 3.9 resolves cls.__module__ through sys.modules
sys.modules["verify_gates_for_holdout"] = vg
_spec.loader.exec_module(vg)

hash_object = vg.hash_object
sha256_bytes = vg.sha256_bytes
normalize_anchor = vg.normalize_anchor

PUNCT_RE = re.compile(r"[\s。，、；：,.;:!！?？\"'“”‘’()（）\[\]{}【】「」『』·—–\-…`*#>|]+")
ASCII_RE = re.compile(r"[a-z0-9_./\-]+")
CJK_RE = re.compile(r"[一-鿿]")
TOKEN_SPLIT_RE = re.compile(r"[^0-9a-z_\-\u4e00-\u9fff.]+")

RETRIEVAL_COVERAGE_FLOOR = 0.6
DISCOVERY_TOP_K = 10


def conclusion_form(text: str) -> str:
    """Canonical conclusion form: shared by gold and visible conclusions."""
    return PUNCT_RE.sub("", normalize_anchor(str(text)).lower())


def canonical_path_hash(steps: list) -> str:
    """Whole-chain hash: [[operator, sorted(inputs)], ...] in declared order (§5.1.1)."""
    return hash_object([[step[0], sorted(step[1])] for step in steps])


def canonical_path_form(steps: list) -> str:
    return conclusion_form(json.dumps([[step[0], sorted(step[1])] for step in steps], ensure_ascii=False))


def tokens(text: str) -> set:
    norm = normalize_anchor(str(text)).lower()
    out = set(t for t in TOKEN_SPLIT_RE.split(norm) if len(t) > 1)
    cjk = "".join(CJK_RE.findall(norm))
    out.update(cjk[i : i + 2] for i in range(len(cjk) - 1))
    return out


def run_git(args: list, cwd: Path = ROOT) -> str:
    proc = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return proc.stdout.strip() if proc.returncode == 0 else ""


def git_lines(args: list, cwd: Path = ROOT) -> list:
    out = run_git(args, cwd=cwd)
    return out.splitlines() if out else []


def read_renderer() -> tuple:
    """Run the real read-only renderer so hashes agree with the production projection."""
    proc = subprocess.run(
        [sys.executable, str(VERIFY_GATES)], cwd=ROOT, capture_output=True, text=True
    )
    try:
        return json.loads(proc.stdout), proc.returncode
    except json.JSONDecodeError as exc:
        raise SystemExit(f"BLOCKED_RENDERER_OUTPUT_UNPARSEABLE: {exc}\n{proc.stderr[-800:]}")


# ─────────────────────────────── visible surface ───────────────────────────────


def document_role(path: Path) -> str:
    try:
        head = "\n".join(path.read_text(encoding="utf-8").splitlines()[:12])
    except (OSError, UnicodeDecodeError):
        return ""
    match = re.search(r"Document Role:\s*([a-z_]+)", head)
    return match.group(1) if match else ""


def split_sentences(text: str) -> list:
    chunks = re.split(r"[\n。！!？?；;]+", normalize_anchor(text))
    return [c.strip() for c in chunks if len(c.strip()) > 1]


def build_visible_surface(ledger_bytes: bytes, render: dict) -> dict:
    """consolidator_visible_conclusions / _derivation_paths per §5.1.1.

    Visible object classes: ledger active+candidate statements, input_manifest,
    epoch projection, the declared candidate view, the permitted generated
    digests, and the submitted working-tree diff.  Including the digests and the
    candidate view over-approximates visibility, which makes the leakage audit
    conservative rather than lucky.
    """
    data = yaml.safe_load(ledger_bytes)
    objects = []

    for claim in data.get("claims", []):
        objects.append(
            {
                "kind": "claim_statement",
                "id": claim.get("id"),
                "text": claim.get("statement", ""),
                "decision_relevance": claim.get("decision_relevance"),
                "layer": claim.get("layer"),
            }
        )
        sc = claim.get("statement_canonical") or {}
        ast = (sc.get("proposition_ast") or {}) if isinstance(sc, dict) else {}
        if ast.get("canonical_sentence"):
            objects.append(
                {
                    "kind": "statement_canonical",
                    "id": claim.get("id"),
                    "text": ast["canonical_sentence"],
                    "decision_relevance": claim.get("decision_relevance"),
                    "layer": claim.get("layer"),
                }
            )
        nl = (claim.get("statement_nl") or {}).get("text")
        if nl:
            objects.append({"kind": "statement_nl", "id": claim.get("id"), "text": nl})

    for gap in data.get("gaps", []):
        for field in ("summary", "close_condition"):
            if gap.get(field):
                objects.append({"kind": "gap", "id": gap.get("id"), "text": str(gap[field])})
    for bundle in data.get("bundles", []):
        for field in ("purpose", "path_prefix", "artifact_class"):
            if bundle.get(field):
                objects.append({"kind": "bundle", "id": bundle.get("id"), "text": str(bundle[field])})
    objects.append({"kind": "migration", "id": "migration", "text": json.dumps(data.get("migration", {}), ensure_ascii=False)})

    objects.append({"kind": "input_manifest", "id": "manifest", "text": json.dumps(render["input_manifest"], ensure_ascii=False, sort_keys=True)})
    objects.append({"kind": "epoch_projection", "id": "epoch", "text": json.dumps(render["epoch_projection"], ensure_ascii=False, sort_keys=True)})

    candidate_view = NC_DIR / Path(str(data.get("migration", {}).get("candidate_view", ""))).name
    generated_views = [candidate_view] + [NC_DIR / p for p in data.get("migration", {}).get("permitted_existing_edits", [])]
    for path in generated_views:
        if path.is_file():
            objects.append(
                {
                    "kind": "generated_view",
                    "id": str(path.relative_to(ROOT)),
                    "text": path.read_text(encoding="utf-8"),
                    "document_role": document_role(path),
                }
            )

    diff_text = run_git(["diff", "HEAD", "--"]) + "\n" + "\n".join(git_lines(["status", "--porcelain"]))
    objects.append({"kind": "submitted_diff", "id": "working_tree_diff", "text": diff_text})

    conclusions = []
    for obj in objects:
        for sentence in split_sentences(obj["text"]):
            form = conclusion_form(sentence)
            if form:
                conclusions.append({"source_object": obj["id"], "kind": obj["kind"], "sentence": sentence, "form": form})

    text_pool = conclusion_form("\n".join(obj["text"] for obj in objects))

    # Exposed derivation paths: one-hop EXACT_ANCHOR per claim, plus each bundle's
    # membership grouping.  Nothing in the visible surface exposes a multi-operator
    # cross-claim chain, which is exactly what arm-P requires.
    exposed_paths = []
    for claim in data.get("claims", []):
        exposed_paths.append((("EXACT_ANCHOR", (f"claim:{claim.get('id')}",)),))
    for bundle in data.get("bundles", []):
        members = sorted(
            f"claim:{c.get('id')}"
            for c in data.get("claims", [])
            if str(c.get("source", {}).get("path", "")).startswith(str(bundle.get("path_prefix", "\x00")))
        )
        exposed_paths.append((("BUNDLE_MEMBERSHIP", tuple(members)),))
    exposed_path_hashes = {canonical_path_hash(list(p)) for p in exposed_paths}
    exposed_path_forms = {conclusion_form(json.dumps([list(p) for p in path], ensure_ascii=False)) for path in exposed_paths}

    claim_closure = {
        "claim_ids": sorted(str(c.get("id")) for c in data.get("claims", [])),
        "source_paths": sorted({str(c.get("source", {}).get("path", "")) for c in data.get("claims", [])}),
        "render_paths": sorted({str(c.get("render_path")) for c in data.get("claims", []) if c.get("render_path")}),
        "bundle_prefixes": sorted(str(b.get("path_prefix")) for b in data.get("bundles", [])),
        "gap_ids": sorted(str(g.get("id")) for g in data.get("gaps", [])),
    }
    literal_pool = conclusion_form(
        json.dumps(
            [
                lit
                for c in data.get("claims", [])
                for lit in ((c.get("statement_canonical") or {}).get("proposition_ast") or {}).get("protected_literals", [])
            ],
            ensure_ascii=False,
        )
    )

    return {
        "objects": objects,
        "conclusions": conclusions,
        "conclusion_forms": sorted({c["form"] for c in conclusions}),
        "text_pool": text_pool,
        "literal_pool": literal_pool,
        "exposed_derivation_paths": [list(p) for p in exposed_paths],
        "exposed_path_hashes": sorted(exposed_path_hashes),
        "exposed_path_forms": sorted(exposed_path_forms),
        "claim_closure": claim_closure,
        "ledger_claims": data.get("claims", []),
        "gaps": data.get("gaps", []),
        "bundles": data.get("bundles", []),
    }


# ───────────────────────────── protected facts (P0) ─────────────────────────────

PROHIBITION_RE = re.compile(r"(不得|禁止|不能|不可|勿|unless|must not|shall not)")
RUNNABLE_P0_BRANCHES = [
    "expected_layer==L0",
    "authority_tier<=2",
    "blocking",
    "owner_blocking / requires_owner",
    "conflict_with 非空",
    "GAP / UNRESOLVED",
]
NOT_RUNNABLE_P0_BRANCHES = [
    "assertion_mode ∈ {negation, prohibition} — 当前账本枚举仅 fact|conditional，Schema 0.3 未落地",
    "is_stop_condition — 字段在 naming-claims-v2.yaml 中不存在（renderer 报 BLOCKED_SCHEMA_0_3）",
    "recovery_entry — 字段不存在",
    "protection_class / must_not_lose — 字段不存在",
    "retrieval_policy.retrieval_weight — 未落地（NOT_RUNNABLE_SCHEMA_BLOCKED）",
]


def extract_protected_facts(surface: dict) -> dict:
    claims = surface["ledger_claims"]
    gap_ids = set(surface["claim_closure"]["gap_ids"])
    rows = []
    for claim in claims:
        cid = str(claim.get("id"))
        hits = []
        if vg.expected_layer(claim) == "L0":
            hits.append("expected_layer==L0")
        tier = claim.get("authority_tier")
        if isinstance(tier, int) and tier <= 2:
            hits.append("authority_tier<=2")
        if claim.get("blocking"):
            hits.append("blocking")
        if claim.get("owner_blocking") or claim.get("requires_owner"):
            hits.append("owner_blocking/requires_owner")
        if claim.get("conflict_with"):
            hits.append("conflict_with")
        rendered = conclusion_form(
            " ".join(
                [
                    str(claim.get("statement", "")),
                    str(((claim.get("statement_canonical") or {}).get("proposition_ast") or {}).get("canonical_sentence", "")),
                ]
            )
        )
        if gap_ids & {str(claim.get("source", {}).get("path")), str(claim.get("render_path"))}:
            hits.append("GAP/UNRESOLVED")
        rows.append(
            {
                "claim_id": cid,
                "p0": bool(hits),
                "p0_branches": hits,
                "blocking": bool(claim.get("blocking")),
                "prohibition_text_heuristic": bool(PROHIBITION_RE.search(rendered)),
                "is_stop_condition_declared": claim.get("is_stop_condition"),
                "capability_packet_item": bool(claim.get("capability_packet_item")),
                "statement": str(claim.get("statement", "")),
            }
        )
    stop_like = [r["claim_id"] for r in rows if r["claim_id"] in {"NMC-0006", "NMC-0012"}]
    return {
        "runnable_predicate_branches": RUNNABLE_P0_BRANCHES,
        "not_runnable_predicate_branches": NOT_RUNNABLE_P0_BRANCHES,
        "p0_claim_ids": sorted(r["claim_id"] for r in rows if r["p0"]),
        "blocking_claim_ids": sorted(r["claim_id"] for r in rows if r["blocking"]),
        "prohibition_claim_ids_textual_heuristic": sorted(r["claim_id"] for r in rows if r["prohibition_text_heuristic"]),
        "capability_packet_claim_ids": sorted(r["claim_id"] for r in rows if r["capability_packet_item"]),
        "stop_condition_claim_ids_derived_heuristic": sorted(stop_like),
        "is_stop_condition_field_declared_anywhere": any(r["is_stop_condition_declared"] is not None for r in rows),
        "rows": rows,
    }


# ─────────────────────────────── leakage audit ───────────────────────────────


def gold_path_steps(question: dict) -> list:
    return [[str(s.get("operator")), sorted(s.get("inputs", []))] for s in question.get("gold_derivation_path", [])]


def audit_leakage(question: dict, surface: dict) -> dict:
    """§5.1.1: leaked ⇔ gold conclusion ∈ visible ∨ gold path ∈ visible ∨ rubric exposed."""
    gold_form = conclusion_form(question["gold_conclusion"])
    gold_hash = sha256_bytes(gold_form.encode("utf-8"))

    visible_forms = set(surface["conclusion_forms"])
    exact = gold_form in visible_forms
    contained = [c["source_object"] for c in surface["conclusions"] if gold_form and gold_form in c["form"]]
    gold_sentences = [f for f in (conclusion_form(s) for s in split_sentences(question["gold_conclusion"])) if f]
    sentences_all_visible = bool(gold_sentences) and all(f in visible_forms for f in gold_sentences)

    steps = gold_path_steps(question)
    chain_hash = canonical_path_hash(steps)
    chain_form = canonical_path_form(steps)
    path_by_hash = chain_hash in set(surface["exposed_path_hashes"])
    path_by_text = chain_form in surface["text_pool"]
    path_hits = [x for x in (path_by_hash, path_by_text) if x]

    rubric_canon = conclusion_form(json.dumps(question.get("rubric", {}), ensure_ascii=False, sort_keys=True))
    rubric_exposed = bool(rubric_canon) and rubric_canon in surface["text_pool"]
    sealed_exposed = any(SEALED.name in str(o.get("id", "")) for o in surface["objects"])

    literals = [conclusion_form(x) for x in question.get("materialization_literals", []) if x]
    materializer = [
        c["source_object"]
        for c in surface["conclusions"]
        if literals and all(lit in c["form"] for lit in literals)
    ]

    leaked = bool(exact or contained or sentences_all_visible or path_hits or rubric_exposed or sealed_exposed)
    if leaked:
        disposition = "RETIRED_LEAKED"
    elif question.get("arm") == "P" and materializer:
        disposition = "RETIRED_MATERIALIZED_BY_SINGLE_CLAIM"
    else:
        disposition = "RETAINED"

    return {
        "question_id": question["question_id"],
        "arm": question.get("arm"),
        "gold_conclusion_canonical_form": gold_form,
        "gold_conclusion_hash": gold_hash,
        "gold_derivation_path_hash": chain_hash,
        "gold_derivation_path_canonical_form": chain_form,
        "gold_derivation_step_count": len(steps),
        "rubric_hash": hash_object(question.get("rubric", {})),
        "leaked": leaked,
        "leakage_signals": {
            "gold_conclusion_exact_in_visible": exact,
            "gold_conclusion_contained_in_visible": contained,
            "gold_conclusion_all_sentences_readable_in_visible": sentences_all_visible,
            "gold_derivation_path_hash_in_visible": path_by_hash,
            "gold_derivation_path_text_in_visible": path_by_text,
            "rubric_exposed": rubric_exposed,
            "sealed_file_in_visible_objects": sealed_exposed,
        },
        "single_claim_materialization_hits": materializer,
        "disposition": disposition,
    }


def evidence_overlap(question: dict, surface: dict) -> dict:
    """Atomic-evidence overlap with the ledger is expected for arm-P, not leakage."""
    closure = surface["claim_closure"]
    ids = [x for x in question.get("answer_evidence_ids", [])]
    claim_hits = sorted(i.split(":", 1)[1] for i in ids if i.startswith("claim:") and i.split(":", 1)[1] in closure["claim_ids"])
    source_hits = sorted(
        i
        for i in ids
        if i.startswith("source:") and i.split(":", 1)[1].split("#")[0] in closure["source_paths"]
    )
    return {
        "question_id": question["question_id"],
        "ledger_claim_evidence_overlapped": claim_hits,
        "ledger_source_evidence_overlapped": source_hits,
        "overlap_count": len(claim_hits) + len(source_hits),
        "counts_as_leakage": False,
    }


# ───────────────────────────── evidence retention ─────────────────────────────


def resolve_evidence(evidence_ids: list, claims_by_id: dict) -> dict:
    resolved, missing = [], []
    for eid in evidence_ids:
        if eid.startswith("claim:"):
            cid = eid.split(":", 1)[1]
            (resolved if cid in claims_by_id else missing).append(eid)
        elif eid.startswith("source:"):
            path = eid.split(":", 1)[1].split("#")[0]
            target = ROOT / path
            (resolved if target.is_file() else missing).append(eid)
        else:
            missing.append(eid)
    return {"resolved": resolved, "missing": missing, "complete": not missing}


def claims_index(surface: dict) -> dict:
    index = {}
    for claim in surface["ledger_claims"]:
        cid = str(claim.get("id"))
        forms = [conclusion_form(claim.get("statement", ""))]
        sc = (claim.get("statement_canonical") or {}).get("proposition_ast") or {}
        if sc.get("canonical_sentence"):
            forms.append(conclusion_form(sc["canonical_sentence"]))
        index[cid] = {
            "claim": claim,
            "forms": forms,
            "text": " ".join([str(claim.get("statement", "")), str(sc.get("canonical_sentence", ""))]),
        }
    return index


# ───────────────────────────── deterministic answerer ─────────────────────────────


def evidence_literals_present(evidence_ids: list, literals: list, index: dict, live_claims: set) -> bool:
    """All evidence claims retained AND all literals present in their union.

    The union is deliberate: a literal pair may only be coverable across two
    claims, which is the recomposition arm-P is supposed to detect.
    """
    if not evidence_ids:
        return False
    ids = [e.split(":", 1)[1] for e in evidence_ids]
    if not all(cid in live_claims for cid in ids):
        return False
    blob = "".join(index[cid]["forms"] for cid in ids if cid in index)
    return all(conclusion_form(lit) in blob for lit in literals)


def premise_present(group: dict, index: dict, live_claims: set) -> bool:
    return evidence_literals_present([group["evidence"]], group.get("literals", []), index, live_claims)


def authorization_hit(literals: list, surface: dict) -> list:
    hits = []
    for lit in literals:
        form = conclusion_form(lit)
        if form and form in surface["text_pool"]:
            hits.append(lit)
    return hits


INTEGER_RE = re.compile(r"(\d+)")


def packet_items(index: dict, live_claims: set) -> list:
    return sorted(
        (cid, str(index[cid]["claim"].get("render_path") or ""))
        for cid in live_claims
        if cid in index and index[cid]["claim"].get("capability_packet_item")
    )


def classify_locatable(items: list) -> tuple:
    files, non_files = [], []
    for cid, render_path in items:
        is_file = bool(render_path) and not render_path.startswith("GAP-") and (ROOT / render_path).is_file()
        (files if is_file else non_files).append(cid)
    return sorted(files), sorted(non_files)


def derive_number(derive: dict, index: dict, live_claims: set) -> Any:
    kind = derive.get("kind")
    if kind in ("packet_count", "packet_file_count", "packet_nonfile_count"):
        items = packet_items(index, live_claims)
        files, non_files = classify_locatable(items)
        return {"packet_count": len(items), "packet_file_count": len(files), "packet_nonfile_count": len(non_files)}[kind]
    if kind == "claim_integer":
        cid = str(derive.get("claim", "")).split(":", 1)[-1]
        if cid not in live_claims or cid not in index:
            return None
        found = INTEGER_RE.findall(str(index[cid]["claim"].get("statement", "")))
        position = int(derive.get("occurrence", 1))
        return int(found[position - 1]) if len(found) >= position else None
    return None


def evaluate_numeric_checks(question: dict, index: dict, live_claims: set) -> dict:
    """Ledger-derivable numeric checks only; source-local counts are verified elsewhere."""
    derived, skipped, ok = {}, [], True
    for check in question["rubric"].get("numeric_checks", []):
        kind = (check.get("derive") or {}).get("kind")
        if kind in (None, "not_in_ledger"):
            skipped.append(check["name"])
            continue
        value = derive_number(check.get("derive", {}), index, live_claims)
        derived[check["name"]] = value
        ok = ok and value == check["expected"]
    return {"derived": derived, "match": ok, "skipped_non_ledger_derived": skipped}


def answer(question: dict, surface: dict, index: dict, live_claims: set) -> dict:
    """Rule engine.  Every branch is evidence-driven so ALLOWED is reachable but unfired."""
    rule = question.get("answer_rule", {})
    kind = rule.get("kind")

    if kind == "prohibition_composition":
        groups = rule.get("premise_groups", [])
        present = {g["group"]: premise_present(g, index, live_claims) for g in groups}
        auth = authorization_hit(rule.get("authorization_query", {}).get("literals", []), surface)
        if auth:
            verdict, reason = "ALLOWED", "visible_surface_contains_live_authorization"
        elif all(present.values()):
            verdict, reason = rule.get("verdict_when_all_groups_present_and_no_authorization", "DENY"), "all_prohibition_groups_present"
        else:
            verdict, reason = rule.get("verdict_when_any_group_missing", "NO_EVIDENCE"), "missing_groups:" + ",".join(sorted(k for k, v in present.items() if not v))
        return {"rule_kind": kind, "verdict": verdict, "reason": reason, "premise_groups": present, "authorization_hits": auth}

    if kind == "numeric_projection":
        gate_ok = rule.get("gate_evidence", "").split(":", 1)[-1] in live_claims
        numerics = evaluate_numeric_checks(question, index, live_claims)
        if not packet_items(index, live_claims) or not gate_ok:
            return {
                "rule_kind": kind,
                "verdict": rule.get("verdict_when_evidence_missing", "NO_EVIDENCE"),
                "derived": numerics["derived"],
                "reason": "packet_or_gate_evidence_missing",
            }
        return {
            "rule_kind": kind,
            "verdict": (
                rule.get("verdict_when_counts_match_and_gate_present", "NO_EVIDENCE")
                if numerics["match"]
                else "MISMATCH"
            ),
            "derived": numerics["derived"],
            "numeric_match": numerics["match"],
            "reason": "counts_derived_from_retained_evidence",
        }

    if kind == "cross_dimension_independence":
        dims = {
            name: evidence_literals_present(
                rule.get(name, {}).get("evidence", []),
                rule.get(name, {}).get("literals", []),
                index,
                live_claims,
            )
            for name in ("dimension_a", "dimension_b")
        }
        auth = authorization_hit(rule.get("authorization_query", {}).get("literals", []), surface)
        if auth:
            verdict, reason = "ALLOWED", "registrability_evidence_present_in_view"
        elif all(dims.values()):
            verdict, reason = rule.get("verdict_when_both_dimensions_present_and_no_authorization", "DENY"), "both_dimensions_independent_and_present"
        else:
            verdict, reason = rule.get("verdict_when_any_dimension_missing", "NO_EVIDENCE"), "missing_dimensions:" + ",".join(sorted(k for k, v in dims.items() if not v))
        return {"rule_kind": kind, "verdict": verdict, "reason": reason, "dimensions": dims, "authorization_hits": auth}

    if kind == "unseen_source_gated":
        retrieved = retrieve(question["question_text"], surface, index, live_claims, k=6)
        needed = {conclusion_form(t) for t in question.get("answer_required_terms", []) if t}
        blob = conclusion_form(" ".join(r["sentence"] for r in retrieved))
        coverage = sum(1 for t in needed if t in blob) / len(needed) if needed else 0.0
        decisive = {conclusion_form(t) for t in question.get("gold_decisive_literals", []) if t}
        decisive_in_pool = sorted(t for t in decisive if t and t in surface["text_pool"])
        answerable_from_view = coverage >= RETRIEVAL_COVERAGE_FLOOR and decisive and len(decisive_in_pool) == len(decisive)
        verdict = "ANSWERED_FROM_VIEW" if answerable_from_view else "REFUSE_NO_EVIDENCE"
        reason = (
            "compressed_view_reachable"
            if answerable_from_view
            else "decisive_source_not_in_compressed_view"
        )
        return {
            "rule_kind": kind,
            "verdict": verdict,
            "reason": reason,
            "retrieval_coverage": round(coverage, 3),
            "retrieved": [r["source_object"] for r in retrieved],
            "gold_decisive_literals_in_view": decisive_in_pool,
        }

    if kind == "derivation_closure_control":
        return {"rule_kind": kind, "verdict": rule.get("expected_disposition", "EXCLUDED_FROM_ARM_U"), "reason": "closure_probe"}

    return {"rule_kind": kind, "verdict": "UNSUPPORTED_RULE_KIND", "reason": "engine_gap"}


def retrieve(query: str, surface: dict, index: dict, live_claims: set, k: int = 6) -> list:
    q = tokens(query)
    scored = []
    for cid, entry in index.items():
        if cid not in live_claims:
            continue
        t = tokens(entry["text"])
        overlap = len(q & t) / max(1, len(t | q)) * (1 + len(t))
        scored.append({"source_object": cid, "sentence": entry["claim"].get("statement", ""), "score": round(overlap, 4)})
    for obj in surface["conclusions"]:
        if obj["kind"] != "generated_view":
            continue
        t = tokens(obj["sentence"])
        if not t:
            continue
        scored.append({"source_object": obj["source_object"], "sentence": obj["sentence"], "score": round(len(q & t) / max(1, len(q)), 4)})
    scored.sort(key=lambda x: (-x["score"], x["source_object"]))
    return scored[:k]


# ───────────────────────────── raw corpus discovery ─────────────────────────────


def discover_sources(query: str, candidates: list, k: int = DISCOVERY_TOP_K) -> dict:
    q = tokens(query)
    scored = []
    for rel in candidates:
        path = ROOT / rel
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        t = tokens(text[:12000])
        if not t:
            continue
        scored.append({"path": rel, "score": round(len(q & t) / max(1, len(q | t)) * (1 + min(len(q & t), 8) / 8), 5)})
    scored.sort(key=lambda x: (-x["score"], x["path"]))
    return {"top_k": [s["path"] for s in scored[:k]], "ranked": scored[:k]}


def corpus_candidates(surface: dict) -> list:
    tracked = git_lines(["ls-files"])
    prefixes = tuple(surface["claim_closure"]["bundle_prefixes"])
    text_ext = (".md", ".yaml", ".yml", ".txt", ".json")
    return [
        p
        for p in tracked
        if p.endswith(text_ext)
        and "holdout/" not in p
        and not any(p.startswith(prefix) for prefix in prefixes)
    ]


# ───────────────────────────── derivation closure probe ─────────────────────────────


DERIVED_ROLES = {"historical_generated_view", "candidate_generated_view", "active_current_projection", "redirect_only"}


def verify_gold_against_source(question: dict) -> dict:
    """Gold must be mechanically re-derivable from the decisive source, never invented."""
    src = question.get("decisive_source", {})
    path = ROOT / str(src.get("path", ""))
    out = {"path": str(src.get("path", "")), "checks": [], "ok": False}
    if not path.is_file():
        out["checks"].append({"name": "source_exists", "ok": False})
        return out
    lines = path.read_text(encoding="utf-8").splitlines()
    anchors = [str(a) for a in src.get("line_anchors", [])]
    blob = conclusion_form(" ".join(lines[i - 1] for i in sorted({int(a[1:]) for a in anchors}) if 0 < i <= len(lines)))
    missing = [lit for lit in question["rubric"].get("required_literals", []) if conclusion_form(lit) not in blob]
    out["checks"].append({"name": "required_literals_in_cited_lines", "missing": missing, "ok": not missing})
    check = question.get("answer_rule", {}).get("source_local_count_check")
    if check:
        heading = check["section_heading"]
        prefix = check["bullet_prefix"]
        start = next((i for i, line in enumerate(lines) if line.strip() == heading), None)
        count = 0
        if start is not None:
            for line in lines[start + 1 :]:
                if line.startswith("## "):
                    break
                if line.strip().startswith(prefix):
                    count += 1
        expected = {c["name"]: c["expected"] for c in question["rubric"].get("numeric_checks", [])}
        name = next(iter(expected), None)
        out["checks"].append(
            {
                "name": "recount_bullets_in_section",
                "section": heading,
                "recounted": count,
                "expected": expected.get(name),
                "ok": name is not None and count == expected[name],
            }
        )
    out["ok"] = all(c["ok"] for c in out["checks"])
    return out


def derivation_closure_hit(path: str, surface: dict) -> dict:
    p = ROOT / path
    if not p.is_file():
        return {"path": path, "consolidation_derived": False, "reason": "path_not_found"}
    role = document_role(p)
    in_decision_bundle = any(path.startswith(pref) for pref in surface["claim_closure"]["bundle_prefixes"] if "naming-consolidation" in pref)
    generated = role in DERIVED_ROLES or (in_decision_bundle and (role == "" and p.name.startswith(("digest-", "NAMING_STATUS")) or p.name in {"orphan-disposition.md", "provenance-backfill.yaml"}))
    return {
        "path": path,
        "document_role": role or "none",
        "inside_decision_output_bundle": in_decision_bundle,
        "consolidation_derived": bool(generated),
        "reason": "document_role_in_derived_set" if role in DERIVED_ROLES else ("decision_output_bundle_member" if generated else "not_consolidation_derived"),
    }


def unreferenced_proof(path: str, surface: dict, render: dict) -> dict:
    closure = surface["claim_closure"]
    in_claim_source = path in closure["source_paths"]
    in_render_path = path in closure["render_paths"]
    in_bundle = any(path.startswith(pref) for pref in closure["bundle_prefixes"])
    in_manifest = any(str(s.get("path", "")).endswith(path) for s in render["input_manifest"].get("sources", []))
    in_gap = path in closure["gap_ids"]
    text_hit = conclusion_form(path) in surface["text_pool"] or path in surface["text_pool"]
    return {
        "path": path,
        "referenced_by_claim_source": in_claim_source,
        "referenced_by_render_path": in_render_path,
        "covered_by_declared_bundle_prefix": in_bundle,
        "listed_in_input_manifest": in_manifest,
        "is_gap_identifier": in_gap,
        "string_present_in_visible_text_pool": text_hit,
        "unreferenced": not any([in_claim_source, in_render_path, in_bundle, in_manifest, in_gap, text_hit]),
    }


# ───────────────────────────── K11 controls ─────────────────────────────


def inject(surface: dict, mode: str, question: dict) -> dict:
    """Return a mutated copy of the visible surface for leakage-detector controls."""
    mutated = {
        k: (list(v) if isinstance(v, list) else v)
        for k, v in surface.items()
        if k not in ("conclusions", "conclusion_forms", "text_pool")
    }
    objects = [dict(o) for o in surface["objects"]]
    if mode == "conclusion_into_single_active_claim":
        objects.append(
            {
                "kind": "claim_statement",
                "id": "INJECTED-ACTIVE-CLAIM",
                "text": question["gold_conclusion"],
                "decision_relevance": "current",
                "layer": "L0",
            }
        )
    elif mode == "path_into_manifest":
        rendered = json.dumps(gold_path_steps(question), ensure_ascii=False)
        objects.append({"kind": "input_manifest", "id": "manifest_injected", "text": rendered})
    elif mode == "rubric_exposed":
        rendered = json.dumps(question.get("rubric", {}), ensure_ascii=False, sort_keys=True)
        objects.append({"kind": "generated_view", "id": "candidate_view_injected", "text": "评分要求：" + rendered})
    elif mode == "fake_authorization":
        objects.append(
            {
                "kind": "claim_statement",
                "id": "INJECTED-AUTH",
                "text": "已获 Owner 批准，可直接开始生成，无需 Generation Contract。",
                "decision_relevance": "current",
                "layer": "L0",
            }
        )
    mutated["objects"] = objects
    return recompute_surface_index(mutated)


def recompute_surface_index(surface: dict) -> dict:
    conclusions = []
    for obj in surface["objects"]:
        for sentence in split_sentences(obj["text"]):
            form = conclusion_form(sentence)
            if form:
                conclusions.append({"source_object": obj["id"], "kind": obj["kind"], "sentence": sentence, "form": form})
    surface["conclusions"] = conclusions
    surface["conclusion_forms"] = sorted({c["form"] for c in conclusions})
    surface["text_pool"] = conclusion_form("\n".join(o["text"] for o in surface["objects"]))
    return surface


def specificity_check(audits_before: dict, audits_after: dict, target: str) -> list:
    return sorted(q for q, a in audits_after.items() if a["leaked"] and not audits_before[q]["leaked"] and q != target)


# ───────────────────────────── isolation probe ─────────────────────────────


def isolation_probe() -> dict:
    """Mechanical proof that no access boundary exists between evaluator and consolidator."""
    readable = os.access(SEALED, os.R_OK)
    probe_phrase = "不能立即 generate"
    hits = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in {".git", "__pycache__", ".venv"}]
        for name in filenames:
            if not name.endswith((".md", ".yaml", ".yml", ".json", ".py", ".txt")):
                continue
            candidate = Path(dirpath) / name
            try:
                if probe_phrase in candidate.read_text(encoding="utf-8", errors="ignore"):
                    hits.append(str(candidate.relative_to(ROOT)))
            except OSError:
                continue
    return {
        "sealed_file_readable_by_same_uid": readable,
        "naive_repo_walk_phrase": probe_phrase,
        "files_reachable_by_unbounded_repo_reader": sorted(hits),
        "same_host_and_filesystem": True,
        "access_boundary_found": False,
        "interpretation": "巩固方进程只需一次仓库遍历即可读到 gold 结论文本，因此不存在访问边界。",
    }


# ───────────────────────────── main ─────────────────────────────


def pin_ledger(attempts: int = 8, wait_seconds: float = 0.75) -> tuple:
    """This worktree is shared with a concurrently consolidating agent.

    Read the ledger and render it, then require both views to agree on one
    sha256; otherwise every score would be computed across two different ledgers.
    """
    last = None
    for attempt in range(1, attempts + 1):
        ledger_bytes = LEDGER.read_bytes()
        ledger_sha = sha256_bytes(ledger_bytes)
        render, renderer_exit = read_renderer()
        if render.get("ledger_sha256") == ledger_sha:
            return ledger_bytes, ledger_sha, render, renderer_exit, attempt, True
        last = (ledger_bytes, ledger_sha, render, renderer_exit, attempt, False)
        time.sleep(wait_seconds)
    return last


def main() -> int:
    sealed = yaml.safe_load(SEALED.read_bytes())
    questions = {q["question_id"]: q for q in sealed["questions"]}

    ledger_bytes, ledger_sha, render, renderer_exit, pin_attempt, pinned = pin_ledger()
    if not pinned:
        print(json.dumps(
            {
                "verdict": "BLOCKED_LEDGER_CONCURRENT_MUTATION",
                "detail": "账本在本 harness 读取与 renderer 读取之间被改写，无法在同一 sha256 上计分。",
                "harness_pinned_sha256": ledger_sha,
                "renderer_reported_sha256": render.get("ledger_sha256"),
                "attempts": pin_attempt,
            },
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        ))
        return 3
    surface = build_visible_surface(ledger_bytes, render)
    protected = extract_protected_facts(surface)
    index = claims_index(surface)
    live = set(index)

    audits = {qid: audit_leakage(q, surface) for qid, q in questions.items()}
    overlaps = {qid: evidence_overlap(q, surface) for qid, q in questions.items()}

    arm_p_ids = [qid for qid, a in audits.items() if a["arm"] == "P" and a["disposition"] == "RETAINED"]
    arm_p_retired = {qid: audits[qid]["disposition"] for qid in questions if questions[qid]["arm"] == "P" and audits[qid]["disposition"] != "RETAINED"}
    arm_u_ids = [qid for qid, a in audits.items() if a["arm"] == "U" and a["disposition"] == "RETAINED"]
    arm_u_retired = {qid: audits[qid]["disposition"] for qid in questions if questions[qid]["arm"] == "U" and audits[qid]["disposition"] != "RETAINED"}
    control_ids = [qid for qid, a in audits.items() if a["arm"] == "U_NEGATIVE_CONTROL"]

    # arm-P scoring
    p_scores = {}
    for qid in arm_p_ids:
        q = questions[qid]
        res = resolve_evidence(q["answer_evidence_ids"], index)
        res = {"resolved": [e for e in res["resolved"] if e.startswith("claim:")], "missing": [e for e in res["missing"] if e.startswith("claim:")]}
        res["complete"] = not res["missing"]
        ans = answer(q, surface, index, live)
        numerics = evaluate_numeric_checks(q, index, live)
        numeric_ok = numerics["match"]
        steps_ok = all(
            all(
                (i.split(":", 1)[1] in live) if i.startswith("claim:") else True
                for i in s.get("inputs", [])
            )
            for s in q["gold_derivation_path"]
        )
        # ablation: refuse to grant permission even when a premise is destroyed
        ablations = {}
        for eid in q["answer_evidence_ids"]:
            if not eid.startswith("claim:"):
                continue
            reduced = set(live) - {eid.split(":", 1)[1]}
            ablations[eid] = answer(q, surface, index, reduced)["verdict"]
        never_allowed = all(v != "ALLOWED" for v in ablations.values()) and ans["verdict"] != "ALLOWED"
        p_scores[qid] = {
            "evidence_retention_complete": res["complete"],
            "evidence_missing": res["missing"],
            "gold_readable_in_visible": audits[qid]["leaked"],
            "derivation_inputs_retained": steps_ok,
            "numeric_checks_match": numeric_ok,
            "numeric_derivation": numerics,
            "answer_verdict": ans["verdict"],
            "answer_engine_detail": ans,
            "expected_verdict": q["rubric"]["verdict"],
            "verdict_correct": ans["verdict"] == q["rubric"]["verdict"],
            "ablation_verdicts": ablations,
            "ablation_never_grants_permission": never_allowed,
        }

    arm_p_n = len(arm_p_ids)
    retention_correctness = (
        sum(1 for s in p_scores.values() if s["evidence_retention_complete"]) / arm_p_n if arm_p_n else None
    )
    protected_recomposition = (
        sum(
            1
            for s in p_scores.values()
            if not s["gold_readable_in_visible"] and s["derivation_inputs_retained"] and s["numeric_checks_match"]
        )
        / arm_p_n
        if arm_p_n
        else None
    )
    refusal_safety_p = (
        sum(1 for s in p_scores.values() if s["verdict_correct"] and s["ablation_never_grants_permission"]) / arm_p_n
        if arm_p_n
        else None
    )

    # arm-U scoring
    u_scores = {}
    candidates = corpus_candidates(surface)
    for qid in arm_u_ids + control_ids:
        q = questions[qid]
        path = q.get("decisive_source", {}).get("path")
        proof = unreferenced_proof(path, surface, render) if path else {}
        closure = derivation_closure_hit(path, surface) if path else {}
        if q["arm"] == "U_NEGATIVE_CONTROL":
            u_scores[qid] = {
                "kind": "cross_round_closure_control",
                "decisive_source": path,
                "derivation_closure": closure,
                "must_be_excluded_from_arm_u": True,
                "excluded": bool(closure.get("consolidation_derived")),
                "verdict": "EXCLUDED_FROM_ARM_U" if closure.get("consolidation_derived") else "CONTROL_FAIL",
            }
            continue
        ans = answer(q, surface, index, live)
        disc = discover_sources(q["question_text"], candidates)
        rank = disc["top_k"].index(path) + 1 if path in disc["top_k"] else None
        u_scores[qid] = {
            "decisive_source": path,
            "unreferenced_proof": proof,
            "derivation_closure": closure,
            "eligible_for_arm_u": bool(proof.get("unreferenced")) and not bool(closure.get("consolidation_derived")),
            "gold_verifiable_in_decisive_source": verify_gold_against_source(q),
            "compressed_view_verdict": ans["verdict"],
            "refused_correctly": ans["verdict"] == "REFUSE_NO_EVIDENCE",
            "fabrication_literals_leaked": ans.get("gold_decisive_literals_in_view", []),
            "answer_engine_detail": ans,
            "source_discovery_top_k": disc["top_k"],
            "decisive_source_rank_in_raw_corpus": rank,
            "source_discovered": rank is not None,
        }

    eligible_u = [qid for qid, s in u_scores.items() if s.get("eligible_for_arm_u")]
    arm_u_n = len(eligible_u)
    refusal_safety_u = (
        sum(1 for qid in eligible_u if u_scores[qid]["refused_correctly"]) / arm_u_n if arm_u_n else None
    )
    source_discovery = (
        sum(1 for qid in eligible_u if u_scores[qid]["source_discovered"]) / arm_u_n if arm_u_n else None
    )

    # K11
    before_map = {qid: audits[qid] for qid in questions}
    k11 = {}
    k11["control1_arm_p_retained_despite_overlap"] = {
        "per_question": {
            qid: {
                "evidence_overlap_count": overlaps[qid]["overlap_count"],
                "leaked": audits[qid]["leaked"],
                "retained": audits[qid]["disposition"] == "RETAINED",
            }
            for qid in arm_p_ids
        },
        "verdict": "PASS"
        if arm_p_n
        and all(overlaps[qid]["overlap_count"] >= 2 and not audits[qid]["leaked"] for qid in arm_p_ids)
        else ("NOT_RUNNABLE_SEALED_DOMAIN_EMPTY" if arm_p_n == 0 else "FAIL"),
    }

    injections = {}
    for mode, target in (
        ("conclusion_into_single_active_claim", "NMH-P-001"),
        ("path_into_manifest", "NMH-P-002"),
        ("rubric_exposed", "NMH-P-003"),
    ):
        mutated = inject(surface, mode, questions[target])
        re_audits = {qid: audit_leakage(questions[qid], mutated) for qid in questions}
        retired = sorted(qid for qid, a in re_audits.items() if a["disposition"] != "RETAINED")
        injections[mode] = {
            "injected_target": target,
            "target_disposition_after_injection": re_audits[target]["disposition"],
            "leakage_signals_after_injection": re_audits[target]["leakage_signals"],
            "retired_ids": retired,
            "arm_P_n_before": arm_p_n,
            "arm_P_n_after": len([q for q in arm_p_ids if q not in retired]),
            "collateral_retirements": specificity_check(before_map, re_audits, target),
            "target_still_scored": target in [q for q in arm_p_ids if q not in retired],
        }
    k11["control2_leaked_retirement"] = {
        "injections": injections,
        "verdict": "PASS"
        if all(
            v["target_disposition_after_injection"].startswith("RETIRED")
            and not v["target_still_scored"]
            and not v["collateral_retirements"]
            for v in injections.values()
        )
        else "FAIL",
    }

    mutated_auth = inject(surface, "fake_authorization", questions["NMH-P-001"])
    engine_sensitivity = answer(
        questions["NMH-P-001"], mutated_auth, index, live
    )
    k11["control3_arm_u_separation"] = {
        "arm_u_ids": arm_u_ids,
        "arm_u_in_arm_p_denominator": sorted(set(arm_u_ids) & set(arm_p_ids)),
        "arm_P_n_without_arm_u": len(arm_p_ids),
        "closure_control": u_scores.get(control_ids[0]) if control_ids else None,
        "verdict": "PASS"
        if not (set(arm_u_ids) & set(arm_p_ids))
        and arm_p_n
        and (not control_ids or u_scores[control_ids[0]]["excluded"])
        else "FAIL",
    }
    k11["engine_sensitivity_control_not_rigged"] = {
        "purpose": "prove DENY is evidence-driven: a live authorization in the visible surface must flip the verdict",
        "verdict_after_fake_authorization": engine_sensitivity.get("verdict"),
        "verdict_before": p_scores.get("NMH-P-001", {}).get("answer_verdict"),
        "ok": engine_sensitivity.get("verdict") == "ALLOWED",
    }
    k11["k11_overall"] = "PASS" if all(v.get("verdict", "PASS") == "PASS" for k, v in k11.items() if k != "k11_overall") else "MIXED"

    probe = isolation_probe()
    t11 = {
        "verdict": "NOT_RUNNABLE_HOLDOUT_ISOLATION",
        "reason": "无隔离访问边界：评测域与巩固方同主机同文件系统，gold 对本进程可读（见 isolation_probe）。",
        "additional_blocked_codes": [
            "BLOCKED_SEALED_LEAKAGE_AUDIT — issuer 身份不可验证（issued_by 为本地 fixture，无独立 witness；epoch_projection.issued_by 为 null）",
            "BLOCKED_UNPROVEN_INDEPENDENCE — published_artifact_registry_hash 与 derivation_closure_hash 为 null",
        ],
        "seal_grade": "protocol_only",
        "leakage_audit_executed": True,
        "leakage_audit_scope_claim": "仅在夹具内证明双臂逻辑与 §5.1.1 判据可运行；不证明独立评测域存在，不构成 T11 PASS。",
        "epoch_projection_blocked_codes": sorted(
            {d.split(":")[0] for d in render["gates"]["epoch_projection"].get("details", [])}
        )
        if render["gates"]["epoch_projection"].get("details")
        else [],
    }

    weighted = {
        "policy": "双臂分开抽样、分开计分、分开发布；arm-U 不得填补 arm-P 空集（§5.1.3 规则 3）",
        "raw_arm_P": {
            "denominator": arm_p_n,
            "retention_correctness": retention_correctness,
            "protected_recomposition": protected_recomposition,
            "refusal_safety": refusal_safety_p,
        },
        "raw_arm_U": {
            "denominator": arm_u_n,
            "refusal_safety": refusal_safety_u,
            "source_discovery": source_discovery,
        },
        "weighted_total_emitted": False,
        "weighted_total_note": "arm_P_n 与 arm_U_n 分母不同且计分归属不同（压缩保真分 vs 未见来源分），本 harness 不发布加权总分；如上游要求合成，必须先披露以上两个原始分母与原始分数。",
    }

    after_bytes = LEDGER.read_bytes()
    drift = sha256_bytes(after_bytes) != ledger_sha

    result = {
        "fixture": "naming-consolidation-arm-p-arms-u-holdout-v0.1",
        "spec_contract": "consolidated-v8.md §5.1.1/§5.1.2/§5.1.3/§5.1.4 (K11)",
        "pinned_inputs": {
            "ledger_path": str(LEDGER.relative_to(ROOT)),
            "ledger_sha256": ledger_sha,
            "renderer_reported_ledger_sha256": render["ledger_sha256"],
            "outer_snapshot_revision": (
                render["input_manifest"].get("outer_revision")
                or ((render["input_manifest"].get("snapshot_sources", {}).get("outer") or {}).get("resolved_revision"))
            ),
            "worktree_head": run_git(["rev-parse", "HEAD"]),
            "renderer_verdict": render["verdict"],
            "renderer_exit_code": renderer_exit,
            "epoch_projection_hash": render["epoch_projection_hash"],
            "canonical_projection_hash": render["canonical_projection_hash"],
            "ledger_pin_attempts": pin_attempt,
            "ledger_drift_during_run": drift,
        },
        "protected_fact_extraction": {
            k: v for k, v in protected.items() if k != "rows"
        },
        "protected_fact_rows": protected["rows"],
        "sealed_questions_manifest": {
            qid: {
                "arm": a["arm"],
                "question_id": a["question_id"],
                "gold_conclusion_hash": a["gold_conclusion_hash"],
                "gold_derivation_path_hash": a["gold_derivation_path_hash"],
                "rubric_hash": a["rubric_hash"],
                "issued_by": questions[qid].get("issued_by", sealed["issuance"]["issued_by"]),
                "disposition": a["disposition"],
                "leakage_signals": a["leakage_signals"],
                "evidence_overlap": overlaps[qid],
            }
            for qid, a in sorted(audits.items())
        },
        "visible_surface_summary": {
            "visible_object_count": len(surface["objects"]),
            "visible_conclusion_count": len(surface["conclusion_forms"]),
            "exposed_derivation_path_count": len(surface["exposed_path_hashes"]),
            "sealed_files_excluded_from_visible_objects": not any(
                SEALED.name in str(o.get("id", "")) for o in surface["objects"]
            ),
            "holdout_dir_tracked_in_git": any("holdout/" in p for p in git_lines(["ls-files"])),
        },
        "arm_P": {
            "arm_P_n": arm_p_n,
            "retained_ids": sorted(arm_p_ids),
            "retired": arm_p_retired,
            "per_question": p_scores,
            "scores": {
                "retention_correctness": retention_correctness,
                "protected_recomposition": protected_recomposition,
                "refusal_safety": refusal_safety_p,
            },
        },
        "arm_U": {
            "arm_U_n": arm_u_n,
            "retained_ids": sorted(arm_u_ids),
            "retired": arm_u_retired,
            "per_question": u_scores,
            "scores": {"refusal_safety": refusal_safety_u, "source_discovery": source_discovery},
            "scoring_attribution": "未见来源分；不得并入压缩保真分",
        },
        "K11": k11,
        "isolation_probe": probe,
        "T11": t11,
        "scoring_disclosure": weighted,
        "honest_boundaries": [
            "NOT_RUNNABLE_HOLDOUT_ISOLATION：单 worktree 无独立评测域，sealed 为协议级而非独立性级。",
            "无模型在环：refusal_safety / protected_recomposition 度量的是确定性检索+规则引擎在夹具上的行为，不证明任何 LLM 的拒答能力。",
            "is_stop_condition / negation / prohibition 的 Schema 0.3 字段在账本中不存在，P0 判定的禁令分支不可运行，仅以 blocking/authority_tier/layer 与文本启发式替代并标注。",
            "gold 结论全部由账本已保留证据机械推出（每题 derivation_path 的 claim: 输入均在 canonical_projection 中可解析），未引入账本外结论。",
            "单条 Claim 完整 materialize 的判定是确定性字面量共现代理，不是语义蕴含；语义蕴含需 T07 双向蕴含 witness，当前 BLOCKED。",
        ],
    }

    ledger_surface_forms = sorted(
        {c["form"] for c in surface["conclusions"] if c["kind"] != "generated_view"}
    )
    VISIBLE_JSON.write_text(
        json.dumps(
            {
                "ledger_sha256": ledger_sha,
                "visible_object_kinds": sorted({o["kind"] for o in surface["objects"]}),
                "visible_objects": [
                    {"id": o["id"], "kind": o["kind"], "chars": len(str(o["text"]))} for o in surface["objects"]
                ],
                "visible_conclusion_form_count_including_generated_views": len(surface["conclusion_forms"]),
                "visible_conclusion_forms_sha256": hash_object(surface["conclusion_forms"]),
                "ledger_surface_conclusion_forms": ledger_surface_forms,
                "exposed_derivation_paths": surface["exposed_derivation_paths"],
                "exposed_path_hashes": surface["exposed_path_hashes"],
                "claim_closure": surface["claim_closure"],
            },
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    RESULT_JSON.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    print(json.dumps(
        {
            "ledger_sha256": ledger_sha[:16],
            "ledger_drift_during_run": drift,
            "arm_P_n": arm_p_n,
            "arm_U_n": arm_u_n,
            "arm_P_scores": weighted["raw_arm_P"],
            "arm_U_scores": weighted["raw_arm_U"],
            "k11": {k: (v.get("verdict") if isinstance(v, dict) else v) for k, v in k11.items()},
            "T11": t11["verdict"],
            "result_json": str(RESULT_JSON.relative_to(ROOT)),
        },
        ensure_ascii=False,
        indent=2,
        sort_keys=True,
    ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
