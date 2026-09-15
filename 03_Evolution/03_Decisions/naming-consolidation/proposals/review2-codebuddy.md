# review2-codebuddy — 合成草稿 v2 复审（仅核对上轮反对项）

> 复审人：P2 / codebuddy。对象：`synthesis-draft-v2.md`。
> 范围：只核对 `review-codebuddy.md` 提出的反对项是否被正确处理。逐条标「已解决 / 仍反对 / 有新问题」。

---

## ① 上轮三处「反对」（冲突决议表层面）

**1. 「年龄是否自动降层」— 否决 P2 的 +90 天变瘦（误读 tier + 静默丢弃 T3 测试）**
→ **已解决**。
- v2 §1.3 显式承认 v1 把 P2 简化成「年龄驱动降层」是误读，并还原 `tier(authority, recency, decision_relevance, superseded)` 四因子形状；`recency` 明确降为非主导复查信号，只算 `review_due`，不单独改层（对应 §9.3 B02）。
- v2 §6.4 补了我要求的**正向规则驱动测试**：写入 `superseded_by`+`reconstructability=in_repo` 必入 L3、提升 `decision_relevance=current` 必入 L0；同时保留「年龄不降层」反向夹具（对应 §9.3 B10）。原 P2 T3 的诉求（证明分层真由规则驱动）已被覆盖，且做了可证伪双向断言。

**2. 「碰撞是否必须人为分歧」— 否决 P2 碰撞存在性硬门槛（移除正向异构性检测器）**
→ **已解决**。
- v2 §5.1 给出了明确的正向异构性信号：≥3 抽取 Agent、≥2 provider/model family、三套不同 prompt 模板（forensic/ops/method-v1）、每角色 ≥2 独占 source item 且 source subset 两两不完全相同、抽取期互不读、collision-report 记录 provider/model/prompt ID/hash/source manifest。
- v2 §5.2 进一步要求三份独立输出哈希均存在且不同，且每对方案至少提交一个字段级/优先级函数级/测试断言级攻击，无分歧须记录反例夹具（对应 §9.3 B04、§9.2 Q08）。比 P2 原「强制造分歧」更稳，且保留了可审计的异构证据。

**3. 「优先级是否包含 authority」— authority 只裁决冲突、排序/分层不用（悄悄改掉 P2 tier() 且未记否决）**
→ **已解决**。
- v2 §1.3.3 把 `authority` 作为**可见性下限**重新纳入分层：仍生效的高权威禁止动作/授权边界不得低于 L1，直接约束下一动作时进入 L0；最终函数 `layer = f(decision_relevance, superseded, reconstructability, authority_floor)`。
- §9.3 B03 明确把此记为「authority 从 tier() 静默删除 → 采纳并修正」，承认了上轮决议表未提 P2 的遗漏。P2 的 `authority_tier` 输入被恢复且显式标注。

---

## ② 上轮结论中的三条「必须修订」（非决议表但属反对级）

**4. §3.3.3「时间不降层」与 P2 T3 冲突，且缺规则正向测试**
→ **已解决**（同①-1，§6.4 双向夹具）。

**5. §3.1.5「较旧入口提高 25%」回归门槛（错误/虚弱）**
→ **已解决**。
- §9.3 B12 / §9.1 C22 / §9.2 Q18 共同处置：取消「总正确数提高 25%」的拍脑袋阈值；旧版对照降为**公平次级可失败证据**（同 Agent、同题集、同预算；排除 GAP/未决题；新版准确率不得低于旧版且成本 ≥20% 改进，允许旧版胜出）。§6.7 落实。

**6. UNRESOLVED 漏列「Owner-explicit 但 Logseq 不可读」硬约束如何进 L0；§3.5 唯一状态源缺 scope**
→ **已解决**。
- Logseq 悖论：§9.3 B05 采纳并修正为确定性政策——仓库已接受规则按仓库来源可进 L0/L1；未转述的 Owner 原话只进 L1/GAP，不假冒 `owner_explicit`。§2.3.7 也以 `external_unread` 结构约束落地。
- scope：§9.3 B06 把唯一性检查限定为「显式活跃投影域」（Document Role metadata），黑板一手源单列域，不纳入外层计数。§4.2/§4.3 落实。

---

## ③ 上轮其余质疑/漏洞（已确认被处理，列证）

- **P2 五类「耐久方法/易变候选」洞察流失**（④新问题 A）→ §1.4 + §9.3 B01 新增 `artifact_class` 与 `decay_class`，SKILL 与方法线同属 `facet: output` 仍被明确分开。**已解决**。
- **schema 字段重叠无交叉约束**（③）→ §2.3 拆分 `claim_type`≠权威、`owner_blocking` 派生、`layer` 重算、`lineage` 禁合并。**已解决**（B08）。
- **迁移前唯一性必红误杀**（③）→ §4.3 分阶段：`NOT_APPLICABLE_UNTIL_AUTHORIZED`，不冒充绿也不计完成。**已解决**（B09）。
- **账本越权升 Canonical**（v1 隐患）→ v2 §1.1 固定为 Proposed Traceability Index，明确低于 Canonical YAML。**已解决**。
- **迁移越权**（v1 隐患）→ Phase A 只新增，迁移拆为独立授权 Gate（§3.3、UNRESOLVED-3）。**已解决**。

---

## ④ 是否有新问题

本轮反对项均闭环，**无新的反对项**。两处轻微注记（不构成反对）：
- §9.3 **B11** 把「14/16 应继续列 UNRESOLVED」记为我的立场，但我在 review-codebuddy 中并未主张此点（我认定 v1 将该项列为 UNRESOLVED 是「正确」的，仅要求禁止合并计数）。属审核追踪表的轻微误归因，不影响方案。
- §6.7 保留旧版对照为次级证据是合理的；其「成本改进 ≥20%」阈值仍带一定任意性，但已非主门且不达标仅标次级失败，可接受。

---

## 结论

上轮三处反对 + 三条必须修订**全部已解决**，且的处理质量高于最低要求（如 §6.4 补了双向可证伪测试、§5 给了可审计异构信号）。**收敛**：无仍反对条目。
