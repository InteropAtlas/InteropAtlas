# 命名状态候选入口

> Document Role: candidate_generated_view | Current-State Authority: none | Source: `naming-claims.yaml`
>
> 本文件尚未接管根入口，不拥有 Canonical acceptance 权限。状态来源仍可能分叉。

## L0：现在能确认什么

- [仓库恢复记录@`NAMING_RECOVERY.md:L152`] 已触发停止条件，不继续静默生成。<!-- claim:NMC-0006 -->
- [仓库恢复记录@`NAMING_RECOVERY.md:L161`] 当前记录的最大未知是 `.com` 二级市场预算与质量/成本优先级。<!-- claim:NMC-0023 -->
- [外部运行时源@`naming-blackboard/candidates.md:L3`] 黑板记录另一条状态：14 个存活候选已暂停并保留。<!-- claim:NMC-0013 -->
- [仓库测试状态@`organization-naming-411-state.yaml:L8`] 411 快照仍写作 `process_review`，并明确暂停生成。<!-- claim:NMC-0017 -->
- [仓库方法合同@`NAMING_RECOVERY.md:L38`] 任何 `generate` 前必须恢复能力包并创建 Generation Contract。<!-- claim:NMC-0004 -->
- [仓库方法合同@`NAMING_RECOVERY.md:L173`] **只读 L0 不构成 Generation Capability Recovery，不得 generate。**<!-- claim:NMC-0012 -->
- [外部运行时源@`candidates.md:L39`] 黑板 14 项的商标注册库状态未评估；“存活”不等于商标可用。<!-- claim:NMC-0016 -->
- **UNRESOLVED**：以上来源的当前动作尚未完成独立裁定；不得静默选一条覆盖其他来源。
- **GAP-01**：14 候选原文不在外层 clone；黑板 HEAD 为 `5b80743`，当前无可验证 remote。

## L1：行动规则

- [仓库恢复记录@`NAMING_RECOVERY.md:L11`] 当前 Owner-visible 形态优先单词或连写专名；这是可失效的当前记录。<!-- claim:NMC-0003 -->
- [外部过程规则@`process-ledger-v2.md:L47`] 外部证据不足两个独立 job 时，不得晋升 stable 规则。<!-- claim:NMC-0022 -->

### 任何 generate 前缺一不可

- `NAMING_RECOVERY.md` [仓库规则@RECOVERY §9]<!-- capability:NMC-0007 -->
- `02_Runtime/02_Tools/adaptive_naming/SKILL.md` [仓库规则@RECOVERY §9]<!-- capability:NMC-0008 -->
- `02_Runtime/02_Tools/adaptive_naming/references/word-formation-strategies.md` [仓库规则@RECOVERY §9]<!-- capability:NMC-0009 -->
- `02_Runtime/02_Tools/adaptive_naming/references/generation-capability-recovery-contract.md` [仓库规则@RECOVERY §9]<!-- capability:NMC-0010 -->
- `GAP-LIVE-FRESHNESS`：当前任务直接 Owner 反馈 / Name Job 必要上下文 [动态指针@RECOVERY §9]<!-- capability:NMC-0011 -->

## L2：证据地图

- `NMC-0001`–`NMC-0012`、`NMC-0023`：根 `NAMING_RECOVERY.md` 的目标、当前动作与接管规则。
- `NMC-0013`–`NMC-0016`：黑板候选 lineage；35 原始、14 存活、暂停且商标未评估。
- `NMC-0017`–`NMC-0018`：411 状态快照 lineage；`process_review`、`generation_paused: true`。
- `NMC-0019`–`NMC-0020`：方法线批次 lineage；16 项，不与黑板 14 项合并计数。
- `NMC-0024`–`NMC-0025`：Owner 决策请求边界与 Generation Contract 一手控制条款。
- 每条锚点、局部 SHA-256、冲突边与失效条件见 `naming-claims.yaml`。

## L3：历史与迁移

- 分层规则：`superseded_by` 有值且 `reconstructability=in_repo` 时直接进入 L3，不再因旧的 blocking/current 字段上浮。
- 三份 digest 已标为 `historical_generated_view`，仅作镜像指针，不再断言当下状态。
- `process-ledger-v2.md` 记录 v1 留在黑板 git 历史。<!-- claim:NMC-0021 -->
- 迁移顺序固定为 **Add → Compare → Authorize → Retire**。
- 根 `NAMING_INDEX.md`、`NAMING_RECOVERY.md` 尚无 Document Role 头标；Phase A 禁止改写，故仍属 `unclassified`。
- 待决：`UNRESOLVED-1`、`UNRESOLVED-2`、`UNRESOLVED-3`；缺口：`GAP-01`、`GAP-LIVE-FRESHNESS`。
