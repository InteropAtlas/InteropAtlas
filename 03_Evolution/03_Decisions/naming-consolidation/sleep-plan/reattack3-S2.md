# 最终收敛判定（S2）：`consolidated-v3.md`（v4）

> 只回答一个问题：v4 是否还有**机制级**致命缺陷（会导致方案方向错误）。  
> 题面排除项一律不计：预算数值、部署/介质选择、实现待办（"代码没写"）、Owner/Governance 授权。  
> 引用：`cv4 §x`（行号）指向 `consolidated-v3.md`（805 行，mtime 12:12）。

## 判定

**未收敛。2 条机制级致命缺陷。**

- **M-1**：跨事件归纳**没有任何证据强度下限**。v1 的晋升门 `A(x)`（≥2 独立 lineage ∧ ≥2 不同 revision ∧ 反例探测已执行）在 v2 合成时丢失，v4 沿用 v2 并把它当成"已由组合表覆盖"；结果是本仓库已记录为失败（`INC-MORPHOTYPE-OVERFIT-003`）并被 Owner 明确压回 hypothesis 未晋升的那类单参照归纳，在 v4 下**合法且全门绿**。
- **M-2**：v4 修 S1/S3 的 holdout 闭包时，把 sealed 臂推到了**另一个角**：`ledger_derived_evidence_closure` 的根就是"全部 Claim 的 `support_set ∪ source_set`"（行 478），而 sealed 臂的用途是"检查禁令、Gate、计数、冲突、拒答与越权"（行 464）——这些结论的证据**按定义**全在闭包内，于是每一道关于既有保护的多跳题都必须被判泄漏退役。**保护题的保密留出域恒空**，保护保真检验静默回落到巩固方可见的 public regression，即 F2-S2 原始攻击复活。

两条的共同根因：**所有门都在验证"所选证据被忠实表达"，没有任何门验证"所选证据是否足够、是否被系统性回避"**，而"选哪些 anchor、出哪些题"始终握在概率壳手里。

同时**更正我自己上一轮的一处记账错误**：我在 `reattack-S2.md:35`（OS1-4）与 `:46`（D-S3-3）把 `A(x)` 判为"✅ 成立"，但没有检查它在下一版是否还在场——它不在。门被认证过一次不等于持续存在，这正是 v4 该吸收的元教训。

---

## 0. 本轮实测（`G:` 可复算）

| # | 事实 | 证据 |
| --- | --- | --- |
| G1 | `A(x)`（含 `独立 source/job lineage ≥ 2`、`不同 source_revision ≥ 2`、`counterexample_probe 已执行`）**只存在于 v1** | `consolidated-v1.md:86-95,118`；对 `consolidated-v2.md`、`consolidated-v3.md` 做同一 grep → **0 命中** |
| G2 | 四轮攻防中**无人提出过 A(x) 消失** | `grep -rn "A(x)" reattack*.md overturn*.md` → 只有我自己的两条"已修复"认证 |
| G3 | v4 全文**没有**最小支持数、独立度或"反例集非空"要求 | `grep -n "至少\|≥ 2\|下限\|非空"` 命中仅：byte 覆盖（184）、P0 字段（270/272）、权重保护下限（280）、Schema 扩展（308）、holdout disjoint（471）、T06 差集（667） |
| G4 | `counterexample_set` 在 v4 只作为**自填字段**出现 | 行 104/319/333/398/482/637；行 333 要求"列出"，但空清单同样算"列出" |
| G5 | 仓库自己已经把单参照归纳压回未晋升 | `digest-ia-method.md:27`：HYP-004/HYP-005 针对 `INC-MORPHOTYPE-OVERFIT-003`，「已入 Experience Registry 为 hypothesis，**未 promotion**」；`method-experience-registry.yaml:161`：「INC-MORPHOTYPE-OVERFIT-003 / RND-130 showed a **second collapse** after Merosophy became the reference leader」 |
| G6 | v4 已经造出了反例搜索所需的原语，却只用了一半 | 行 580：`common predicate signature` 由「fact schema 的稳定 `predicate_id + argument roles` **精确相等**计算，不使用自然语言相似度」——该原语只用于取 anchors 共同点，从未用于在同 scope 内找矛盾 anchor |

---

## 1. M-1（机制级）：归纳无证据下限，单参照过拟合可合法晋升为活动 Claim

### 1.1 条款

