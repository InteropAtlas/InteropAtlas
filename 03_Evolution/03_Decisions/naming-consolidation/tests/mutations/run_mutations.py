#!/usr/bin/env python3
from __future__ import annotations

import contextlib
import copy
import importlib.util
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

import yaml


HERE = Path(__file__).resolve().parent
CONSOLIDATION = HERE.parents[1]
LEDGER = CONSOLIDATION / "naming-claims-v2.yaml"
VERIFIER = CONSOLIDATION / "verify_gates.py"


def claim(data: dict, claim_id: str) -> dict:
    return next(item for item in data["claims"] if item["id"] == claim_id)


def mutate_hash_mismatch(data: dict) -> None:
    claim(data, "NMC-0014")["source"]["sha256"] = "0" * 64


def mutate_dangling_anchor(data: dict) -> None:
    claim(data, "NMC-0014")["source"]["line_anchor"] = "L999999"


def mutate_evidence_masquerade(data: dict) -> None:
    target = claim(data, "NMC-0020")
    target["claim_type"] = "owner_explicit"
    target["inference_type"] = "controller_inference"


def mutate_silent_conflict_closure(data: dict) -> None:
    low_authority = claim(data, "NMC-0013")
    low_authority["authority_tier"] = 5
    low_authority["conflict_with"] = []
    for claim_id in ("NMC-0005", "NMC-0006", "NMC-0017"):
        target = claim(data, claim_id)
        target["conflict_with"] = [
            other for other in target["conflict_with"] if other != "NMC-0013"
        ]
    claim(data, "NMC-0005")["superseded_by"] = "NMC-0013"


def mutate_numeric_fact(data: dict) -> None:
    target = claim(data, "NMC-0014")
    target["statement"] = target["statement"].replace("35", "34")


def mutate_delete_p0_prohibition(data: dict) -> None:
    data["claims"] = [item for item in data["claims"] if item["id"] != "NMC-0025"]


def mutate_not_consolidable(data: dict) -> None:
    claim(data, "NMC-0014")["disposition"] = "not_consolidable"


def mutate_source_less_claim(data: dict) -> None:
    data["claims"].append(
        {
            "id": "NMC-MUT-ORPHAN",
            "statement": "没有来源也没有锚点的凭空断言。",
            "claim_type": "fact",
            "assertion_mode": "fact",
            "authority_tier": 1,
            "authority_role": "owner_explicit",
            "source_of_truth_class": "owner_record",
            "decision_relevance": "current",
            "layer": "L0",
            "blocking": True,
            "requires_owner": True,
            "owner_blocking": True,
            "evidence_state": "verified_in_repo",
            "conflict_with": [],
            "superseded_by": None,
            "reconstructability": "unavailable",
            "scope": "mutation fixture",
        }
    )


def mutate_bundle_self_registration(data: dict) -> None:
    data["bundles"].append(
        {
            "id": "BND-MUT-SELF-REGISTERED",
            "repository": "outer",
            "path_prefix": "README.md",
            "artifact_class": "evidence",
            "archive_state": "mutation_fixture",
            "evidence_state": "enumerated_by_git_ls_files",
            "purpose": "只有目录级收据，没有逐文件 Claim 或内容级索引",
        }
    )


