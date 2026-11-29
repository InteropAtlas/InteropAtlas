# 最终收敛确认复审（S3 视角）— consolidated-v7 (v8)

> 文档性质：最终收敛确认轮。只判断一件事——是否还有**机制级**致命缺陷（会导致方案方向错误；预算/部署/实现待办/Owner 授权/下位参数化不算）。  
> 引用：`cv §x.y` 指向 `consolidated-v7.md`（v8）。

---

## 结论

**机制级收敛。**

v8 收口了我 reattack6-S3 指出的唯一机制级缺陷（跨轮闭包方向歧义反向污染上游真实外部来源），并把该判据钉死为**唯一方向**：污点只沿 `已发布睡眠产物 → 派生后继` 的正向边传播，`Claim → source` 的引用/消费边不传播污点，上游被引用的真实外部来源保持 external；registry 冻结点钉入 `epoch_projection`。三处此前自相矛盾的文字（cv §1.2 点 5 / §3.3.1 条件 1 / K16）现在方向一致、且 M28 正是我 reattack6 反例的可机检化。v8 新增的 event 级 elicitation 门（#20）是**附加安全轴**，只使晋升更严、fail-closed 于缺失记录，未引入方向错误，亦不与 job/event 轴冲突。

我逐条核对，未发现任何仍存活的、会导致方案方向错误的机制级缺陷。

---

## reattack6 缺陷的闭合核查（确认修复）

reattack6-S3 的三处不一致文字与反向污染路径，v8 全部改写并一致：

1. **cv §1.2 点 4（污点方向）**："`consolidation_derived` **只沿正向派生边传播**：边方向固定为 `published/parent artifact → derived child`……`source_set / support_set` 的 `Claim → source` 是引用/消费边，不是污点传播边；**被引用的上游真实外部来源不得因引用后继存在而失去 external 身份**。"——直接钉死我指出的方向错误，并明文保留上游来源 external。
2. **cv §1.2 点 5（external 判据）**："`evidence_origin=external_to_consolidation` 的机械条件是：`consolidation_derived=false`，且**不存在任一已发布睡眠/巩固 artifact 能沿正向派生边到达该节点或其 producer job**。"——根在已发布产物、向下游走，正是我要求的正确方向；原"该节点自身完整传递闭包"的双向读法被废除。
3. **cv §3.3.1 条件 1**："只有 …… `evidence_origin=external_to_consolidation && consolidation_derived=false`，且**不存在已发布巩固产物沿正向派生边到达该 anchor 或 producer job** 时才可计数……**上游真实来源仅因被 Claim 引用不得计 0**。"
4. **cv §3.3.1 K16**："任一**已发布睡眠产物可沿正向派生边到达 anchor**……必须拒绝进入 candidate……**上游真实外部来源即使曾被 published Claim 引用，仍可计数**。"
5. **机械定义（cv line 438）**：`forward_derivation_ancestors(anchor) ∩ published_sleep_artifacts == ∅`——方向干净的合取项。
6. **M28（cv line 983）**：正是 reattack6 反例的夹具化——"A/B 是被往轮 Claim 引用的真实外部来源，C 是新外部来源；发布新 registry 版本后重跑旧 epoch……A/B 必须仍为 external，Claim 及派生后继保持 derived；旧 epoch 必须消费 `epoch_projection` 钉定的 registry hash，否则 `BLOCKED_PROVENANCE_REGRESSION`"。

reattack6 的"O 被 S 引用后失 external、多轮后全部门锁死"反例，在 v8 下：G1（published）的污点边是 `published → derived child`，A/B 是 G1 的**上游来源**而非派生后继，正向闭包从 G1 出发**到达不了** A/B → A/B 仍 external，可照常计数。原方向错误已消除，无回归。

---

## v8 新增 elicitation 门（#20）的逐条核对（确认无机制级分叉）

### 1. 机制定义

- 每个观察事件在 intake 由**非 consolidator** 主体登记 `event_mode / prompted_by_publication_ids / displayed_set_hash / intake_issued_by`（cv §1.2 点 9–10）。
- `abstraction_floor` 新增第 8 合取：`|non_elicited_anchor_ids| >= 2`，且至少一对 anchor 同时满足不同 `canonical_job`、不同 `observed_event_id`、且 `event_mode=spontaneous`（cv §3.3.1 条件 8、机械定义 `promotion_pair`）。
- `elicited` 锚可进 `counterexample_set` 或带 `exposure_dependency` 的旁证，**不得贡献晋升计数**（cv line 429、§6.1 `exposure_dependency`、§3.3.1 允许项 4）。
- 缺失/冲突/自证 spontaneous → `BLOCKED_UNPROVEN_ELICITATION`，不得默认 external、不得把 unknown 当 spontaneous（cv §1.2 点 10）。

### 2. 是否方向错误 / 是否制造新漏洞

