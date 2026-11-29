# 最终收敛确认复审（S3 视角）— consolidated-v4 (v5)

> 文档性质：最终收敛确认轮。只判断一件事——是否还有**机制级**致命缺陷（会导致方案方向错误；预算/部署/实现待办/Owner 授权不算）。  
> 引用：`cv §x.y` 指向 `consolidated-v4.md`（v5）。

---

## 结论

**机制级收敛。**

v5 在 v4 三域架构与既有合同之上，补回了我与 S1/S2 在第三、第四轮指出的最后一个方向性缺口——"证据够不够"的硬门——并修正了 sealed 保护域的泄漏判定对象（从错误的原子证据隔离改为结论/组合路径隔离。两处均落成**单一规则 + 可机检门**，且与 v4 既有机制之间无逻辑矛盾、无不可达保证、无循环依赖。我逐条核对 v5 新增与既有合同的交互，未发现任何仍存活的、会导致方案方向错误的机制级缺陷。

v5 新增的三处机制修复：

1. `abstraction_floor` 对象化为不可省略硬门（K16/K17/M23）——阻断单 lineage 归纳与选择性取证；
2. sealed holdout 泄漏判定移到 gold 结论/组合路径/rubric 层，拆成 arm-P（正确保留证据）与 arm-U（未见来源接入/拒答）两个不可互相顶替的臂；arm-P 非空，否则 `NOT_RUNNABLE_SEALED_DOMAIN_EMPTY`；
3. 明确区分"正确保留证据"（归 arm-P）与"泄漏答案"（gold 结论/path/rubric 暴露即退役，不计入任一密封分）。

---

## v5 新增机制逐条核对（确认无机制级分叉）

### 1. `abstraction_floor` 对象化（修复 #16，cv §3.3.1）

- 晋升条件是合取：`|independent_lineage_ids| >= 2` ∧ `|source_revisions| >= 2` ∧ `counterexample_probe.scan_status == completed` ∧ 命中全部进入 `counterexample_set` 或绑定 `zero_hit_receipt`。
- 独立性按 `cv §1.1` 的 principal/failure-domain lineage 解析，"同一来源改名、复制或跨 epoch 不增加计数"——堵死了用复制样本凑 lineage 的 laundering。
- 确定性核在**完整 snapshot** 上重算 `scanned_unit_set_hash`（`cv §3.3.1` 条件 3），概率壳自填"已扫描"不得替代（对应 K16）。
- K16 把"独立 lineage 少于 2 / revision 少于 2 / 扫描未完成 / hash 不一致 / 命中未收齐 / 空反例集无 receipt"全部列入拒绝；M23 显式构造两种变异（单 lineage 单 revision 空反例集晋升 + 从已完成扫描删除已知反例）且"两种变异都必须被拒绝"。

机制自洽：单样本归纳在合取门下无法越过；且合取门不依赖任何未定义语义判定，全部可机检。不构成方向错误。

### 2. K17 阻断选择性取证（修复 #17，cv §3.3.1）

- 对 `fact × extractive|deductive → ASSERT_ALL` 的 bounded scope，确定性核必须用同一 predicate signature 扫描**反向断言与后继撤销记录**（cv §3.3.1 K17）。
- 仅取支持 anchor、回避同 scope 反向/更新 anchor → `BLOCKED_SELECTIVE_ANCHORING`。M23 第二变异（删除已完成扫描中一条已知反例）即检。

机制自洽：ASSERT_ALL 的全称承诺被反向/撤销扫描约束，与 #16 同根但不重复——#16 管归纳的"证据强度下限"，#17 管抽取全称事实的"同 scope 欠采样"。二者分工清晰，无重叠冲突。

### 3. arm-P / arm-U 结论层泄漏（修复 #13，cv §5.1）

- 泄漏判定从"原子证据与账本闭包有交集"改为 `leaked(Q) ⇔ gold_conclusion_hash ∈ visible_conclusions ∨ gold_derivation_path_hash ∈ visible_paths ∨ rubric_hash 已暴露`（cv §5.1.1）。
- **原子证据重叠不构成泄漏**（cv §5.1.1 末段 + K11 组 1）：arm-P 的测试目标正是"已保留证据能否推出未见组合结论"，证据重叠是预期而非缺陷。这闭合了我 reattack2-S3 指出的"整 corpus 闭包使每题泄漏 → 保护域被自身闭包清空"的空操作反例。
- arm-P 必须非空（cv §5.1.2 约束 4）：无一题通过泄漏审计 → `NOT_RUNNABLE_SEALED_DOMAIN_EMPTY`，不得静默塌成 public regression + arm-U 两路（K11 组 3）。
- arm-P（压缩保真分）与 arm-U（未见来源分）分开抽样、计分、发布，加权总分须同时披露两臂原始分母（cv §5.1.3 约束 3）。
- 结论/path/rubric 规范化无法计算、可见集合不完整或 issuer 不可验证时 → `BLOCKED_SEALED_LEAKAGE_AUDIT`，不得按"未发现泄漏"继续（cv §5.1.1）。