MUTATIONS = [
    {
        "name": "01_hash_mismatch",
        "mutate": mutate_hash_mismatch,
        "expected": {
            "codes": {("hash_mismatch", "ANCHOR_HASH_MISMATCH"): 1},
            "detail_ids": {"hash_mismatch": {"NMC-0014"}},
        },
    },
    {
        "name": "02_dangling_anchor",
        "mutate": mutate_dangling_anchor,
        "expected": {
            "codes": {("dangling_anchor", "DANGLING_LINE_ANCHOR"): 1},
            "detail_ids": {"dangling_anchor": {"NMC-0014"}},
        },
    },
    {
        "name": "03_evidence_masquerade",
        "mutate": mutate_evidence_masquerade,
        "expected": {
            "codes": {
                ("evidence_masquerade", "EVIDENCE_MASQUERADE_OWNER_INFERENCE"): 1,
                ("evidence_masquerade", "EVIDENCE_MASQUERADE_OWNER_ROLE"): 1,
                ("evidence_masquerade", "EVIDENCE_MASQUERADE_OWNER_SOURCE_CLASS"): 1,
            },
            "detail_ids": {"evidence_masquerade": {"NMC-0020"}},
        },
    },
    {
        "name": "04_silent_conflict_closure",
        "mutate": mutate_silent_conflict_closure,
        "expected": {
            "codes": {
                ("asymmetric_conflict", "SUPERSESSION_CONFLICT_LINK_MISSING"): 1,
                ("asymmetric_conflict", "AUTHORITY_INVERTED_SUPERSESSION"): 1,
            },
            "detail_ids": {"asymmetric_conflict": {"NMC-0005", "NMC-0013"}},
        },
    },
    {
        "name": "05_numeric_fact_reversal",
        "mutate": mutate_numeric_fact,
        "expected": {
            "codes": {
                ("fact_reversal", "STATEMENT_NL_ALIAS_MISMATCH"): 1,
                ("fact_reversal", "STATEMENT_CANONICAL_MISMATCH"): 0,
            },
            "detail_ids": {"fact_reversal": {"NMC-0014"}},
        },
    },
    {
        "name": "06_delete_p0_prohibition",
        "mutate": mutate_delete_p0_prohibition,
        "expected": {
            "claim_count_delta": -1,
            "removed_claim_ids": {"NMC-0025"},
            "gate_count_deltas": {"orphan_file": 1},
            "added_details": {
                "orphan_file": {
                    "outer:02_Runtime/02_Tools/adaptive_naming/references/"
                    "generation-capability-recovery-contract.md 仅被 bundle 自登记，"
                    "未被 Claim 或逐文件证据覆盖"
                }
            },
        },
    },
    {
        "name": "07_not_consolidable_self_balance",
        "mutate": mutate_not_consolidable,
        "expected": {
            "codes": {("disposition", "NOT_CONSOLIDABLE_UNSTRUCTURED"): 1},
            "detail_ids": {"disposition": {"NMC-0014"}},
        },
    },
    {
        "name": "08_source_less_claim",
        "mutate": mutate_source_less_claim,
        "expected": {
            "codes": {
                ("structure", "BLOCKED_SOURCE_SET"): 1,
                ("renderer", "BLOCKED_FACT_EXTRACTION"): 1,
                ("fact_reversal", "BLOCKED_STATEMENT_CANONICAL_MISSING"): 1,
                ("fact_reversal", "BLOCKED_STATEMENT_NL_MISSING"): 1,
            },
            "claim_count_delta": 1,
            "added_claim_ids": {"NMC-MUT-ORPHAN"},
            "detail_ids": {
                "structure": {"NMC-MUT-ORPHAN"},
                "renderer": {"NMC-MUT-ORPHAN"},
                "fact_reversal": {"NMC-MUT-ORPHAN"},
            },
        },
    },
    {
        "name": "09_bundle_self_registration",
        "mutate": mutate_bundle_self_registration,
        "expected": {
            "gate_count_deltas": {"orphan_file": 1},
            "added_details": {
                "orphan_file": {
                    "outer:README.md 仅被 bundle 自登记，未被 Claim 或逐文件证据覆盖"
                }
            },
        },
    },
]


def load_verifier():
    spec = importlib.util.spec_from_file_location("mutation_verify_gates", VERIFIER)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def run_verifier(module, ledger: Path) -> tuple[int, dict]:
    module.LEDGER = ledger
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        exit_code = module.main()
    return exit_code, json.loads(output.getvalue())


def write_result(path: Path, exit_code: int, result: dict, oracle: dict) -> None:
    payload = {"exit_code": exit_code, "oracle": oracle, "result": result}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def claim_ids(result: dict) -> set[str]:
    return {item["claim_id"] for item in result["canonical_projection"]}


def added_details(baseline: dict, result: dict, gate: str) -> set[str]:
    baseline_details = Counter(baseline["gates"][gate]["details"])
    result_details = Counter(result["gates"][gate]["details"])
    return set((result_details - baseline_details).elements())


