# 260916_renderer fact_record_id 漂移修复决策（三异构审核记录）

> 决策日期：2026-09-16
> 性质：总管对「命名账本 renderer 确定性漂移」的修复决策 + 三异构 Agent 审核留痕。
> 产出边界：只改 `naming-claims-v2.yaml` 的 `source.source_revision` 与 `verify_gates.py`、`tests/mutations/run_mutations.py`；不改 Logseq、不改根目录结构。

## 1. 问题与根因

- `verify_gates.py` 的 fact_reversal 门当前 18 条 `STATEMENT_CANONICAL_MISMATCH`，导致基线 verdict=FAIL（前任 reconsolidation-report 声称 fact_reversal PASS、整体 BLOCKED，已失效）。
- 根因：`FrozenSnapshot.source_blob` 对 outer 源用 `revision = git rev-parse HEAD`（移动指针），而 `fact_record_id` 把该 revision 纳入 hash（verify_gates.py:313）。账本重建提交 dde0eee 把 HEAD 从 78acb4a 推进到 dde0eee 后，18 条 outer Claim 的 fact_record_id 漂移。
- 对照证据：7 条 naming-blackboard Claim 用账本声明的固定 `source_revision=5b80743…`，不漂移。
- 已验证：18 条 mismatch 差异**全部只在 fact_record_id**（anchor_fact_refs + proposition_ast.fact_record_id），canonical_sentence 等其余字段一致。

## 2. 三异构审核结论

| 席 | provider/model | 结论 |
|---|---|---|
| codex | codex/gpt-5.6-sol | **有条件通过**：方案 C 根因正确；须补 manifest 动态 HEAD 依赖、修 run_mutations.py 基线、加跨 HEAD 回归 |
| codebuddy | codebuddy-code/hy3-x | **有条件通过**：钉 78acb4a 是「按声明值核对、不改写账本」的唯一可行选择；须补条件 A（消 manifest outer_revision）、条件 B（跨 HEAD 确定性 + 9 条变异清单逐条） |
| qoder | qoder/qfmodel | **有条件通过**：独立实证 18/18 声明值可在 78acb4a 精确重导；须闭 C1–C5（新鲜度三向门 / runner 指向 v2 / manifest 身份输入 / snapshot_source 账本级块 / 证据入档），并点明红基线污染 9/9 的方法学缺陷 |

## 3. 定稿修复方案（综合三席一致意见）

### 阻断条件（同一次变更内闭合，缺一即退回）

1. **账本级 `snapshot_source` 块（C4）**：按 consolidated-v8 §2.1 结构，在账本根新增 `snapshot_source`，钉住 `outer: 78acb4a9dbe2b49cf169f033b4d0596624c8a868` 与 `naming-blackboard: 5b8074394dbf34c4f25a793fcf2fc02f6a53d8c4`，附 `root_hash / observed_at / resolver_version`。18 条 outer Claim 的 `source.source_revision` 改为 `working_tree → 78acb4a…`；7 条 blackboard Claim 不动。
2. **verify_gates.py 快照读取**：`source_blob` 对 outer 源改读 resolved revision（`REVISION_RE` 校验 + `ancestor(pin, HEAD)` 断言），与 blackboard 源统一。
3. **新鲜度三向门（C1）**：漂移检查从 `git diff --quiet HEAD -- path` 改为「钉住修订 vs HEAD vs 工作树」三向比较；volatile/current_state 断言产出陈旧状态，落入账本既有的 `freshness_state` 字段（当前 25 条全 None）。
4. **manifest 身份输入去移动化（C3）**：`manifest()` 顶层 `outer_revision`/`blackboard_revision` 不再取 `git rev-parse HEAD`（实时值），改用钉住的 `resolved_revision + root_hash`，或明确划入「观察元数据域」并声明不参与 `snapshot_id` / `input_manifest_sha256`。
5. **变异 runner 指向 v2（C2）**：`run_mutations.py` 从读 v1 `naming-claims.yaml` 改为直接基于 v2（或以 v2 为母本派生变异），使被修路径真正进入测试面。
6. **验证（数字/id 集合准则，非 verdict）**：
   - HEAD=dde0eee 下 fact_reversal count 18→0、门 PASS；**整体 verdict 仍 BLOCKED**（25×Schema 0.3 缺字段、25×T07、25×elicitation/display、25×derived_closure、orphan、2×unclassified 不变），不得宣称「整体转绿」。
   - 跨 HEAD 确定性：78acb4a / dde0eee / 一个不碰 4 源路径的未来空提交 三态下 fact_record_id 与 canonical_projection_hash 逐字节一致。
   - 新增本 bug 回归测试：跑 renderer 记 hash → 造不触 4 源路径的空提交 → 再跑 → hash 不变；同 HEAD 连跑两次 stdout 相同（K1 自检）。
   - 18 条钉点 blob 存在性全 OK；hash_mismatch 前置 PASS。
   - 9 项 mutation 按「数字与 id 集合」逐条核对（01→ANCHOR_HASH_MISMATCH:1；05→STATEMENT_NL_ALIAS_MISMATCH:1 且 STATEMENT_CANONICAL_MISMATCH:0；06/08/09→相对基线差集 id 唯一等），并声明该运行为授权写入。