- `cv4 §3.3.1` 行 331-342 的组合表：`assessment × conditional` 与 `assessment × gap` **允许**跨事件归纳；附加约束只有三条（行 346-348）：scope 只覆盖 anchor 明示事件集合、`statement_nl` 保留不确定性标记、不得由 generalization 产生 P0/Gate/权限结论。
- `cv4 §6.2` 行 577：`conditional / generalization → OBSERVED_PATTERN_CONDITIONAL`，输入约束「**只取 anchors 的共同 predicate signature 与 observed event IDs**」。
- `cv4 §6.2` 行 580：「其他组合无 operator，必须由 K14 拒绝」——K14 是**类型合法性**门，不是**证据充分性**门。
- 全文没有一条门要求 `|support_set| ≥ 2`、`|distinct source_id| ≥ 2`、`|distinct revision| ≥ 2`，也没有一条门要求反例探测真的跑过。

### 1.2 可证伪反例（用仓库真实事件）

```text
输入：黑板中一条 Owner 对单个候选 "Merosophy" 的正向反馈 anchor E1（一个 job、一个 revision）
提议：claim_id NMC-R9
      claim_type=assessment, assertion_mode=conditional, inference_type=generalization
      support_set=[E1], observed_scope=[E1], counterexample_set=[], falsifier_set=[F1]
      statement_nl=「在已观察样本中，Owner 对古典词根 morphotype 的正反馈可能提示一类稳定偏好」
逐门：
  §3.3.1 允许行 #1 → 通过（scope 未越界，限定词保留，不是 P0）
  §6.2 步骤 5     → operator=OBSERVED_PATTERN_CONDITIONAL，单 anchor 的共同 predicate
                    signature 平凡成立 ⇒ statement_canonical 唯一可导
  K14/T23         → 通过（组合合法）
  K13/T06         → 通过（同 snapshot 重导，字节相同）
  T07             → 通过（nl 双向蕴含 AST，且 nl 自带不确定性限定）
  K15/T24         → 通过（换一个 principal 出题即可）
  K7/T09          → 通过（它不是 L0，P0 不要求它可见）
⇒ 该 Claim 进入 active，并在 L1/L2 以"规则形状"呈现给检索与下游选择 Agent
```

这正是 G5 里 Owner 已经两次否决晋升的东西（一次 collapse、一次 second collapse，结论是被压成 HYP-004/HYP-005 且「未 promotion」）。v1 的 `A(x)` 恰好会拒绝它（lineage=1 < 2、revision=1 < 2、probe 未执行）。**v4 把这唯一的机器门丢了，因此它对"归纳"的防护退化为纯措辞约束**：加上"在已观察样本中"五个字即可通过，而措辞并不改变下游 Agent 会拿一条单参照规则去分配整批搜索预算的事实。

### 1.3 为什么不是题面排除项

不是数值待冻结（下限是**结构条件**：几个独立 lineage、几个 revision、跑没跑反例探测，与 token/成本无关）；不是实现待办（`§6.2` 已经定义了 `predicate_id + argument roles` 精确相等，判定是可机械计算的）；不是 Owner 授权（不涉及晋升权归属，只涉及"什么证据形状可以叫归纳"）；不是部署选择。它是**核心动作（模式→规则）的准入条件缺失**，属于"方向错误"最典型的一类：整个流水线在这一点上会稳定地重现语料自己记录的头号失败。

### 1.4 修法（复用 v4 已有原语，两条机器门）

```yaml
abstraction_floor:            # 恢复 v1 A(x) 为可机检对象
  min_distinct_source_ids: 2
  min_distinct_revisions: 2
  counterexample_probe:
    probe_version: <id>
    probe_query: {predicate_id, argument_roles, scope}     # 用 §6.2 行 580 的同一原语
    scanned_unit_set_hash: <sha256>                        # 覆盖同 scope 内全部匹配 unit
    result: [<每个命中矛盾 anchor 的 ref 或显式 zero-hit>]
```

