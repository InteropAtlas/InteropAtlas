# 最终收敛确认复审（S3 视角）— consolidated-v6 (v7)

> 文档性质：最终收敛确认轮。只判断一件事——是否还有**机制级**致命缺陷（会导致方案方向错误；预算/部署/实现待办/Owner 授权不算）。  
> 引用：`cv §x.y` 指向 `consolidated-v6.md`（v7）。

---

## 结论

**未收敛——存在 1 条机制级致命缺陷。**

v7 唯一的机制新增（跨整轮巩固循环的独立性闭包，cv §1.2 / §3.3.1 / §3.3.3）的**闭包方向未钉死且三处表述自相矛盾**：把"节点自身完整传递闭包命中已发布睡眠产物"当成排除条件。该判据在字面（全可达闭包）读法下，会把**只是被上一轮巩固摘要引用过的真实外部观察**也回溯判为非独立，从而与 cv §结论点 1 的明确目标（"只有流水线发布的 artifact 及其任意派生后继"带 `consolidation_derived`，外部来源应保持 external）直接冲突，并在多轮后使归纳门退化为永久 BLOCKED。这是方向错误，不是实现/参数化。

---

## 机制级缺陷：跨轮闭包方向错误，真实外部来源被回溯取消资格

### 涉事原文（三处自相矛盾）

- **目标（cv §结论点 1）**："所有由睡眠/巩固流水线发布的 artifact 及其任意派生后继必须带永久 `consolidation_derived=true`……跨轮存放、复制、转录、重放、重命名、人工整理或新 job/event 身份都不能洗白。"——只排除**流水线产物及其派生后继**（下游）。
- **cv §1.2 点 5（external 判据）**："`evidence_origin=external_to_consolidation` 的机械条件是：来源合同证明**该节点及其 producer job 的完整传递闭包不命中任何已发布睡眠/巩固 artifact**，且 `consolidation_derived=false`。"
- **cv §3.3.1 条件 1（计数前提）**："只有 `job_role=observation_origin && evidence_origin=external_to_consolidation && consolidation_derived=false`，**且其 producer job 不在任何 `published_epoch_artifact` 的 producer/derivation 闭包内**时才可计数。"
- **cv §3.3.1 K16**："任一 anchor **可达已发布睡眠产物**……必须拒绝进入 candidate。"

### 方向错在哪里

目标只要求排除"已发布睡眠产物的**派生后继**（下游）"。但三处判据的实际闭包方向是：

1. §1.2 点 5 用"**该节点自身**的完整传递闭包不命中已发布产物"——节点的完整传递闭包包含其**下游后继**；一旦该外部观察被某摘要引用，摘要（已发布）就落入节点闭包 → 节点"命中已发布产物" → 失 external。
2. 条件 1 用"`published_epoch_artifact` 的 producer/derivation 闭包"——该闭包从已发布摘要**向上走到其来源与 producer**（S→O→J_O），于是外部观察 O 的 producer J_O 落入闭包 → 排除 O。
3. K16 用"anchor **可达**已发布产物"（anchor→published 正向）——按 cv §1.2 点 4 的边方向（派生边从 S 指向 O，即 S→O），正向路径 O→S 并不存在，故 K16 此句实际抓不到任何下游；它既未正确表达"已发布可达 anchor"（下游），也与其余两句方向相反。

即：**条件 1 与 §1.2 点 5 把"被引用过的上游外部来源"误当排除对象；K16 的"anchor 可达 published"方向又写反，抓不到下游派生。** 三句对"同一道门"给出互不兼容、且至少有一个与目标相悖的判据。

### 可证伪反例（starvation）

- 设 O 是真实外部观察（`origin_job_id=J_O` 外部、`observed_event_id=E_O` 外部、从非巩固流水线产出），从未被巩固产物生成。
- 轮 E1（巩固）发布摘要 S 引用 O（`S.source_set=[O]`、`S.consolidation_derived=true`、S 为已发布睡眠产物）。
- 轮 E2 欲把 generalization G 晋升，用两个锚：O 与 O'（O' 为另一个同样真实的外部观察，也曾被某摘要引用）。
- 按 §1.2 点 5 字面：O 的完整传递闭包含其下游后继 S（已发布）→ O "命中已发布睡眠产物" → `evidence_origin` 不得为 external；条件 1 首合取项 `evidence_origin=external_to_consolidation` 已不成立 → O 不计入 countable_job。O' 同理。
- 结果：G 尽管由两个**真实独立外部证据**支撑仍被拒。
- 推广：经过足够多轮，所有外部观察迟早被某摘要引用 → 全部失 external → 归纳门**永久 BLOCKED**，直接否证 cv §结论点 1"只排除流水线产物及其派生后继"的承诺。

