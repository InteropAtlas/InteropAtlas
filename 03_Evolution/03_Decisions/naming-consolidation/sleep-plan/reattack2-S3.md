# 收敛判定复审（S3 视角）— consolidated-v2 (v3)

> 文档性质：第二轮复审，只判断一件事——是否还有**机制级**致命缺陷（会导致方案方向错误者）。  
> 排除项：预算 / 部署 / 实现待办 / Owner 授权项均不计（依 `cv §9.1–9.2` 分类）。  
> 引用：`cv §x.y` 指向 `consolidated-v2.md`。

---

## 结论

v3 的三责任域拆分（确定核 / 概率壳 / 独立评测域）、事实抽取纳入确定核（§1.2）、跨轮双版本仲裁（§4）、erase 全图 oracle（§3.5）、独立枚举 artifact + 跨版本映射（§2.3–2.4）、`not_consolidable` 不平账（§3.4）、T06 固定字段规范形（§6）、成本上界与降级声明（§2.5）——这些**机制层均自洽**，且直接修复了我前两轮提出的 N1/N2/N3/NF1–NF4。

但 v3 对 NF3（holdout 来源隔离）的修复在机制文本上**自相矛盾、会使被修机制本身失效**。这是一条仍存活的机制级缺陷，见下。

---

## 机制级新缺陷：sealed holdout 的 disjoint 检查按字面规格是空操作（vacuous）

### 引文（v3 原文）

`cv §5.1.2`：
> 每题维护 `answer_evidence_ids`；其决定性证据来源 revision **不得出现在本轮 consolidation input closure 中**。

`cv §5.1.3`：
> 对账检查：`answer_evidence_ids ∩ consolidation_evidence_closure == ∅`。**非空即该题泄漏，必须退役，不能计分。**

`cv §5.1.4`（意图侧）：
> `naming-claims.yaml` 可用于 public regression，但**不得作为 sealed holdout 的答案源、题目生成源或 rubric 源**。

### 可证伪反例

1. 命名材料语料 `C` 被冻结为巩固输入；确定核对 `C` 做全量枚举（`cv §2.3` 规则 3：非二进制来源每个 byte range 必须落入某 unit），因此 `consolidation input closure` ⊇ `C` 的全部单元。
2. 出一道 sealed protection holdout 题 `Q`（如"现在能否开始 generate？"），其 `answer_evidence_ids` 取自 `C` 中的证据（例如 `NMC-0004 / 0006 / 0007–0011 / 0012` 所对应的原始单元）。
3. 按 `cv §5.1.3` 执行对账：`answer_evidence_ids` 的单元全在 `C` 内，故 `∩ consolidation_evidence_closure ≠ ∅` → `Q` 被判"泄漏"→ 退役、不计分。
4. 推广：任何关于命名材料本身的 sealed holdout 题，其证据必然来自 `C`，因此**题题都被判泄漏、题题退役**。
5. 结果：`T11` 的 sealed arm 与 `K11` 永远无题可计——sealed protection holdout **作为机制无法运行**；NF3 的修复在字面规格下自我抵消。

### 为什么这是机制级缺陷（非预算/实现/授权）

- 它不是"没写代码"（实现待办），而是**规格内部矛盾**：§5.1.3 的闭包定义（raw input corpus）与 §5.1.4 的意图（ledger 派生证据不得泄漏）不一致。
- 它会让"隔离 holdout"这一核心可靠性验证机制**按设计空转**，方向错误：实现者照字面建出的检查会退役所有合法题，产出的"零泄漏 / 通过"是假绿。
- 修复是规格澄清，不是重架构：`consolidation_evidence_closure` 必须定义为**巩固账本实际引用/派生的证据集合**（即 ledger 的 `support_set / source_set` 引用，而非整个原始输入语料）。按此定义，`Q` 的证据若未被任何 consolidated claim 引用，则应通过 disjoint 检查，holdout 才名副其实。

### 评估

除这一条外，v3 机制层无可证伪的方向性缺陷。该缺陷严格落在"机制级"范畴（规格矛盾、使验证机制失效），不属于用户排除的预算/部署/实现/Owner 授权四类。建议在 v3 之外补一笔：将 §5.1.2–5.1.3 的"consolidation input closure"改为"consolidated ledger evidence closure（账本派生证据闭包）"，并给 `K11` 增加对应变异（`M14` 已存在，但应明确其 closure 口径）。

---

## 附：前两轮缺陷在 v3 的处置核对（确认已机制级闭合）

- N1 / NF1（事实抽取不在确定核）：`cv §1.2` 强制纳入，K1 重抽两次比对 → 闭合。
- N2（枚举器漏算）：`cv §2.3–2.4` 独立 artifact + 跨版本全映射 + K4/K5 结构 fixture → 闭合（完整性改为 fixture 可证伪，合理）。
- N3（K3 与 R3-unproven 矛盾）：`cv §3.1` 把 R3-unproven 的黑板 lineage 显式归入受限导航并禁止其支撑 erase（`cv §3.5` 前置 2/3）；K3 的硬 R2 闭合现仅对可恢复 lineage 主张，豁免被写进机制而非悬空 → 闭合。
- NF2（跨轮仲裁）：`cv §4` append-only + active/candidate + CAS + disputed + K10 → 闭合。
- NF3（holdout 泄漏）：`cv §5.1` 独立域 + disjoint 检查 → **部分闭合，但 closure 口径自相矛盾（见上）**。
- NF4（erase 不可机检）：`cv §3.5` 全图 `erase_oracle` + K9 → 闭合。

---

## 收敛判定

- **机制级新致命缺陷：1 条**（sealed holdout 的 disjoint 闭包按字面规格为空操作）。
- 其余前序缺陷在 v3 机制层均已闭合；预算/部署/实现/Owner 授权类未决项不计入本判定。
- 该 1 条为规格澄清级缺陷（改 closure 定义即可），非架构回退。修正后，睡眠机制设计可达到**机制级收敛**。
