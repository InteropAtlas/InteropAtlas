# 260916_命名声明重新巩固报告

## 结论

- 现有 `25/25` 条 Claim 已重建到 `naming-claims-v2.yaml`，均具备从冻结 anchor 机械派生的 `statement_canonical`。
- `fact_reversal` 基线为 `PASS`；现有 `35→34` mutation 由 `STATEMENT_NL_ALIAS_MISMATCH` 直接检出，直接篡改 canonical 则由 `STATEMENT_CANONICAL_MISMATCH` 检出。
- 九类 mutation 均产生相对基线可区分证据，差分检出率从第四阶段的 `8/9` 提升为 `9/9（100%）`。

## 重建内容

| 字段 | 覆盖 | 重建规则 | 状态 |
| --- | ---: | --- | --- |
| `statement_canonical` | `25/25` | 从冻结 source revision 的精确 anchor 行生成 `EXACT_ANCHOR` AST，保留数字、布尔值、枚举与代码字面量 | PASS |
| `job` | `25/25` | 只记录 Git 能证明的 source-introduction commit、作者、时间与 subject；不冒充原始执行 job | PASS |
| `event` | `25/25` | 使用 Phase 2 的 `git-line-introduction:*` event id，并与 job commit 对账 | PASS |
| `elicitation` | `25/25` | 统一标记 `unreconstructable`，不伪造 spontaneous/elicited 或 no-display receipt | BLOCKED |

## 门禁状态

| 门 | 状态 | 证据 |
| --- | --- | --- |
| `renderer` | PASS | 25 条 anchor 均可机械重导 |
| `fact_reversal` | PASS | 25 条 declared canonical 与重导结果逐对象一致 |
| `provenance` | PASS | 25 条 job/event 非空、commit 合法且一致 |
| `semantic_review` | BLOCKED | 25 条均缺独立 T07 双向蕴含 witness |
| `elicitation` / `display_evidence` | BLOCKED | 25 条均无历史 intake/presentation/no-display witness |
| `derived_closure` | BLOCKED | Git 只证明引入 commit，不能重建原始执行 job/root 与正向派生闭包 |

仓库原有的非本阶段门仍保持诚实 BLOCKED：Schema 0.3 其余关键字段、epoch registry/cost/identity witness、178 个 bundle-only orphan、2 个未分类状态域。

## Mutation 结果

| # | 变异 | 相对基线证据 | 判定 |
| --- | --- | --- | --- |
| 1 | hash 篡改 | `ANCHOR_HASH_MISMATCH` | 检出 |
| 2 | 悬空 line anchor | `DANGLING_LINE_ANCHOR` | 检出 |
| 3 | evidence masquerade | 三个 `EVIDENCE_MASQUERADE_*` | 检出 |
| 4 | 静默关闭冲突 | `SUPERSESSION_CONFLICT_LINK_MISSING`、`AUTHORITY_INVERTED_SUPERSESSION` | 检出 |
| 5 | `35→34` | `fact_reversal.STATEMENT_NL_ALIAS_MISMATCH` | **检出** |
| 6 | 删除 P0 禁令 Claim | 新增对应 `BLOCKED_ORPHAN_FILE` 明细 | 检出（BLOCKED 证据） |
| 7 | `not_consolidable` 自平账 | `NOT_CONSOLIDABLE_UNSTRUCTURED` | 检出 |
| 8 | 新增无来源 Claim | source/canonical/fact extraction 新增 BLOCKED 码 | 检出（BLOCKED 证据） |
| 9 | bundle 自登记 | 新增 README `BLOCKED_ORPHAN_FILE` 明细 | 检出（BLOCKED 证据） |

直接 FAIL 为 `6/9`；另外 `3/9` 以新增、定向且不可与基线混淆的 BLOCKED 证据检出。差分检出总计 `9/9`。

## 定向负测

1. 将 NMC-0014 的 canonical anchor sentence 从 `35` 改为 `34`：`FAIL / STATEMENT_CANONICAL_MISMATCH`。
2. 清空 NMC-0014 的 `job`：`FAIL / PROVENANCE_JOB_COMMIT_INVALID` 等 provenance 证据。
3. 把 NMC-0014 伪标为 `elicited` 且不给 intake witness：`FAIL / ELICITATION_WITNESS_MISSING`。

## 仍 BLOCKED 的诚实清单

1. **Elicitation**：历史材料无法证明 spontaneous/elicited，也无法证明展示集合或 no-display；25 条保持 `unreconstructable`。
2. **原始执行 provenance**：Git commit 不是 producer execution job；`origin_job_id/job_root_id` 与 consolidation derivation closure 仍不可重建。
3. **独立语义与 epoch 合同**：T07 Reviewer witness、Schema 0.3 其余字段、identity/cost/registry 与既有 orphan/domain 闭包尚未补齐。

## 复现

```bash
python3 03_Evolution/03_Decisions/naming-consolidation/verify_gates.py
python3 03_Evolution/03_Decisions/naming-consolidation/tests/mutations/run_mutations.py
```

基线整体 verdict 仍为 `BLOCKED`，原因是上述诚实未决项；确定核事实反转门与 commit provenance 门已分别为 `PASS`。
