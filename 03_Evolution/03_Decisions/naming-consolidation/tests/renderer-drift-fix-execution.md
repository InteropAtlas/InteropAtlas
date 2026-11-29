# Renderer_Drift_Fix_Execution

执行日期：2026-09-16  
执行分支：`feat/adaptive-naming-skill-v0.1`  
执行基线：`dde0eeeedc4a1d534fd5b66ba8f2e5001c3e3289`

## 1. 结论

- 已忠实实现 `renderer-drift-fix-decision.md` §3.1–§3.6 的 6 项阻断条件。
- `fact_reversal` 从修复前 `STATEMENT_CANONICAL_MISMATCH: 18` 降为 `0`，门状态从 `FAIL` 变为 `PASS`。
- 整体 `verdict` 仍为 `BLOCKED`，未宣称整体转绿；既有 Schema 0.3、T07、elicitation/display、derived_closure、orphan、unclassified 等阻断保持存在。

## 2. 执行步骤

1. 在 `naming-claims-v2.yaml` 新增两项账本级 `snapshot_source`：
   - `outer`：`78acb4a9dbe2b49cf169f033b4d0596624c8a868`，tree `65fa00353f80bdf402d345357f26786d260d72ea`；
   - `naming-blackboard`：`5b8074394dbf34c4f25a793fcf2fc02f6a53d8c4`，tree `e4d80fba83987355cb9b5033042d5cd36a0ac6a8`。
2. 将 18 条 outer Claim 的 `source.source_revision` 从 `working_tree` 改为固定 revision；7 条 blackboard Claim 保持原 revision。
3. 将 25 条 Claim 的账本声明补为 `freshness_state: current`；当前四个 outer 源路径和三个 blackboard 源路径实测均为“钉点 = HEAD = 工作树”。
4. `FrozenSnapshot` 统一从账本 `resolved_revision` 读取 Git blob，并校验 40 位 revision、`merge-base --is-ancestor`、tree `root_hash` 与 Claim revision 绑定。
5. 新鲜度改为“钉点 vs HEAD vs 工作树”三向比较；当前态不漂移，工作树漂移与 HEAD 漂移反例均产生陈旧状态和阻断码。
6. manifest 身份输入只保留账本钉住的 `resolved_revision + root_hash`，不再把实时 HEAD 纳入 `snapshot_id/input_manifest_sha256`。
7. mutation runner 以 `naming-claims-v2.yaml` 为母本；派生账本使用运行期临时文件，授权写回仅限 baseline 与 9 个 `result.json`。

## 3. Fact_Reversal_18→0

### 3.1 修复前复现

在 `/tmp` 隔离副本中检出 `dde0eee` 原始 verifier 与原始 v2 账本：

- `verdict=FAIL`；
- `fact_reversal.status=FAIL`；
- `STATEMENT_CANONICAL_MISMATCH=18`；
- Claim ID 集合：`NMC-0001..0012`、`NMC-0017`、`NMC-0018`、`NMC-0019`、`NMC-0020`、`NMC-0023`、`NMC-0025`。

### 3.2 修复后

在当前工作树运行 `python3 03_Evolution/03_Decisions/naming-consolidation/verify_gates.py`：

- `verdict=BLOCKED`；
- `fact_reversal.status=PASS`；
- `fact_reversal.count=0`；
- `hash_mismatch=PASS/0`；
- `dangling_anchor=PASS/0`；
- 18 条 outer Claim 均读取 `outer@78acb4a9dbe2b49cf169f033b4d0596624c8a868`，4 个 outer 源 blob 全部存在。

## 4. 跨_HEAD_确定性

验证在 `/tmp/interopatlas-renderer-drift` 隔离副本完成；未移动当前 worktree 分支，未来态使用 `git commit-tree` 创建同树、空变更 commit。

| 状态 | HEAD | verdict | fact_reversal | canonical_projection_hash | fact_record_id 集合哈希 |
|---|---|---|---|---|---|
| 钉点 | `78acb4a9dbe2b49cf169f033b4d0596624c8a868` | BLOCKED | PASS / 0 | `a876d5c62d960db5715302b6ecb59b712c12d271e77a9a38d50116d73af6b439` | `1a80019e9232587acd0547682561f9f21574b5dee4142008400da15c10ef1023` |
| 当前 | `dde0eeeedc4a1d534fd5b66ba8f2e5001c3e3289` | BLOCKED | PASS / 0 | `a876d5c62d960db5715302b6ecb59b712c12d271e77a9a38d50116d73af6b439` | `1a80019e9232587acd0547682561f9f21574b5dee4142008400da15c10ef1023` |
| 未来空提交 | `855a86683bad4d3357e066f881c88cb73fc31e4c` | BLOCKED | PASS / 0 | `a876d5c62d960db5715302b6ecb59b712c12d271e77a9a38d50116d73af6b439` | `1a80019e9232587acd0547682561f9f21574b5dee4142008400da15c10ef1023` |

三态的 25 个 `fact_record_id` 按 Claim 顺序逐字节一致；`canonical_projection_hash` 逐字节一致。每个 HEAD 连跑两次，stdout 逐字节一致。

### 4.1 三向新鲜度反例

- 仅修改工作树 `NAMING_RECOVERY.md`：13 条相关 Claim 产生 `working_tree_drift`，并各产生 `BLOCKED_FRESHNESS_STATE_MISMATCH` 与 `BLOCKED_STALE_CURRENT_ASSERTION`。
- 将该源路径写入钉点之后的新 commit 且工作树与新 HEAD 一致：13 条相关 Claim 产生 `stale_at_head`，并产生同组阻断码。