### 为何是方向错误（非实现/参数化）

- 正确合同应为：闭包**以已发布睡眠产物为根、向下游（派生后继）走**；只有当"某已发布产物可达该 anchor"（anchor 是巩固产物或派生后继）时才取消其 external 资格。上游被引用的真实来源应保持 external——这正是 §结论点 1 的字面目标。
- v7 把根放在 anchor 自身并取其"完整传递闭包"（含下游），或把根放在已发布产物却向上走来源，均偏离目标；且三处表述互不兼容。这是设计合同的**方向性规格缺陷**，不是预算/部署/实现待办/Owner 授权（本判定明确排除类）。
- 该缺陷是 NEW：v6 只排除"本轮自产"（`created_by_epoch_id != current`），v7 收口为"排除整轮"，但收口时把闭包方向写反/写歧，制造了新的方向错误。

---

## 与既有机制的其余交互（无额外机制分叉）

- 二阶归纳禁令（cv §3.3.1 点 4 + `anchor.inference_type != generalization`）：方向正确，与 closure 修复正交；其本身无矛盾。
- `consolidation_derived` 永久标记沿 `derived_from/predecessor/successor/...` 祖先→当前传播（cv §1.2 点 4）方向自洽，只影响下游派生，不影响上游来源——这正是 K16/条件 1 应与之对齐的正确方向，反证 v7 闭包判据写反。
- erase（cv §3.5 `consolidation_derivation_dependencies`）、arm-U（cv §5.1.3 排除 `consolidation_derived` 闭包）、不可恢复 support set（cv §9.1）统一接线方向一致，均正确依赖下游派生闭包；它们的正确性恰恰反衬"induction 计数用上游闭包"是同一闭环内的不一致。

---

## 残留项归类（仍不计入机制级判定）

按 `cv §9`，以下仍属排除类，不因本缺陷改变：

- **Owner/Governance 授权项**：Schema 0.3 migration、成本数值冻结、独立失败域介质、principal registry 信任根、具体 erase 集合、既有不可恢复 Claim 裁定。
- **实现待办**：双 statement renderer、job/event registry、`published_epoch_artifact` registry、`consolidation_derived` DAG/closure hash、现有 25 条 Claim 迁移、K14–K17/M26 扫描器、arm-P/arm-U runner、原子发布与恢复演练——全部 `NOT_RUNNABLE`，未 PASS。
- **下位参数化**：逐来源 provenance 映射表、closure 物理格式、T07 Reviewer 组合与检出率（cv §9.3）——但"闭包方向必须根于已发布产物、向下游走"不应留作参数化，而应在合同层钉死。

---

## 收敛判定

- 机制级新致命缺陷：**有 1 条**——跨轮独立性闭包的**方向未钉死且三处表述自相矛盾**（cv §1.2 点 5 / §3.3.1 条件 1 / K16），字面读法会把"被巩固摘要引用过的真实外部观察"回溯判为非独立，与 cv §结论点 1 目标冲突并使归纳门退化为永久 BLOCKED。可证伪反例如上（O 被 S 引用后失 external，多轮后全部门锁死）。
- 修复方向：闭包须以已发布睡眠产物为根、向下游派生后继走；仅当已发布产物可达该 anchor（其为巩固产物或派生后继）时才取消 external 资格；上游被引用的真实来源保持 external。钉死后与 `consolidation_derived` 祖先→当前传播（cv §1.2 点 4）、erase/arm-U/support 统一接线方向一致。
- v4/v5/v6 已闭合的 holdout 闭包空操作、abstraction_floor job/event 轴、K17 四 operator 覆盖等机制级缺陷在 v7 保持不变、无回归。
- 其余未决项全部属于预算/部署/实现待办/Owner 授权/下位参数化，依本判定规则不计入。

**未收敛（1 条机制级方向缺陷待修）。**
