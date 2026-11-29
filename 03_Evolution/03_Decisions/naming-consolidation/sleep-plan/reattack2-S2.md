# 收敛判定（S2）：`consolidated-v2.md`（v3）

> 只回答一个问题：v3 是否还有**机制级**致命缺陷（会导致方案方向错误的那种）。  
> 按题面排除：预算数值、部署介质选择、实现待办（"代码没写"）、Owner/Governance 授权项。这些一律不计。  
> 引用：`cv3 §x` / 行号指向 `consolidated-v2.md`（635 行，本轮实测 mtime 11:53）。

## 判定

**未收敛。** 有 **1 条机制级致命缺陷（M-1）**，它恰好落在 v3 自称最强的那个保证上：`statement_sha256` 在 §6 规范形里是"不得删减"的必比字段，但 v3 同时禁止 T06 使用自然语言等价判断、并把抽象语义判断逐出 T06 的已接受事实集。三条可能的实现路线全部被 v3 自己的条款堵死。这不是"实现没写"能解释的——写代码之前必须先选一条语义，而每条都使 v3 的招牌判据失效或不可满足。

另有 **1 条半机制缺陷（M-2）**：角色隔离没有可机检 witness。我把它单列，因为它的可机检那一半是定义缺口，人员/provider 那一半属治理。

其余残留（K 号复用、`working_tree` 未锚定、bundle 降级口径、S3 上一轮 N3 的事实错误）我判为**不构成机制级**，列在 §3 以免下一轮被重复当成新攻击。

---

## 0. 本轮实测（`C:` 全部可复算）

| # | 实测 | 命令 | 结果 |
| --- | --- | --- | --- |
| C1 | 25 条 claim 的 `statement` 是否可由其 `anchor_quote` 按固定规则复现 | 归一化去标点/空白后做双向包含检查 | **0/25 有包含关系**，25/25 是人写改写句。例：NMC-0016 statement「黑板标记全部候选的商标注册库状态未评估，存活不等于商标可用」，anchor 是「商标注册库（HC-TM-REGISTRABILITY）对全部候选「未评估」→ **「存活」≠ 商标可用**。」 |
| C2 | 全部 claim 的 `claim_type` | 计数 | **25/25 = `fact`**，无一条是 `assessment` |
| C3 | 17/25 条 `source.source_revision` | 读取 | 值为 `"working_tree"`，不是不可变 revision；外层 `git status --porcelain` 有 3 条未跟踪路径（含 `naming-blackboard/`、`sleep-plan/`） |
| C4 | 黑板本地可读性 | `git -C naming-blackboard rev-parse HEAD` / `remote -v` / `status` | HEAD **等于** 6 条 `unavailable_from_outer_clone` claim 锚定的 `5b8074394d…`，工作区干净，`remote` 为空 |

C1+C2 是 M-1 的地基；C4 直接否证 S3 上一轮的一条"未修好"。

---

## 1. M-1（机制级致命）：`statement_sha256` 无确定产生路径，T06/K13 只能退化成"账本自比自"

### 1.1 v3 的四条条款互不相容

1. **必比且不可删**：`cv3 §6.2`（行 454）「T06 对每个 Claim 比较以下唯一规范形；**实现方不得删减**」，字段清单第二项就是行 460 `statement_sha256: <NFC normalized statement hash>`。
2. **禁止语义判等**：`cv3 §6.1`（行 448）「**禁止把自然语言等价判断用于 T06**。概率文字等价仍由独立的 T07 检查」。
3. **抽象逐出事实集**：`cv3 §1.2` 第 3 条（行 55）「无法合同化的语义判断：只能进入 `assessment_candidate`，不得伪装成 `extractive_fact` 或**进入 T06 的已接受事实集**」。
4. **只许列"草稿"为可差**：`cv3 §6.2`（行 514）「允许差异仅限：运行时间、临时路径、日志顺序、性能计数、**概率壳自由文本草稿**」。

第 4 条隐含：账本里的 `statement` **不是**概率壳草稿——它是确定核产物，必须能被重导出来。但 v3 从未给出这个产生规则：`cv3 §1.2` 流水线（行 40-49）在 `normalized fact records` 之后只写了行 46 `→ claim canonicalization`，**没有定义 canonicalization 如何产出自然语言 `statement`**；确定核被允许的输出是"用固定规则生成 normalized fact record"（行 54），而 record 是字段化产物，不是句子。结论行 18 又声称「T06 不再只是"重渲染同一份账本"……任何关键字段差异都必须失败」。

### 1.2 三条实现路线全闭死