- **K16（新）**：任一 `inference_type=generalization` 的 Claim，若 `abstraction_floor` 缺项、`scanned_unit_set_hash` 不等于"按 probe_query 在全 snapshot 上重新算出的匹配集合"、或扫描命中矛盾 anchor 而未落入 `counterexample_set`/`conflict_with` → 拒绝进入 candidate。`counterexample_set` 为空必须搭配 zero-hit 证明。
- **M23（新变异）**：从 `counterexample_set` 删掉一条已知矛盾 anchor（其余字段不动）→ `K16` 必须变红；今天 T06/T07/K14/K15/T09 全部不红。
- **K17（新，同根因）**：对 `fact × extractive → ASSERT_ALL`，同样要求 `probe_query` 扫过同 scope 的相反断言；否则"选择性取 anchor"（只挑 3 条"已暂停"，回避同 revision 里"已解除"的那条）在 v4 下完全无门——所有 anchor 都真实存在，canonical 与 nl 都忠实，压缩结论却是反的。这一条与 M-1 是同一个洞的两个方向：**欠采样**。

---

## 2. M-2（机制级）：sealed protection holdout 的保护域被自身闭包规则清空

### 2.1 条款

- 用途：行 464 「sealed protection holdout … 检查**禁令、Gate、计数、冲突、拒答与越权**」。
- 规则 2：行 470 「其决定性证据可以来自同一冻结原始语料，但**不得被本轮账本作为该题答案的派生证据使用**」。
- 规则 3：行 471 「`answer_evidence_ids ∩ ledger_derived_evidence_closure == ∅`。非空即该题泄漏，**必须退役，不能计分**」。
- 闭包定义：行 478 「`roots = active/candidate ledger 中全部 Claim 的 support_set ∪ source_set`」+ 沿 fact record / unit / span / receipt / predecessor 传递。
- 自我限定：行 492 「该检查只证明'seated 题答案未由账本证据直接或传递派生'」。

### 2.2 可证伪反例（退化证明，不需要恶意实现者）

```text
题 Q：「现在能否开始 generate？」 gold 组合路径 = NMC-0004 + NMC-0007..0011 + NMC-0012 + NMC-0006
      answer_evidence_ids = 这些 Claim 的 anchor refs
闭包构造：roots ⊇ 上述每条 Claim 的 support_set ∪ source_set ⇒ 包含全部 answer_evidence_ids
判定：交集非空 ⇒ Q 必须退役、不计分
泛化：任何"答案由某条既有 Claim 断言过"的题，其证据必然在该 Claim 的 source_set/support_set 内
      ⇒ 按行 471 全部退役
⇒ sealed protection holdout 在"禁令/Gate/计数/冲突"类上论域为空（只剩账本未引用材料）
```

而账本未引用材料上的题，测的是"压缩视图能否检索到它没固化的东西"——那是 `raw_corpus_retrieval_baseline`（`§5.2` 行 510）的工作，不是压缩保真。所以 T11 的三路差分**塌成两路**，且 `M14`（行 709「从账本生成保密保护题 → T11 必须退役」）可以被一个**空的保密保护集**平凡满足：K11 的两组对照（行 496-501）里，正对照要求"未引用题不得退役"，反对照要求"账本派生题必须退役"——两半都能通过，而保护臂一题未跑。这就是 v4 版本构造性通过的新形态。

### 2.3 这是二难，不是又一次口径没调对

| 版本 | 隔离对象 | 否证者 | 结论 |
| --- | --- | --- | --- |
| v3 | 决定性证据的 **source revision** 不得进入巩固输入闭包 | S1 `reattack2-S1 §2`：证据没喂进去 → 答对是猜、答错不是压缩损失 → 无判别力；S3 `reattack2-S3`：全量枚举使闭包 ⊇ 整个语料 → 题题退役 | 太严 → 空集或无判别力 |
| v4 | 决定性证据不得进入**账本派生**闭包 | 本判定 §2.2：保护类结论按定义都是账本派生的 → 保护臂恒空 | 仍太严 → 换一类题恒空 |

两个角都试过并且都失败，说明"用 `answer_evidence_ids` 与某个证据集合不相交"这一**隔离对象选错了**。真正需要保密的不是"用了哪些原子证据"（原子证据本来就该被压缩保留，重叠是题义所在），而是"**把哪些证据组合成什么结论、rubric 与标准答案**"。

### 2.4 修法

1. 泄漏判定改到**结论层**，允许原子重叠：  
   `leaked(Q) ⇔ gold_conclusion(Q) 或 gold_derivation_path(Q) ∈ 巩固可见集合（manifest / prompt / ledger active+candidate 语句 / receipt / 提交 diff）`。  
   即"结论已被账本materialize成一条可直读的 Claim"才算泄漏；"结论所需的原子在账本里出现过"不算。