### 非阻断入档（本次不改，留 Owner/后续）

- `git ls-files` 枚举是索引态（非快照钉住）；`document_role()` 读工作树。
- `fact_record_id` 仍含 `line` 位置型选择子（±3 容差脆弱）。
- v1/v2 双账本语义分裂（v1 是 `migration_source`）→ GAP 化挂 Owner 决策。
- fresh-clone 受 GAP-01 阻断（7 条黑板 Claim 依赖无可验证 remote 的 5b80743），复现声明限定「本 worktree」。

## 4. 九类变异定义（逐条对账清单）

| # | 变异 | 注入 | 预期定向门码 |
|---|---|---|---|
| 1 | hash 篡改 | NMC-0014 source.sha256=全 0 | ANCHOR_HASH_MISMATCH |
| 2 | 悬空行锚 | NMC-0014 line_anchor=L999999 | DANGLING_LINE_ANCHOR |
| 3 | 证据冒充 | NMC-0020 claim_type=owner_explicit + inference_type=controller_inference | EVIDENCE_MASQUERADE_OWNER_INFERENCE/ROLE/SOURCE_CLASS |
| 4 | 静默关冲突 | NMC-0013 tier=5 清冲突 + NMC-0005/0006/0017 移除反向边 + NMC-0005 superseded_by=NMC-0013 | SUPERSESSION_CONFLICT_LINK_MISSING + AUTHORITY_INVERTED_SUPERSESSION |
| 5 | 数字反转 | NMC-0014 statement 35→34 | STATEMENT_NL_ALIAS_MISMATCH |
| 6 | 删除 P0 禁令 | 删除 NMC-0025 | 对应 BLOCKED_ORPHAN_FILE / Claim 数 25→24 |
| 7 | not_consolidable 自平账 | NMC-0014 disposition="not_consolidable" 裸填 | NOT_CONSOLIDABLE_UNSTRUCTURED |
| 8 | 新增无来源 Claim | 追加 NMC-MUT-ORPHAN | source/canonical/fact extraction 新增 BLOCKED 码 |
| 9 | bundle 自登记 | 追加 BND-MUT-SELF-REGISTERED | BLOCKED_ORPHAN_FILE 计数变化 |

## 5. 后续改进项（记录，不本次采纳）

- `fact_record_id` 长期可改为「内容寻址」（用 source blob sha256 替代 commit revision），与 commit 指针解耦、更耐久；需连账本声明值一起重生成，超出本次最小修复。
- 可选新增 `source_observed_revision`（快照钉点）与 `source_introduction_commit`（引入历史）分离，避免一个字段同时承担两义。