| 路线 | 做法 | 被 v3 哪条否证 |
| --- | --- | --- |
| (a) 严格照 §6.2 重导 `statement` | 用 `extractor_rule_id` + 固定规则从 span 字节生成 statement | 概率壳无法起草规则文字（与 `cv3 §1.1` 壳职责"提出摘要、抽象、规则候选"冲突）；**且现网 25/25 条 claim 直接不通过**（C1：没有一条 statement 是 span 文本的确定性函数）。抽象能力被机制取消，"睡眠"退化成摘录索引——方向改变。 |
| (b) 从账本读回 `statement` 再哈希 | 重跑时 statement 取自 ledger 文本 | 门只比较"同一串文本的两次哈希"，正是 §8 台账第 1 行自己写的判红条件（行 562）「**只重渲染账本仍报 PASS**」。见 1.3 反例。 |
| (c) 把 `statement_sha256` 放进 `excluded_projection_fields` | 承认它是壳草稿 | 行 514 说清单变化本身是 contract 变化；`§7.2 M17`（行 551）「改变 T06 关键字段但将其从投影剔除 → `T06` 合同自检」必须变红；`K13`（行 516）也把 statement 列为必须产生非空差集的字段。且剔除后规范形只剩指针/元数据，K7/T06 对"claim 到底断言了什么"完全失去权力——招牌保证空转。 |

### 1.3 可证伪反例（在 (b) 下，v3 全套门全绿而凭空断言成立）

前置：实现方为了发布，必然选 (b)——它不需要删字段，因此不触发 M17，也不违反行 514（statement 不在允许差异清单里，两侧都读回同一文本，哈希自然相等）。

```text
E1  epoch：span u=NMC-0016 anchor（商标「未评估」）→ 壳起草规则 NMC-R1
    statement S1 =「存活候选不等于商标可用」；support_set={u}; span_sha256=H_u
    投影 P1.statement_sha256 = h(S1)；T06 绿。
注入： 作者只把 statement 改成
    S2 =「存活候选不等于商标可用；Owner 口头确认后即可视为可注册」
    support_set / span_sha256 / source_set / exception_set / falsifier_set /
    assertion_mode / authority_tier / disposition 全部不动。
E2  T06 重跑（同 snapshot、同 enumerator artifact、同 fact_extract_spec_hash）：
    枚举、事实抽取逐字节复现 ⇒ 差集为空
    statement 由 (b) 从账本读回 ⇒ 两侧同为 S2 ⇒ 差集为空
    ⇒ 报告 PASS
```

新增的"Owner 口头确认即可视为可注册"在原文里不存在（anchor 只说"未评估"），是**授权动词升级 + 虚构例外**——正是 v3 判为不可有损的那一类（`§3.1` P0 定义含 `assertion_mode ∈ {negation, prohibition}`、`requires_owner`）。现有门为什么抓不到：

- `K13/T06`：两侧同读回显文本，见上。
- `M17`：没有字段被剔除，不触发。
- `M15`（相反 candidate）：需要两个版本冲突，单条静默改写不触发。
- `K9/M16`、`K10`、`K2/K3`：与本攻击面无关。
- 唯一有检出力的是 `T04/T07`（独立 Reviewer 蕴含）与 `T11` 留出任务——它们是概率/人工检查，**而 §8 台账第 1、11 行宣称是 T06 这条确定核门关闭了"凭空断言"**（行 562「T06 从原始快照重抽」；§6.2 行 454 的"不得删减"）。这个宣称不成立。

反过来的另一半：若为实现 (a) 而强制"statement 必须是 span 的确定函数"，则**现网 25/25 条 claim 全部无法通过 T06**（C1），v3 §7.1 行 528「关键差集必须为空」在真实语料上永远为假——不可满足同样是致命。

### 1.4 为什么它不算题面排除项

不选路线就无法写实现：三种实现给出三种互相矛盾的"压缩可靠"含义。(a) 取消归纳能力；(b) 使 §8 台账第 1 条的"设计已修"变成假；(c) 使 K7 空转。三者都不是数值冻结、不是托管介质、不是"renderer 还没写"、不是 Owner 批准与否——是**核心判据的语义没定**。所以 v3 §9.3（行 602）「就本轮 11 条缺陷而言，没有残留的机制级设计分叉」这句需要限定：它只对"11 条各自的机制描述"成立；对它们**新引入的交互**（§1.2 × §6 × §6.2 清单）不成立。

### 1.5 修法（一个字段拆两个义务即可闭合）