- **附加约束，只增不严**：elicitation 轴与 job 轴、event 轴合取（promotion_pair 三轴全需满足），不削弱既有门；不会造成误晋升。
- **不饿死合法证据**：elicited 定义为"producer 被展示过 consolidation_derived 发布物或其选定集合"；未被循环暴露的真实独立外部观察仍为 spontaneous，可正常计数——与闭环外部性目标（cv §结论点 1）一致。
- **antitrust / 角色隔离**：intake witness 必须 ≠ consolidator / 展示集选择者 / Claim proposer（cv §1.2 点 9），与既有三域 K15 同一信任模型；若 consolidator 自任 intake witness 即被 K15/角色隔离挡下。这是 principal registry 信任根问题（cv §9.1 授权项，本判定排除类），非机制分叉。
- **二阶归纳禁令保持**（cv §3.3.1 允许项 4、M26）：generalization 派生物不得作独立证据，与 elicitation 正交。

### 3. 我主动搜寻的边界情形（均未构成方向错误）

- **"发布但不记录展示"致外部反馈漏标 elicited**：若 consolidator 发布而未登记 display 事件，外部观察者自行阅读后反馈按机械定义记 spontaneous。这是 elicitation 检测的覆盖边界（暴露未被显式 recorded display 捕捉），但其利用需 consolidator 与 intake witness 共谋，已被 K15 角色隔离 + principal registry 信任根覆盖；属 cv §9.3 下位参数化/信任根，不构机制方向错误。
- **语义复述洗白（把归纳结论写进新外部来源再当 spontaneous 锚）**：provenance/exposure 轴本就不捕捉纯语义复制，此限制自 v5 job 轴起一贯存在、非 v8 回归，且 design 的 fail-closed（缺 intake 记录即 BLOCKED）限制了其利用面。非 v8 新方向错误。
- **elicitation 轴与 job/event 轴叠加致全部门锁死**：仅当全部外部观察均被循环暴露才会发生，而"未被暴露的真实独立观察"在定义上保持 spontaneous，故不会退化；与 reattack6 已修复的"引用即污染"属不同机理。

综上，elicitation 门为机制自洽的附加安全轴，无新方向错误。

---

## 与既有机制的其余交互（无额外机制分叉）

- 三域架构、T06/T07 双 statement、`abstraction_floor` job/event 轴、K17/T26 四 operator 反向扫描、arm-P/arm-U 结论层泄漏、erase/arm-U/support 统一接线——v8 均原样保留或仅增量接线（cv §3.3.3 项 4、§3.5、`consolidation_derivation_dependencies`），无回归。
- `epoch_projection` 现钉入 `published_artifact_registry_hash` 与 `event_intake_registry_hash`（cv §6.4、K1），消除了"registry 冻结点未钉死"子问题，与 M28 配套 fail-closed（`BLOCKED_PROVENANCE_REGRESSION`）。
- `derivation_closure_hash`、`consolidation_derivation_roots` 纳入 `abstraction_floor` 与 `canonical_projection`，K13 覆盖，T06 字节级可重导一致。

---

## 残留项归类（仍不计入机制级判定）

按 `cv §9`，以下仍属排除类，不因本判定改变：

- **Owner/Governance 授权项**：Schema 0.3 migration、成本数值冻结、独立失败域介质、principal registry 信任根、已发布/intake registry 物理格式与历史展示集合重建、具体 erase 集合、既有不可恢复 Claim 裁定。
- **实现待办**：双 statement renderer、job/event/event-intake/published-epoch-artifact 四类 registry、正向 `consolidation_derived` DAG/closure hash、现有 25 条 Claim 的 provenance/elicitation census/migration、K14–K17/T26/T27/M26–M28 扫描器、arm-P/arm-U runner、原子发布与恢复演练——全部 `NOT_RUNNABLE`，未 PASS。
- **下位参数化（cv §9.3 已声明不再开放分叉）**：逐来源 provenance/elicitation 映射表、T07 Reviewer 组合与检出率、registry 物理格式、M26–M28 runner 实际结果均**未证明**。

---

## 收敛判定

- reattack6-S3 指出的 1 条机制级方向缺陷（跨轮闭包方向歧义反向污染上游真实外部来源）在 v8 已落成单一规则 + 可机检门：正向派生污点（cv §1.2 点 4–5 / §3.3.1 条件 1 / K16）、引用边不传播、registry hash 钉入 `epoch_projection`、M28 反例化；三处文字方向一致、无内部矛盾、无回归。
- v8 新增 event 级 elicitation 门（#20 / T27 / M27）为附加安全轴，机制自洽，未引入方向错误。
- 机制级新致命缺陷：**无**。
- 其余未决项全部属于预算/部署/实现待办/Owner 授权/下位参数化（含四类 registry 与 M26–M28 未运行），依本判定规则不计入。

**机制级收敛。**
