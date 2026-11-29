# 最终收敛确认复审（S3 视角）— consolidated-v5 (v6)

> 文档性质：最终收敛确认轮。只判断一件事——是否还有**机制级**致命缺陷（会导致方案方向错误；预算/部署/实现待办/Owner 授权不算）。  
> 引用：`cv §x.y` 指向 `consolidated-v5.md`（v6）。

---

## 结论

**机制级收敛。**

v6 在 v5 三域架构与既有合同之上，修复了我与 S1/S2 在第五轮指出的 3 条根问题——v5 的 `abstraction_floor` 仍把证据独立性放在**不可机械判定**的 `lineage`/actor 轴（可自填、可复制样本凑数），且 K17 只覆盖 `ASSERT_ALL` 漏掉 P0 禁令的欠采样。两处均落成**单一规则 + 可机检门**，且与 v5 既有机制之间无逻辑矛盾、无不可达保证、无循环依赖。我逐条核对 v6 新增与既有合同的交互，未发现任何仍存活的、会导致方案方向错误的机制级缺陷。

v6 新增的三处机制修复：

1. **证据独立性改走 job 轴（修复 #16）**：`origin_job_id / job_root_id / observed_event_id / source_series_id / mirrors_of` 只能由 source contract 或独立 job/event registry 产出，确定性核重算，概率壳自填仅作 proposal 不计入；同 job 的 v3/v4 snapshot/replay 折叠到同一 `job_root_id`；缺失/多根/成环 → `BLOCKED_UNPROVEN_INDEPENDENCE`。
2. **观察事件去重 + pair witness（修复 #17）**：多份转述/镜像/摘要先按 `observed_event_id` 折叠，再与独立 job 合取；两 job 复述同一事件仍不得穿透。
3. **K17 扩到四类 P0 operator（修复 #18）**：`ASSERT_ALL / NOT / MUST_NOT / IF_THEN` 均须扫描同 scope 的相反断言、例外、后继撤销/override、authority 更新；P0 禁令不再成漏扫区。

---

## v6 新增机制逐条核对（确认无机制级分叉）

### 1. job 轴独立性（修复 #16，cv §1.2 / §3.3.1）

- 晋升计数主轴改为 `independent_job_ids`，机械定义 `canonical_job = registry_root(job_root_id)`、`countable_job = job_role==observation_origin ∧ evidence_origin==external_to_consolidation ∧ mirrors_of==null ∧ hash valid`（cv §3.3.1 机械定义）。
- 概率壳提交的 job/event 清单"只能作为 proposal，不能作为计数输入"（cv §3.3.1 条件 4）；K16 要求 validator 从 source contract / enumerator / job-event registry **重算**（cv §3.3.1 K16）。堵死 v5 的 lineage 自填 laundering。
- `evidence_origin=external_to_consolidation` 的机械条件 = 输出已在本 epoch 冻结 manifest 且 `created_by_epoch_id != current_epoch_id`（cv §1.2 点 3）；睡眠循环自产摘要/反例/评测一律 `consolidation_internal` 计 0。防止巩固自造证据刷计数。
- 映射缺失/多根/成环/hash 不一致/contract 冲突 → `BLOCKED_UNPROVEN_INDEPENDENCE`（cv §1.2 点 5），fail-closed 而非按 0 冲突放行。
- 实盘代入（cv §3.3.2）：现有 25 条 Claim 的 provenance 字段全为 0，结果只能是 `BLOCKED_UNPROVEN_INDEPENDENCE`，是失败关闭而非编造通过。

机制自洽：独立性从不可判定轴改为可重算、可 fail-closed 的 registry 派生轴；信任根问题交回 §9.1 Owner/Governance（属本判定排除类）。不构成方向错误。

### 2. 观察事件去重 + pair witness（修复 #17，cv §3.3.1）

- 条件 2 要求 `|observed_event_ids| >= 2`；同一 Owner 反馈/同一外部观察/同一现实状态变化，不论被多少 job/文件/revision/actor 转述，按稳定 `observed_event_id` 只计一次（cv §3.3.1 条件 2）。
- pair witness `independent_job(a,b) = canonical_job(a) != canonical_job(b) ∧ observed_event_id(a) != observed_event_id(b)`。
- 形式验证：当 `|independent_job_ids| >= 2` 且 `|observed_event_ids| >= 2` 同时成立时，必存在一对 anchor 在 job 与 event 上均不同（否则所有 present job-event 组合必落在同一事件，反推 `|observed_event_ids| == 1` 矛盾）。故条件 1+2 已蕴含 pair witness，无"两计数均达标却无真独立对"的漏网缝隙。
- 修复 #19 反例（J1/J2 转述同一 E1）：两 provenance 的 `observed_event_id` 同为 E1，pair witness 不成立，必须拒晋升 —— 被条件 2 + K16 闭合。

机制自洽：事件轴阻断"转述穿透"，与 job 轴合取后既非冗余空操作、亦无矛盾分支。

### 3. K17 扩到四类 operator（修复 #18，cv §3.3.1 / §6.2 / §7.1 T26）