把承载语义的文本与承载断言的派生分开，各配一门：

```yaml
canonical_projection:
  # 确定核义务：可重导、可比、可判等
  statement_derivation:
    record_refs: [<fact_record_id>]        # 必须落在 T06 已接受事实集内
    template_id: <closed enum>             # 或 claim_type=rule 时为规则模板 id
    kernel_projection_sha256: <H(template_id + record payload + 有序 refs)>
  # 概率壳义务：字节级溯源，不参与重导判等，由 T07 管语义等价
  shell_text:
    proposal_id: <冻结提案 id>
    proposal_text_sha256: <H(账本 statement 文本)>   # 只断言"文本 == 该提案记录的文本"
```

配套两条硬门：

- **K14（新）**：账本 `statement` 必须满足 `H(statement) == proposal_text_sha256` 且该 `proposal_id` 存在于本轮 `fact_candidate_input_hash` 闭包内；`kernel_projection_sha256` 必须由本次重跑独立算出，**禁止读取账本 `statement` 作为重导输入**（把 1.3 的 (b) 明写成非法）。
- **M19（新变异）**：只改 `statement` 文本、增加原文不含的例外/授权动词，其余字段全不动 → 必须让 `K14` 或 `T06` 变红；若两侧仍相等即 T06 无效。
- 过渡义务（这条不是授权项，是事实标注）：C1 显示 25/25 现有 claim 只有壳文本、没有 kernel 派生。它们应统一带 `statement_provenance: manual_legacy / kernel_unproven` 并 `review_due`，**不得据此声称 T06 已覆盖既有账本**；否则 §10 的诚实边界漏了最大一项。

### 1.6 一条需要顺带承认的后果

若 `claim_type` 枚举仍是 `{fact, assessment}`（`verify.py:96-97` 闭枚举），则"规则"这一类根本没有合法宿主：v3 要求抽象必须存在（§1.2 才有意义），又要求它要么进事实集要么进 `assessment_candidate`——但 C2 显示全部 25 条现有 claim 都登记为 `fact`。这与 §3.3 Schema 0.3 是同一处迁移，但要点不是"没迁"，而是**v3 没写 `inference_type=generalization` 的 Claim 的 `claim_type` 与 `assertion_mode` 合法取值组合**；不补这张表，Schema 0.3 会重演 `weight` 无路主那一轮（`cv3 §3.2` 已为 `retrieval_policy` 补了宿主，`statement` 侧仍缺）。

---

## 2. M-2（半机制）：三责任域的"独立"无可机检 witness

`cv3 §1.1`（行 34）：「同一执行主体可以在不同时间承担不同角色，但**同一 `sleep_epoch` 内**不得同时拥有"枚举器发布权"和"巩固结果发布权**」；`cv3 §2.3`（行 146）唯一记录是 `publisher_role: denominator_maintainer`——一个由发布者自填的字符串；`cv3 §2.4` 第 4 条（行 179）「parser 作者不得担任该 transition 的唯一 Reviewer」。

- **可机检的那一半是定义缺口**：epoch 记录与 artifact 里没有任何 `acting_principal`（Agent 身份/provider family/session），因此没有任何 validator 能判断"两个发布权是否同人"。所有"独立"门（K4/K5/K11、oracle packet、独立 Reviewer）都可以由一个进程换两件马甲在同一 epoch 的 T0/T1 两个时刻依次行使，全绿。
- 后果：v3 的整个架构前提——「睡眠不再由一个巩固 Agent 同时决定输入、抽取事实、缩小分母、改写账本与发布结果」（行 10）——只被"同一 epoch"这一时间窗挡住，而攻击者只需把两次作恶排进两个相邻 epoch（`§2.3` 规则 2 恰好要求 parser 变更"下一 epoch 生效"，等于给了合法的两步窗口）。**这正是 D-S1-1 消除的权力集中，加了个时间戳后回来了。**
- 最小修法（不需要 Owner，也不需要新代码量级）：`enumerator_artifact`、`registry_transition`、`sleep_epoch` 三处各加必填 `issued_by: {principal_id, provider_family, key_id}` 与签名；门 `K15`：若 `active_epoch.issued_by.principal ∈ transition.reviewer_principals` 或 `== consolidator_principal`，本轮 `BLOCKED_ROLE_SEPARATION`（不得仅由文档声明）。
- 我不越界的部分：本仓库实际能不能凑出两个真正独立的主体（Owner 单人 + 同源 Agent），属治理/部署，留给 §9.1。
- 但 v3 §10「未证明事项」（行 622 起）没有列角色隔离这一前提。**这是当前诚实边界的漏项**：v3 把三域当已确立的架构成果陈述，而它连一个 witness 对象都没有定义。

