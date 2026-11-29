# 最终收敛判定复审（S3 视角）— consolidated-v3 (v4)

> 文档性质：最终收敛轮。只判断一件事——是否还有**机制级**致命缺陷（会导致方案方向错误；预算/部署/实现待办/Owner 授权不算）。  
> 引用：`cv §x.y` 指向 `consolidated-v3.md`。

---

## 结论

**机制级收敛。**

v4 把前序所有机制级缺陷（含本轮复审指出、上一轮尚未闭合的 4 项）都落成了**单一规则 + 可机检门**的设计合同，且彼此之间无逻辑矛盾、无不可达保证、无循环依赖。我据此轮复审逐机制核对，未发现任何仍存活的、会导致方案方向错误的机制级缺陷。

---

## 逐机制核对（确认无机制级分叉）

1. **确定核含事实抽取 + 双 statement（修复 #1/#12）**：`cv §1.2` 把抽取纳入确定核；`cv §6.1–6.3` 将 `statement_canonical`（确定核机械派生、归 T06 精确不动点）与 `statement_nl`（概率壳、归 T07 双向蕴含）拆开。`statement_canonical` 的派生仅依赖 anchor fact records + 固定 operator 表（`cv §6.2`），"前置 record 类型不满足必须 BLOCKED，不能改用自由文本补齐"——堵死了我前两轮指出的"概率壳把语义判断洗进确定核" laundering 路径。T06 不读回 `statement_nl`（`cv §6.3` 表），重导与语义等价解耦。机制自洽。

2. **跨轮双版本仲裁（修复 #2）**：`cv §4` append-only + active/candidate + CAS + disputed + K10。相反 candidate 必须 `disputed`，不得覆盖 active；可机械晋升仅限字段不变且只增 support/修锚点/更新 freshness，语义与 P0/冲突/权限变化进独立 Reviewer。机制自洽。

3. **holdout 账本派生证据闭包（修复 #3/#13，即我 reattack2-S3 指出的 vacuous 闭包）**：`cv §5.1` 将闭包从"整个冻结语料"改为"从 ledger 的 `support_set/source_set` 引用出发的传递闭包"（`cv §5.1` 定义 + 约束 1"不把未被引用的原始 corpus 单元自动纳入"）。K11 两组对照（未引用单元题不得退役；账本派生题必须退役）闭合了我上一轮的空操作反例。机制自洽。

4. **generalization 合法组合表（修复 #14）**：`cv §3.3.1` 仅 `assessment×conditional/gap` 允许跨事件归纳，其余 `claim_type×assertion_mode` 组合一律禁止；K14 机器拒绝。其"本修复可证伪反例"（A/B/C 无冲突→不得生成 `fact×negation`"不存在冲突"）被组合表 + K14 闭合。机制自洽。

5. **三域身份 witness（修复 #15）**：`cv §1.1` 签名 `issued_by` + 版本化 principal registry + 跨 epoch lineage；K15 四条件阻断换马甲/自审自发。自我声明身份 → `BLOCKED_IDENTITY_WITNESS`；同 `independence_domain_id` 只算同失败域。机制在"存在受治理 registry"前提下自洽（registry 信任根本身属 `cv §9.1` Owner/Governance 授权项，不计入机制分叉）。

6. **其他既有机制（v3 已闭合、v4 保持）**：快照隔离 K2、原子发布 K3、独立枚举 artifact + 跨版本全映射 K4/K5、成本上界与降级声明 K6、P0/L0 双向约束 K7、`weight` 落点 K（Schema 0.3）、`not_consolidable` 不平账 K8、erase 全图 oracle K9、R1 双基线 K12、T06 固定字段规范形 K13——均自洽，且彼此无冲突。

---

## 我主动搜寻但仍未找到的机制级缺陷

- **散文事实抽取的"语义判断"残留**：散文 span 由概率壳提议、确定核按固定规则归一化，但归一化不验证 span→fact 蕴含。然而该职责被正确分配到独立 Reviewer 的 T04（蕴含检查），且 `statement_canonical` 只由 anchor fact records 机械派生——设计从未声称"重导 ⇒ 语义真"，故不构成方向性矛盾。
- **generalization 的语义 Gate 内容**：`cv §3.3.1` 注 3"P0/Gate/权限结论不得由 generalization 产生"主要靠类型组合表 + Reviewer 守门，无独立机械 gate。这属于语义判定归 Reviewer 的一贯分工，非机制分叉。
- **闭包是否覆盖"从 ledger 的 claim 文本推导答案"**：`cv §5.1` 约束 4 自承只证明"答案未由账本证据派生"，不证明模型未看原文/无参数记忆——范围恰当，未过度声称。
- **principal registry 信任根**：属 `cv §9.1.3` 授权项，机制内已正确要求"不得自我声明后立即生效"。

以上均不落入"机制级致命缺陷"（会导致方向错误）范畴；它们要么是语义判定归 Reviewer 的既定分工，要么是信任根/参数化/实现层待办。

---

## 残留项归类（均不计入机制级判定）

按 `cv §9`：`Schema 0.3 migration`、`B_abs/rho/U_max` 冻结、独立失败域介质、principal registry 信任根、具体 erase 集合、既有不可恢复 Claim 逐条裁定——全部为 **Owner/Governance 授权项或实现待办或预算/部署决策**，恰属本次判定明确排除的类别。各 source contract → operator 的 fact record 映射规格、T07 Reviewer 组合与检出率、principal registry 格式——为**下位参数化**，不改变机制方向（`cv §9.3` 已声明不再开放分叉）。

---

## 收敛判定

- 机制级新致命缺陷：**无**。
- 前序所有机制级缺陷（含 reattack2-S3 的 holdout 闭包空操作）在 v4 均已落成单一规则 + 可机检门，且机制间无矛盾、无不可达保证、无循环依赖。
- 剩余未决项全部属于预算/部署/实现待办/Owner 授权/下位参数化，依本判定规则不计入。

**机制级收敛。**