- K17 扫描域从 `ASSERT_ALL` 扩为 `ASSERT_ALL | NOT | MUST_NOT | IF_THEN`；表显式列出每类 operator 必扫的反向/后继形态：ASSERT_ALL→否定实例/scope 例外/后继更正；NOT→正向实例/后继成立/scope 收窄；MUST_NOT→ALLOW/MAY/RESUME/解除/撤销/authority 更新/适用期结束；IF_THEN→premise 例外/conclusion 否定/条件被替代/后继 override（cv §3.3.1 表）。
- 扫描覆盖 Claim anchor 之后直到 snapshot 终点的同 scope 记录（snapshot 不可变故确定性）；命中项必须进入 `counterexample_set / exception_set / conflict_with / predecessor-successor` 之一。
- 与 generalization 组合表（#14）无重叠：K17 四 operator 全部来自 `fact × extractive|deductive`（cv §6.2），generalization 用 `OBSERVED_PATTERN_CONDITIONAL / OBSERVED_RECURRING_GAP`，两者 scope 互斥，无双重门冲突。
- 修复 #20 反例（三条"已暂停"后一条"已解除"，只取前三条生成 MUST_NOT）→ 必命中后继撤销并 `BLOCKED_SELECTIVE_ANCHORING`；M25c 同构覆盖 NOT/IF_THEN。

机制自洽：选择性取证防护从单一全称事实扩到全部 P0 operator，且不与组合合法性、abstraction_floor 形成循环或矛盾。

---

## 与 v5 既有机制的交互（无新矛盾）

- v6 的 holdout / arm-P / arm-U / K11 结论层泄漏（v5 #13）**原样保留**（cv §5.1 与 v5 逐字一致），未因 job/event 改动受损；arm-P 非空门与 `NOT_RUNNABLE_SEALED_DOMAIN_EMPTY` 仍成立。
- `observation_provenance` 纳入 `canonical_projection`（cv §6.4），K13 要求改变 `observation_provenance` 必须产生非空 T06 差集；§6.2 稳定排序新增 `job_root_id / observed_event_id`，与"provenance 为确定性核输出"原则一致，不与 T06/T07 分工冲突。
- 三域角色隔离（principal/failure-domain）与证据独立性（job/event）在 cv §1.1 末段被**显式分清两轴**：前者只回答"谁能发布/评审/仲裁"，后者由 §3.3.1 回答"观察是否独立"，互不替代。无概念混用。
- abstraction_floor 的 4 个计数（job≥2 / event≥2 / series≥2 / revision≥2）属校准强度，方向保守，不构成逻辑矛盾；且 series/revision 仍由 registry 派生、缺失即 BLOCKED。

---

## 我主动搜寻但仍未找到的机制级缺陷

- **registry 能否正确去重"两系统记录同一事件"**：若同一现实事件被 git commit 与黑板的 job/event registry 赋成不同 `observed_event_id`，事件计数可能被通胀。但该去重职责正确委托给 source contract / job-event registry，且 cv §1.2 点 5 对 registry 冲突 fail-closed；registry 物理格式属 cv §9.3.3 下位参数化/Owner 授权，不构机制分叉。
- **四计数 ≥2 在真实语料是否可满足**：属 provenance census/迁移（实现待办，cv §9.2），不可满足时正确返回 `BLOCKED_UNPROVEN_INDEPENDENCE` 或 `NOT_RUNNABLE`，非方向错误。
- **现有 25 条 Claim 全部 BLOCKED 后 generalization 是否被旁路为 assessment 仍被当事实**：cv §3.3.1 明文"只能停留 hypothesis/assessment_candidate，不得进入 candidate/active，也不得以更保守措辞绕过"，且 P0/Gate/权限不得由 generalization 产生；属 validator 实现守门，非机制矛盾。
- **principal registry 信任根 / job-event registry 格式**：均属 cv §9.1 / §9.3 授权项与参数化，机制内已正确要求"不得自我声明后立即生效 / 缺失即 BLOCKED"。

以上均不落入"机制级致命缺陷"范畴：要么是 registry 信任根/参数化/迁移的既定分工，要么是 fail-closed 的诚实状态。

---

## 残留项归类（均不计入机制级判定）

按 `cv §9`：

- **Owner/Governance 授权项**：Schema 0.3 migration、成本数值冻结、独立失败域介质、principal registry 信任根、job/event registry 物理格式与去重语义、具体 erase 集合、既有不可恢复 Claim 逐条裁定。
- **实现待办**：只读 provenance census、job/event registry 与 source contract 映射、现有 25 条 Claim 迁移、双 statement renderer、枚举器、事实抽取器、K14–K17/T26 扫描器、arm-P/arm-U runner、principal registry/signature/K15、双版本仲裁、staging transaction、隔离评测与恢复演练——全部 `NOT_RUNNABLE`，未 PASS。
- **下位参数化（不改机制方向，cv §9.3 已声明不再开放分叉）**：逐来源 provenance 映射表、T07 Reviewer 组合与检出率、registry 物理格式、arm-P 生成器与结论/path 规范化。

---

## 收敛判定

- 机制级新致命缺陷：**无**。
- 第五轮确认的 3 条根问题（lineage/actor 轴不可判定、转述穿透、K17 漏 P0 operator）在 v6 均已落成单一规则 + 可机检门（#16 job 轴 + K16/T25、#17 observed_event_id + pair witness、#18 K17/T26），且机制间无矛盾、无不可达保证、无循环依赖。
- 前序所有机制级缺陷（含 reattack2-S3 的 holdout 闭包空操作、reattack4-S3 的 abstraction_floor）在 v4/v5/v6 均已闭合。
- 剩余未决项全部属于预算/部署/实现待办/Owner 授权/下位参数化，依本判定规则不计入。

**机制级收敛。**