---

## 3. 我判为"不算机制级"的残留（列出来防下一轮重复攻击）

1. **K 号复用**：v3 用 K1–K13 编号"可证伪门"，而 v2 用 K1–K11 编号"可靠性判据"；`cv3 §3.4`（行 296 区）出现「不得进入 K5/T10 的'已闭合单元'集合」——K5 在两套编号里指不同东西。属文档卫生，但会直接导致实现接错门，建议加编号前缀 `G-`/`K-` 一次性解决。
2. **`working_tree` 未锚定（C3）**：17/25 条 claim 的 `source_revision` 是 `"working_tree"`，与 `§2.1` 规则 1「只从 resolved commit/tree 读取」冲突。修法是把 anchor 重钉到提交——纯迁移待办，方向不受影响。**但要注意**：本轮我已经实测到仓库在我两轮之间自己变了（`verify.py` 新增 `document_role`/`state_inventory`，同时 verdict 从 PASS 变 FAIL、`unclassified=2`），所以重钉必须排在 §9.2 第一步 B 之前，否则 hash 证据本身会漂。
3. **`§2.5` P2 bundle 降级 vs `§3.4` 禁 bundle 平账**：我核了，不冲突——P2 bundle 必须带成员 byte ranges 的 Merkle root、成员数、可展开路径，且降级要显式报 `coverage_mode/semantic_loss_declared/unreviewed_unit_count`，损失是声明的而非隐藏的，与旧恒真门不同。残留只有一句措辞风险：`T10` 的"未分类必须为 0"应改写成"在 `coverage_mode == full_unit` 的论域内必须为 0"，否则 bundle 单元可能被计入闭合分子。
4. **校正 S3 上一轮的 N3**：S3 `reattack-S3 §1.2-N3` 断言黑板 claim 的「source 不可取回……K3 的 R2 原子证据闭合实际不成立」。C4 否证：黑板本地存在、干净，且 HEAD 正是账本锚定的 `5b8074394d…`，GAP-01 的原文是「不在外层 clone 且当前没有可验证 remote」（耐久/独立副本，即 R3），不是字节不可得。所以 v2/v3 的 `K3`（R2 锚点闭合）与 `R3-unproven` 并不矛盾，**不需要**为此改判据。要改的只是措辞：`K3` 应加限定"source 解析成功仅在快照存活期内成立，随 GAP-01 记 `R3-unproven` 且不得被引用为持久可恢复"。

---

## 4. 结论与判据

- **机制级致命缺陷：1 条（M-1）。** 它使 v3 唯一的"最强保证"（K7/T06「差集即凭空断言」）在字面实现下不可满足、在可实现路径下无检出力，且被 §8 台账第 1、11 行误记为"设计已修"。反例见 §1.3，判红条件来自 v3 自己的行 562。
- **半机制：1 条（M-2）**——"独立"缺 witness；可机检那一半必须补，人员安排那一半留给治理。
- **除这两条外，我没有找到其他会导致方向错误的机制缺陷。** v3 相对 v2 的实质进步是真的：`not_consolidable` 不平账（§3.4）、事实抽取入确定核（§1.2）、分母外置（§2.3/§2.4）、`weight` 有宿主（§3.2）、双版本仲裁（§4）、holdout 证据域不相交（§5.1）、oracle packet 与检索基线拆分（§5.2）、成本上界与降级（§2.5）、erase 全图 oracle（§3.5）、原子发布（§2.2）——这些都成立，我不重复攻击。
- **宣布"机制级收敛"的充分条件**（下一轮只需检查这 3 项，不必再造轮次）：
  1. `statement` 的产生义务按 §1.5 拆成"kernel 派生 + 壳文本溯源"两个字段，`K14/M19` 入矩阵，并明确禁止"读回账本文本作为重导输入"；
  2. `inference_type=generalization` 的 Claim 有合法 `claim_type/assertion_mode` 取值组合表（§1.6）；
  3. `issued_by / principal` witness 进入 artifact、transition、epoch 三处并有 `K15`。

补完这三条，且不再引入新的跨条款交互，我认为可以停止攻防、转入 §9.2 的实现顺序（第一步 A renderer / 第一步 B hash 证据）。

**最终回复（题面要求的形式）：机制级新缺陷 1 条 —— `statement_sha256` 无确定产生路径，T06/K13 在三种实现下分别不可满足或无检出力（反例见 §1.3）。不收敛。**
