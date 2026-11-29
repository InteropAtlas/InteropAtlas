# Naming_Consolidation_Final_Status

状态日期：2026-09-16  
文档角色：命名材料整理元任务最终状态与跨 Agent 交接入口  
当前治理状态：技术收口完成；Canonical 接受、严格独立性与灾难恢复仍受既有 Gate 约束

## 1. 一句话状态

命名材料整理剩余 5 项待办与 renderer 漂移修复已完成本轮收口；mutation `9/9` 已由 runner oracle 机器断言恢复可信，三异构交叉审核均为「有条件通过」，整体诚实边界继续保持 `BLOCKED / NOT_RUNNABLE`，不得解释为 Canonical、T11、T14、T07 或生产发布能力已转绿。

## 2. 五项待办逐项结论

| # | 待办 | 本轮结论 | 证据与边界 |
|---|---|---|---|
| ① | 冷启动复测 | 本轮全新三异构复测（新总管、3 个全新 Agent）：codex（gpt-5.6-sol）`6/6`、中位读取 2；qoder（qfmodel）`6/6`、中位读取约 2；codebuddy（hy3-x）`6/6`、中位读取 3 | 三方零虚构 fresh-clone 可达路径、零目录遍历越界；结论：账本重建（renderer 修复后）未破坏入口 [`NAMING_STATUS.md`](NAMING_STATUS.md) 的秒定位。旧记录：[`tests/cold-start-recheck.md`](tests/cold-start-recheck.md) |
| ② | Holdout 双臂 | harness 可运行，但 `K11=MIXED`；control2 的完整 gold 结论注入未触发退役；`T11=NOT_RUNNABLE_HOLDOUT_ISOLATION` | 实现：[`holdout/holdout_arms.py`](holdout/holdout_arms.py)；报告：[`tests/holdout-arms-report.md`](tests/holdout-arms-report.md)。无独立访问边界、无模型在环，Schema 0.3 禁令字段分支仍不可运行 |
| ③ | 跨轮仲裁 / 原子发布 | CAS、双版本、disputed 与同文件系统原子发布完成协议级演示；不等于真实 v2 集成或生产发布 | 实现：[`arbitration/`](arbitration/)；报告：[`tests/arbitration-atomic-publish-report.md`](tests/arbitration-atomic-publish-report.md)。`single_publish_commit` 与外部失败域 hash 托管均为 `NOT_RUNNABLE` |
| ④ | R3 演练 | git bundle 副本恢复验证通过：5 个关键已提交文件 sha256 一致；严格 R3 / T14 未通过 | 报告：[`tests/r3-recovery-drill.md`](tests/r3-recovery-drill.md)。同主机同磁盘、源未失效、未覆盖未提交改动；黑板无 remote，诚实标记「未做」 |
| ⑤ | Elicitation | 历史不可重建；25 条 Claim 继续保持 `unreconstructable`，不伪造 spontaneous / elicited 或 no-display receipt | 报告：[`tests/reconsolidation-report.md`](tests/reconsolidation-report.md)。本轮选择诚实留白，后续只能从真实现场开始记录 intake、presentation 与 no-display 证据 |

## 3. Renderer_漂移修复

### 3.1 结果

- 修复前 `dde0eee` 基线：整体 `verdict=FAIL`，`STATEMENT_CANONICAL_MISMATCH=18`。
- 修复后：整体 `verdict=BLOCKED`，`fact_reversal=PASS/0`；18 条 outer Claim 固定读取 `78acb4a9dbe2b49cf169f033b4d0596624c8a868`。
- `78acb4a`、`dde0eee` 与不触碰四个源路径的未来空提交三态下，`fact_record_id` 集合与 `canonical_projection_hash` 逐字节一致。

### 3.2 Mutation_可信度

- [`tests/mutations/run_mutations.py`](tests/mutations/run_mutations.py) 已内建 oracle，逐项声明预期门码、数字与 Claim ID / orphan 路径差集；任一断言失败即非零退出。
- 9 个 case 的陈旧 schema 0.2 `naming-claims.yaml` 已删除；实际运行的 `naming-claims-v2.generated.yaml` 与 `result.json` manifest 均已入档并校验 SHA-256。
- 最新重跑：verifier `exit=2 / BLOCKED / fact_reversal PASS 0`；mutation runner `exit=0`，baseline oracle PASS、mutation oracle `9/9 PASS`、`failed_mutations=[]`。

完整执行证据：[`tests/renderer-drift-fix-execution.md`](tests/renderer-drift-fix-execution.md)。

## 4. 交叉审核留痕

### 4.1 治理判定