## 5. 九项_Mutation_逐条核对

本次运行是决策文件 §3.6 授权写入；母本为 v2。基线 `verdict=BLOCKED`、Claim 数 25、`BLOCKED_ORPHAN_FILE=180`。

| # | 结果 | 定向检出数字 | 相对基线的唯一 ID / 路径差集 |
|---|---|---|---|
| 01 hash 篡改 | PASS | `ANCHOR_HASH_MISMATCH:1` | `NMC-0014` |
| 02 悬空行锚 | PASS | `DANGLING_LINE_ANCHOR:1` | `NMC-0014` |
| 03 证据冒充 | PASS | 三个 `EVIDENCE_MASQUERADE_*` 各 1 | `NMC-0020` |
| 04 静默关冲突 | PASS | `SUPERSESSION_CONFLICT_LINK_MISSING:1`；`AUTHORITY_INVERTED_SUPERSESSION:1` | `NMC-0005 → NMC-0013` |
| 05 数字反转 | PASS | `STATEMENT_NL_ALIAS_MISMATCH:1`；`STATEMENT_CANONICAL_MISMATCH:0` | `NMC-0014` |
| 06 删除 P0 禁令 | PASS | Claim `25→24`；`BLOCKED_ORPHAN_FILE 180→181` | 新增 orphan：`outer:02_Runtime/02_Tools/adaptive_naming/references/generation-capability-recovery-contract.md`；删除 ID：`NMC-0025` |
| 07 not_consolidable 自平账 | PASS | `NOT_CONSOLIDABLE_UNSTRUCTURED:1` | `NMC-0014` |
| 08 新增无来源 Claim | PASS | Claim `25→26`；source/canonical/fact extraction 阻断各按预期新增 | 唯一新增 ID：`NMC-MUT-ORPHAN` |
| 09 bundle 自登记 | PASS | `BLOCKED_ORPHAN_FILE 180→181` | 唯一新增 orphan：`outer:README.md` |

结论：9/9 mutation 均按“数字与 ID/路径集合”准则检出，不以总 verdict 代替定向核对。

## 6. 整体_VERDICT_与未闭合项

- 整体 `verdict` 诚实保持 `BLOCKED`。
- 现存主要阻断：`BLOCKED_SCHEMA_0_3`、`BLOCKED_STATEMENT_NL_SEMANTIC_REVIEW`、`BLOCKED_ELICITATION_UNRECONSTRUCTABLE`、`BLOCKED_ORIGIN_EXECUTION_JOB_UNRECONSTRUCTABLE`、`BLOCKED_ORPHAN_FILE`、`BLOCKED_UNCLASSIFIED_DOMAIN` 及 epoch 证据缺口。
- 本决策 §3 的 6 项阻断条件全部闭合；未发现属于本修复范围的未闭合项。
- 决策文件列出的非阻断后续项保持不改：索引态枚举与工作树 `document_role()`、位置型 line selector、v1/v2 语义分裂、GAP-01 fresh-clone 限制。

## 7. 交叉审核整改（oracle 化 + 母本入档）

整改日期：2026-09-16。

### 7.1 Runner_Oracle

- `run_mutations.py` 已为每项 mutation 声明预期门码、绝对数字、Claim ID 差集、门计数差集或 orphan 路径差集。
- 每项运行后机器比较相对 baseline 新增 details、Claim ID 增删和预期 code count；结果写入对应 `result.json` 的 `oracle` 块。
- baseline oracle 同时断言 `verdict=BLOCKED`、`fact_reversal=PASS/0`；任一 baseline 或 mutation oracle 失败时 runner 返回非零退出码。

### 7.2 真实_V2_母本入档

- 已删除 9 个 case 目录内陈旧的 `naming-claims.yaml`（schema 0.2）。
- 每个 case 现在留存实际运行输入 `naming-claims-v2.generated.yaml`，不再在运行结束后 unlink。
- 每个 `result.json` 的 `input_manifest.ledger_path` 均与同目录真实存在的 `naming-claims-v2.generated.yaml` 一致，可直接复核。

### 7.3 重跑证据

| 命令 | exit | 机器结果 |
|---|---:|---|
| `python3 verify_gates.py` | 2 | `verdict=BLOCKED`；`fact_reversal=PASS/0` |
| `python3 tests/mutations/run_mutations.py` | 0 | baseline oracle PASS；mutation oracle `9/9` PASS；`failed_mutations=[]` |

| mutation | oracle | assertion_count | failure_count |
|---|---|---:|---:|
| 01_hash_mismatch | PASS | 5 | 0 |
| 02_dangling_anchor | PASS | 5 | 0 |
| 03_evidence_masquerade | PASS | 7 | 0 |
| 04_silent_conflict_closure | PASS | 6 | 0 |
| 05_numeric_fact_reversal | PASS | 6 | 0 |
| 06_delete_p0_prohibition | PASS | 5 | 0 |
| 07_not_consolidable_self_balance | PASS | 5 | 0 |
| 08_source_less_claim | PASS | 10 | 0 |
| 09_bundle_self_registration | PASS | 5 | 0 |

结论：此前人工转写的“9/9”现已升级为 runner 自带 oracle 的机器断言；母本与 manifest 的可复核链路已闭合。