机制自洽：K11 三组对照（arm-P 保留 / leaked 退役 / arm-U 不计入保真）互斥且无遗漏；规范化不可算时 fail-closed 而非 pass-through，无 vacuous PASS。

### 4. 与 v4 既有机制的交互（无新矛盾）

- #13 的 arm-P 组合题生成器依赖 `cv §1.1` 独立评测域 issuer + K15 角色隔离（holdout issuer ≠ consolidator/enumerator/ledger publisher）。与 v4 三域 witness 一致。
- #16 的 `abstraction_floor` 由确定性核重算扫描，与 `cv §1.2` 事实抽取在核内、T06 从快照重导一致；`abstraction_floor` 字段本身进入 `cv §6.4` canonical_projection，受 K13 字段级差分约束。
- #17 的反向扫描由确定性核执行，与 §1.2 抽取在核内一致，不引入概率壳读回路径。
- generalization 组合表（#14）+ `abstraction_floor`（#16）形成两级门：组合合法 → 再 evidence floor；K14 管组合、K16 管强度，顺序明确无环。

---

## 我主动搜寻但仍未找到的机制级缺陷

- **arm-P 非空门是否导致"为凑题而弱化保护域"**：arm-P 要求"至少两个可独立引用的保护事实或事实+状态/例外边，且 gold 须经未暴露组合路径"（cv §5.1.2 约束 3）。该约束把组合题质量交给独立评测域按固定规则生成，且 issuer 受 K15 隔离。若评测域用单条可见 Claim 即可读出的题冒充 arm-P，K11 组 1 的"gold 不能由单条可见 Claim 直接读取"会拒收。属实现层质量，不构方向错误。
- **`abstraction_floor` 合取门是否过严到"任何 generalization 都不可晋升"**：这是校准问题，不属机制矛盾。设计明确"未满足任一条件只能停留 hypothesis/assessment_candidate"，而非方向错误；且命名语料含大量多事件多 revision 观察，合取门可被真实满足。
- **K17 是否遗漏 `conditional/IF_THEN` 事实的选择性锚定**：cv §6.2 要求 IF_THEN 的 extractor 必须显式产出 premise/conclusion 双 record，锚定为显式而非归纳，选择性取证风险集中于 generalization/ASSERT_ALL，已由 #16/#17 覆盖。非方向性缺口。
- **principal registry 信任根 / 双臂 runner / 成本数值**：均属 `cv §9.1` Owner/Governance 授权项或实现待办，机制内已正确要求"不得自我声明后立即生效 / NOT_RUNNABLE"，恰属本判定排除类。

以上均不落入"机制级致命缺陷"范畴：要么是语义判定/质量归 Reviewer 与实现层的既定分工，要么是信任根/参数化待办。

---

## 残留项归类（均不计入机制级判定）

按 `cv §9`：

- **Owner/Governance 授权项**：Schema 0.3 migration、成本数值 `B_abs/rho/U_max` 冻结、独立失败域介质、principal registry 信任根、具体 erase 集合、既有不可恢复 Claim 逐条裁定。
- **实现待办**：双 statement renderer、枚举器、事实抽取器、K14–K17 扫描器、arm-P/arm-U runner、principal registry/signature、双版本仲裁、staging transaction、隔离评测、恢复演练——全部 `NOT_RUNNABLE`，未 PASS。
- **下位参数化（不改机制方向，cv §9.3 已声明不再开放分叉）**：source contract → operator 的 fact record 映射规格、T07 Reviewer 组合与检出率、principal registry / arm-P 生成器 / 结论 path 规范化具体格式。

---

## 收敛判定

- 机制级新致命缺陷：**无**。
- 第四轮确认的 2 条机制级缺陷（holdout 闭包空操作、generalization 缺 evidence floor）与 1 条判据歧义（保留证据 vs 泄漏答案）在 v5 均已落成单一规则 + 可机检门（#13 arm-P/arm-U + K11 重定义、#16 abstraction_floor + K16、#17 选择性取证 + K17），且机制间无矛盾、无不可达保证、无循环依赖。
- 前序所有机制级缺陷（含 reattack2-S3 的 holdout 闭包空操作）在 v4/v5 均已闭合。
- 剩余未决项全部属于预算/部署/实现待办/Owner 授权/下位参数化，依本判定规则不计入。

**机制级收敛。**