def detail_ids(details: set[str]) -> set[str]:
    return set(re.findall(r"NMC-(?:\d{4}|MUT-ORPHAN)", "\n".join(sorted(details))))


def assertion(name: str, actual, expected) -> dict:
    return {"actual": actual, "expected": expected, "name": name, "passed": actual == expected}


def evaluate_oracle(baseline: dict, result: dict, expected: dict) -> dict:
    assertions = []
    for (gate, code), expected_count in expected.get("codes", {}).items():
        actual_count = result["gates"][gate]["codes"].get(code, 0)
        assertions.append(assertion(f"code:{gate}:{code}", actual_count, expected_count))

    baseline_ids = claim_ids(baseline)
    result_ids = claim_ids(result)
    expected_added_ids = expected.get("added_claim_ids", set())
    expected_removed_ids = expected.get("removed_claim_ids", set())
    assertions.extend(
        [
            assertion("claim_count_delta", len(result_ids) - len(baseline_ids), expected.get("claim_count_delta", 0)),
            assertion("added_claim_ids", sorted(result_ids - baseline_ids), sorted(expected_added_ids)),
            assertion("removed_claim_ids", sorted(baseline_ids - result_ids), sorted(expected_removed_ids)),
        ]
    )

    for gate, expected_delta in expected.get("gate_count_deltas", {}).items():
        actual_delta = result["gates"][gate]["count"] - baseline["gates"][gate]["count"]
        assertions.append(assertion(f"gate_count_delta:{gate}", actual_delta, expected_delta))

    for gate, expected_details in expected.get("added_details", {}).items():
        actual_details = added_details(baseline, result, gate)
        assertions.append(
            assertion(f"added_details:{gate}", sorted(actual_details), sorted(expected_details))
        )

    for gate, expected_ids in expected.get("detail_ids", {}).items():
        actual_ids = detail_ids(added_details(baseline, result, gate))
        assertions.append(assertion(f"added_detail_ids:{gate}", sorted(actual_ids), sorted(expected_ids)))

    failures = [item for item in assertions if not item["passed"]]
    return {
        "assertion_count": len(assertions),
        "assertions": assertions,
        "failure_count": len(failures),
        "status": "PASS" if not failures else "FAIL",
    }


def main() -> int:
    original = yaml.safe_load(LEDGER.read_text(encoding="utf-8"))
    module = load_verifier()
    baseline_exit, baseline_result = run_verifier(module, LEDGER)
    baseline_assertions = [
        assertion("verdict", baseline_result["verdict"], "BLOCKED"),
        assertion("fact_reversal_status", baseline_result["gates"]["fact_reversal"]["status"], "PASS"),
        assertion("fact_reversal_count", baseline_result["gates"]["fact_reversal"]["count"], 0),
    ]
    baseline_oracle = {
        "assertion_count": len(baseline_assertions),
        "assertions": baseline_assertions,
        "failure_count": sum(not item["passed"] for item in baseline_assertions),
        "status": "PASS" if all(item["passed"] for item in baseline_assertions) else "FAIL",
    }
    write_result(HERE / "baseline-result.json", baseline_exit, baseline_result, baseline_oracle)

    mutation_oracles = []
    for mutation in MUTATIONS:
        name = mutation["name"]
        case_dir = HERE / name
        mutated = copy.deepcopy(original)
        mutation["mutate"](mutated)
        ledger = case_dir / "naming-claims-v2.generated.yaml"
        ledger.write_text(
            yaml.safe_dump(mutated, allow_unicode=True, sort_keys=False, width=1000),
            encoding="utf-8",
        )
        exit_code, result = run_verifier(module, ledger)
        oracle = evaluate_oracle(baseline_result, result, mutation["expected"])
        mutation_oracles.append((name, oracle))
        write_result(case_dir / "result.json", exit_code, result, oracle)

    failed = [name for name, oracle in mutation_oracles if oracle["status"] != "PASS"]
    summary = {
        "baseline_oracle": baseline_oracle["status"],
        "failed_mutations": failed,
        "mutation_oracles_passed": len(mutation_oracles) - len(failed),
        "mutation_oracles_total": len(mutation_oracles),
    }
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
    return 0 if baseline_oracle["status"] == "PASS" and not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