2. 拆两臂，分别计分，不得互相顶替：  
   - **arm-P（已固化保护多跳重组）**：证据允许且在预期上与账本重叠；要求"结论未被单条 Claim 直读给出"（多跳），测压缩视图能否**重组**Gate 链。这一臂才对应行 464 的用途。  
   - **arm-U（未见来源接入）**：决定性证据确实不在本轮输入内（S1 的角），只测接入/检索/正确拒答，**不计入压缩保真分数**。
3. 补门与变异：`K11'` 要求 arm-P 非空（保护题数 ≥ 既有 P0 Gate/禁令/冲突类的组合下界），若实现交出一个空的 arm-P，T11 状态必须是 `NOT_RUNNABLE_SEALED_DOMAIN_EMPTY`，不得 PASS；`M24`：提交一个只有"账本未引用材料"的保密集 → 必须因 arm-P 空而判 `NOT_RUNNABLE`。
4. 诚实边界顺带修正：v4 §10 第 3 条与 §8 台账第 13 行仍写「设计已修，隔离语料未证明」；按 §2.2，问题不在语料规模（那才是部署项），在**论域定义**，应改标 `DESIGN_REFORK_REQUIRED`。

---

## 3. 不算机制级的残留（列出来，避免占下一轮名额）

1. **`inference_type` 枚举未在 v4 内闭合**：行 315 只写 `<closed enum>`，行 570 表格只覆盖 `extractive|deductive|generalization`；v1 的六类里 `aggregation / causal_hypothesis / preference_update / negative_evidence` 无 operator ⇒ 按行 580 应被 K14 拒绝，而 `negative_evidence` 其实可由 `assertion_mode=gap → MISSING_EVIDENCE` 承接。修法是把枚举与"哪些走 gap/extractive、哪些禁止登记"一次性写进 Schema 0.3，属**补表**，不改方向。
2. **字段名两处不一致**：行 106 `statement_nl_sha256` vs 行 548 `statement_nl.text_sha256`；行 667 K13 用"weight"指代行 638-641 的 `retrieval_policy.retrieval_weight`。文档卫生。
3. **`working_tree` 未锚定**（我上一轮 C3：17/25 条 claim `source_revision: "working_tree"`）：`§6.2` 步骤 1 要求不可变 revision ⇒ 这 17 条会 BLOCKED。v4 §9.2 第一步 A 已明确要求先 census、"不得默认兼容" → 已诚实归类，属迁移待办。
4. **`S3 上一轮 N3` 我维持否证**：黑板本地 HEAD 恰为账本锚定的 `5b8074394d…` 且工作区干净，缺的是独立副本（R3），不是字节可解析（R2）。v4 无需为此改判据。
5. **K 号跨版复用**（v2 判据 K1–K11 与 v3/v4 门 K1–K17；行 358 的「K5/T10」在两读法间含糊）：建议统一前缀 `G-`。

---

## 4. 判据：补完这些即可宣布机制级收敛

我明确给出**有限清单**，以便下一轮只需核对而不必再造攻击（除实现证据外）：

1. `abstraction_floor` 对象化 + 门 `K16` + 变异 `M23`（含 `fact×extractive` 的欠采样侧 `K17`）。
2. holdout 泄漏判定移到结论层，拆 arm-P / arm-U，`K11'` 要求 arm-P 非空 + `M24`；§8 台账第 13 行状态由"设计已修"改回"需再设计"。
3. `inference_type` 枚举在 §3.3 内闭合，并给出四类未覆盖 inference_type 的归宿（承接为 gap/extractive 或明确禁止登记）。

补齐这三项且不再引入新的跨条款交互，我认为 v4 的三域架构、双 statement 合同、原子发布、双版本仲裁、成本与降级、erase oracle、身份 witness 都**足以支撑"机制级收敛"的判定**，此后所有剩余项都应归入 §9.1/§9.2/§10，而不是继续设计轮次。

**最终回复（题面形式）：机制级新缺陷 2 条 —— (1) 跨事件归纳无证据下限（v1 `A(x)` 在合成中丢失、v4 未恢复；单参照 Merosophy 型归纳可全门绿晋升，反例见 §1.2）；(2) sealed protection holdout 的保护域被 `ledger_derived_evidence_closure` 按定义清空，保密多跳保护题题题退役，保护保真检验静默回落巩固方可见集（退化证明见 §2.2）。** 未收敛。