据本轮总管组织的 codex、qoder、codebuddy 三异构交叉审核汇总，三项产出均获得「有条件通过」；该判定表示证据与诚实边界可接受，不表示所有 Gate 已通过，也不授予 Canonical acceptance、Owner/Governance 权限或生产发布资格。

### 4.2 四条硬伤整改

| 硬伤 | 整改状态 | 诚实说明 |
|---|---|---|
| Mutation 缺机器 oracle | 已闭合 | runner 现机器断言相对 baseline 的预期码、数字和 ID/路径差集，失败返回非零 |
| Case 内陈旧 v1 母本 | 已闭合 | schema 0.2 夹具已删除，真实 v2 派生母本与 manifest 同步入档 |
| 发布指针非原子、M13 注入盲区 | 已闭合于协议演示范围 | 指针改为原子写，增加二次故障注入与缺失文件检测；仍仅证明单文件系统协议模型 |
| dispute 复位 / 零集成 / T07 代理未披露 | 已整改为显式边界 | 已披露零真实 v2 集成与 `semantic_key` 等值代理；dispute 复位设为显式未实现 Gate，调用即拒绝，不冒充已闭合 |

### 4.3 仍保留的降级项

- Holdout 的 gold 结论字面泄漏检测曾被 control2 证伪；补丁未经隔离评测域与真实 T07 witness 证明，`K11` 不得升为 PASS。
- Arbitration 是合成夹具上的协议模型；disputed Claim 尚无获授权的复位路径，Reviewer / Owner Gate 调用与真实 v2 账本接入未实现。
- 原子发布未生成单一 Git 发布 commit，也没有独立失败域 hash 托管；R3 仅为同机 bundle 样本恢复。

## 5. 当前诚实边界

| 边界 | 当前状态 | 不得宣称 |
|---|---|---|
| Schema 0.3 合同字段 | `BLOCKED`：`protection_class`、`is_stop_condition`、`retrieval_policy` 等仍缺 | 不得宣称 P0 禁令、停止条件与检索权重分支已完整运行 |
| T07 语义见证 | `BLOCKED`：无独立双向蕴含 witness；现有 `semantic_key` 仅是代理 | 不得宣称语义等价、兼容晋升或 gold 改写泄漏已被真实证明 |
| Elicitation / derived closure / epoch | `BLOCKED`：历史 intake、display、producer job/root、identity/cost/registry 证据未证明 | 不得把 Git 引入 commit 当原始执行 provenance，也不得推断无诱发 |
| Holdout 独立性 | `NOT_RUNNABLE_HOLDOUT_ISOLATION`：同 UID、同仓库、sealed 文件可被遍历 | 不得宣称 T11 或独立评测域存在 |
| 发布失败域 | `NOT_RUNNABLE`：无外部失败域 hash 托管、无单一发布 commit | 不得冒充生产级原子发布或跨失败域可恢复 |
| Fresh clone / 黑板恢复 | `GAP-01 BLOCKED`：`naming-blackboard` 无可验证 remote，外层仓库不跟踪 | 不得宣称 fresh clone 可重建完整 lineage 或严格 R3 / T14 已通过 |

## 6. 新_Agent_秒定位

1. **命名域当前入口**：先读 [`NAMING_STATUS.md`](NAMING_STATUS.md)，判断命名工作当前状态、稳定入口与 Gate。
2. **整理元任务入口**：再读本文件 [`FINAL_STATUS.md`](FINAL_STATUS.md)，了解五项待办、renderer 修复、交叉审核与诚实边界。
3. **证据报告清单**：按任务读取 [`tests/reconsolidation-report.md`](tests/reconsolidation-report.md)、[`tests/cold-start-recheck.md`](tests/cold-start-recheck.md)、[`tests/holdout-arms-report.md`](tests/holdout-arms-report.md)、[`tests/arbitration-atomic-publish-report.md`](tests/arbitration-atomic-publish-report.md)、[`tests/r3-recovery-drill.md`](tests/r3-recovery-drill.md)、[`tests/renderer-drift-fix-execution.md`](tests/renderer-drift-fix-execution.md)。

不要从私人聊天、临时终端输出或隐藏 Agent 状态恢复项目事实；若本文件与 Master Design、`PROJECT_STATE.md`、Issue / PR 或 Canonical Source of Truth 冲突，按仓库既定 Source of Truth 层级裁定。

## 7. 未_Commit_声明

本文件及本轮命名材料整理、renderer 修复、holdout、arbitration、R3 与交叉审核整改产出尚未执行 Git commit；统一留痕、提交身份、Reviewer / Owner 接受与后续发布由总管按治理流程执行。
