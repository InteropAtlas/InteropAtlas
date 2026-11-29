# 260916_S2_睡眠机制收敛确认（第四轮复攻）— consolidated-v4 (v5)

> 复审对象：`consolidated-v4.md`（v5，880 行）
> 判定范围：只判断是否还有**机制级**致命缺陷（会导致方案方向错误）。预算 / 部署 / 实现待办 / Owner 授权不计。
> 引用：`cv §x` 或 `cv:行号` 指向 `consolidated-v4.md`；账本引用 `naming-claims.yaml:行号`；其余实测命令行内给出。
> 本文所有数字均为本轮现场重测，未复用任何上一轮统计值。

---

## 判定

**尚未机制级收敛。1 条致命（M-1），1 条机制级覆盖缺陷（M-2）。**

同时明确一条正面结论：**方案方向已经收敛。** M-1/M-2 都不是新增设计分叉，而是 v5 现有机械内部**选错了度量轴 / 漏了适用对象**，修法是补字段与扩已有门的覆盖集，不推翻三域拆分、双 statement、arm-P/arm-U 或任何 K 门。`cv §9.3:846` 声称「当前没有已识别的机制级设计分叉」——就"分叉"一词而言成立；但一个不可判定的谓词不是分叉，而是**假门**，比缺一条规则更危险，因为它已经计入 §8 台账第 16 行「设计已修」。

---

## 0. 先确认：我上一轮两条攻击在 v5 已正确闭合

不为反对而反对，先记账：

1. **`A(x)` 证据下限被对象化**（我 `reattack3-S2.md` M-1）。`cv §3.3.1:352-365` 把 `abstraction_floor` 写成合取硬门，`:367` 明确「晋升条件是合取，不是任选」，`:374` 未满足即只能停在 `hypothesis / assessment_candidate`，`:384` 采纳了我的 Merosophy 反例原文并加了「另构造三条已暂停事实」的 K17 夹具。T25 / M23 已入矩阵（`cv:770,789`）。
2. **sealed 保护域从原子证据隔离改为结论层隔离**（我 M-2 + S1 `reattack3-S1 §机制级新缺陷`）。`cv:525-529` 的 `leaked(Q) ⇔ gold_conclusion_hash ∈ visible_conclusions ∨ gold_derivation_path_hash ∈ visible_paths ∨ rubric 暴露`，加上 `cv:542` arm-P 非空、`:533` `BLOCKED_SEALED_LEAKAGE_AUDIT`、`cv:790` M24，正是要求的拆分；`:552`「不能用 arm-U 填补 arm-P 空集」堵住了塌成一路。

M-1/M-2 是这两处修复**自身的下位缺陷**，与 S1/S3 前几轮的攻击不重叠：S1 攻击的是 v4 的闭包口径（已修），S3 在 `reattack3-S3.md:10` 直接判了"机制级收敛"，其 §我主动搜寻（`:32-39`）列出四项疑点，其中第 2 项「generalization 的语义 Gate 内容……无独立机械 gate」与本文 M-1 相邻但不同——它讲的是 P0 结论不得由归纳产生，我讲的是**归纳证据是否真的独立**。

---

## M-1（致命）：K16 的独立性谓词不可判定，且已在实盘账本上漂移成「修订号即 lineage」

### 引原文

```yaml
abstraction_floor:
  independent_lineage_ids: [<stable lineage ids>]      # cv:353
  source_revisions: [<immutable revisions>]            # cv:354
```

> `1. |independent_lineage_ids| >= 2`，且独立性按 §1.1 的 principal / failure-domain lineage 解析；同一来源改名、复制或跨 epoch 不增加计数。（`cv:369`）
> `2. |source_revisions| >= 2`，且必须是可解析的不可变 revision；同一 working tree 的多个 span 只算一个 revision。（`cv:370`）
> `3. counterexample_probe.scan_status == completed`，并由确定核……重算 `scanned_unit_set_hash`。（`cv:371`）

三处缺口叠在一起使第 1 条失效：

1. **lineage id 的产生源从未定义。** v5 全文只有 `lineage_id` 作为 `abstraction_floor` 的自填字段出现（`cv:353`、`:369`）。实测：

   ```bash
   cd 03_Evolution/03_Decisions/naming-consolidation/sleep-plan
   for p in source_lineage lineage_registry origin_job collection_actor authority_role mirrors derived_from corroborat; do
     printf '%-18s %s\n' "$p" "$(grep -c "$p" consolidated-v4.md)"; done
   # 全部为 0
   ```

   §6.2 第 1 步的 anchor 解析（`cv:632`）只到 `source_id + revision + path + selector/occurrence + span_sha256` 为止；fact record 里没有"这条观察由哪个 job / 哪一次试验产生"的字段，也没有"这条是否只是另一条的镜像"的字段。确定核因此**没有任何输入可以推出 lineage**。
2. **§1.1 的解析轴是 actor，不是观察产生过程。** `cv §1.1:43-51` 的 `issued_by{principal_id, provider_family, key_id, independence_domain_id, signature}` 只加在"拥有发布、评审或仲裁权的 artifact"上；`cv:53` 的 lineage 定义是「按**被消费 artifact** 的 lineage 跨 epoch 持续」，其三条规则（`cv:55-57`）全是角色互斥。原始观察（一条 Owner 反馈、一次候选批次）不发布 artifact，不带 `issued_by`，所以 `cv:369` 把 lineage 独立性交给 §1.1 解析是一句**无可解析对象的委托**。
3. **K16 只重算了扫描集合，没重算 lineage。** `cv:378`：「概率壳自填『已扫描』不得替代确定核重算」——主语是扫描 hash。`independent_lineage_ids` 恰好是 K16 唯一没有要求确定核重算的合取项。`cv §6.4:707` 把 `abstraction_floor` 放进 canonical projection，只保证这个自填清单在 T06 重跑间逐字节稳定，**不保证它说的是真的**。

### 可证伪反例 C1：同一实验系列的两个不可变 revision 通过 K16

实盘账本已经把 lineage 命名成修订号。测得 `naming-claims.yaml` 的 `lineage` 值分布：

```bash
grep -o 'lineage: [a-z0-9_]*' 03_Evolution/03_Decisions/naming-consolidation/naming-claims.yaml \
  | sort | uniq -c | sort -rn
#   6 recovery_current   6 generation_capability_packet   4 blackboard_candidate_pool
#   2 generation_recovery_contract   2 organization_naming_411_state_v99
#   2 owner_review_batch_001         2 blackboard_process_ledger   1 blackboard_owner_decision_packet
```

其中 `organization_naming_411_state_v99`（NMC-0017 `:24`、NMC-0018 `:25`）是**把快照号写进 lineage 名**的现例。该系列的不可变 revision 极其充足：

```bash
git log --oneline --follow -- 03_Evolution/01_Research/03_Tests/organization-naming-411-state.yaml | wc -l
# 100
F=03_Evolution/01_Research/03_Tests/organization-naming-411-state.yaml
git show 3fb4654:$F | grep -m1 snapshot_version   # snapshot_version: 4
git show a4a3f6c:$F | grep -m1 snapshot_version   # snapshot_version: 3
```

于是概率壳提交一条 `assessment × conditional × generalization`：

```yaml
independent_lineage_ids: [organization_naming_411_state_v3, organization_naming_411_state_v4]
source_revisions:        [a4a3f6c…, 3fb4654…]        # 两个真实可解析不可变 revision
counterexample_probe:    {scan_status: completed, scanned_unit_set_hash: <核重算一致>}
```

按 `cv:369` 计数 = 2（两个不同 lineage 名，且 §1.1 解析不出"同一来源改名"——因为两条都确实由同一个 principal 签发，但 `cv:369` 的条款只禁止**增加**计数，没有任何一条要求把"同一次试验的连续快照"合并成 1 个 lineage），按 `cv:370` 计数 = 2。**K16 通过。**

而这正是 v5 自己引用的那起事故：`organization-naming-411-state.yaml:47`（`integrity_incidents` 起于 `:44`）的 `INC-MORPHOTYPE-OVERFIT-003`，`:49` `classification: controller_overfit_to_positive_reference`，`:52` `mechanism: Controller treated Merosophy's positive signal as evidence for a classical-root-derived morphology rather than evidence for semantic density and mature brandability.`；`02_Runtime/02_Tools/adaptive_naming/evolution/method-experience-registry.yaml:161` 更进一步记为「a **second collapse** after Merosophy became the reference leader」。事故的机制定义就是：**同一个 controller 反复读自己上一轮的参照物，把连续快照当成新增独立证据。** v5 为它重造了 `A(x)`，但 `A(x)` 的两个合取项在该事故的原始数据形态上同时为真。门不响。

### 可证伪反例 C2：一条 Owner 指令的两个镜像满足"两个独立来源"

C1 是跨 revision 取证；C2 是同快照内的镜像取证，同样致命且更隐蔽。

`naming-blackboard/preference-baseline.md:201` 现场记录了一条规则及其**两个来源指针**：

```
| 当前母组织 Owner-visible 候选优先单词 / 连写专名；多词短语和短句不进入当前审阅批次 | NR:11、RB1:34 |
```

`NR:11` = NMC-0003 的 anchor `NAMING_RECOVERY.md:L11`；`RB1:34` = NMC-0020 的 anchor `organization-naming-411-owner-review-batch-001.zh-CN.md:L34`。**两个不同 `source_id`、两个不同文件、同一条 Owner 指令。** 一条以二者为 anchor 的归纳 Claim 有 `|source_id| = 2`，若实现把 lineage 退化为 `source_id`（v5 唯一还能解析到的字段），`cv:369` 也通过。

实盘账本自己已经命名了这个区别：25 条 Claim 里 **14 条** 带 `authority_role: mirrors_pointer`（NMC-0003、NMC-0013、NMC-0017、NMC-0013…），即超过一半的条目显式声明"我是指向别处的镜像，不是独立断言源"。v5 的 canonical projection（`cv:677-716`）**不含 `authority_role`**，`abstraction_floor` 也不含任何镜像去重键（上面 grep 已实测为 0）。核因此既拿不到 lineage 声明，也拿不到材料自带的镜像标记。

### 为什么这是机制级、且不属于被排除的四类

- 不是实现待办：`cv §9.2` 已把 "abstraction_floor/K16 扫描器" 列为未实现；我攻击的是**规格要求核去计算一个规格里不存在、且无法从任何已定义字段派生的量**。实现者照 `cv:369` 建出的 validator 只有两种结局：把自填清单原样回读（假绿），或自己发明 lineage 语义（越权改合同）。
- 不是 Owner 授权：`cv §9.1` 授权的是 registry 信任根与密钥治理。信任根再完善也不能回答"快照 3 与快照 4 是不是同一次试验"，因为那是**数据生成过程**的属性，principal registry 按构造不记录它。
- 不是下位参数化：`cv §9.3:852` 把 registry 格式列为未决下位项；我指出的是**轴选错**——`cv:369` 指定 actor 轴，材料要求 job 轴（见下）。

并且 v5 在此**弱于它声称要巩固的材料自身的既有规则**：`naming-claims.yaml:29` NMC-0022 保留了黑板过程账本的现行晋升闸（`process-ledger-v2.md:47`）——「**外部证据晋升闸**：无 >1 个独立 job 的外部证据，不得晋升 stable 规则」。实盘规则的独立性轴是 **job**；v5 换成了 **principal/failure-domain**，且没要求二者有任何连接。同一件事上,设计把仓库已经写死的判据改松了。

### 最小修复（不新增架构）

1. 给 fact record / anchor 增加确定核侧不可自填的两个字段：`origin_job_id`（产生该观察的试验或作业身份，由 source contract 声明或独立枚举器签发）与 `mirrors_of`（同一断言的镜像指针）。二者进入 `cv §6.4` canonical projection。
2. `cv:369` 改成：`|distinct origin_job_id| >= 2`，由确定核从 anchor fact record 重算（与 `scanned_unit_set_hash` 同级），并要求两个 job 的 `independence_domain_id` 不同；把「不增加计数」从改名禁止扩成正向合并规则：**同一 source series 的连续 revision 折叠为一个 job；带 `mirrors_of` 的 anchor 折叠为其目标。**
3. 明确 `cv:369`（lineage 轴）与 `cv:370`（revision 轴）**不得共线**：`|distinct origin_job_id| >= 2` ∧ `|distinct source_series| >= 2` ∧ `|source_revisions| >= 2`。否则两条合取是一个自由度。
4. K16 补一条对照，并加变异 `M25a`：提交 `[411_state_v3, 411_state_v4]` 两 revision 的**同系列** anchor；提交 `NR:11 + RB1:34` 的**同指令镜像** anchor。两者都必须被 K16 拒绝。任一可进入 candidate，`A(x)` 修复即被否证。

---

## M-2（机制级覆盖缺陷）：K17 只覆盖 `ASSERT_ALL`，把最安全的 P0 类留在欠采样之外——且与 T25 自相矛盾

### 引原文与矛盾点

> **可证伪门 K17**：对 `fact × extractive|deductive → ASSERT_ALL` 的 bounded scope，确定核必须用同一 predicate signature 扫描相反断言与后继撤销记录。……K17 ……阻断与 `A(x)` 同根的欠采样。（`cv:380`）

> `T25` | abstraction floor | generalization 必须满足 K16；**extractive/deductive 事实**必须满足 K17 的反向扫描。（`cv:770`）

`cv:330-341` 的组合表中 `claim_type` 只有 `fact | assessment`，而 `cv:310` 的 `assertion_mode` 含 `negation | prohibition`。所以 `fact × prohibition × extractive` 既是 `cv:770` 所说的"extractive 事实"（应受 K17），又按 `cv:645` 生成 `MUST_NOT` 而非 `ASSERT_ALL`（不受 `cv:380` 约束）。**同一对象，两处规定覆盖集不同。** 取窄读，则 `NOT / MUST_NOT / IF_THEN` 三个 operator 全部免检。

免检后果不是中性的：`cv:268` 把 `assertion_mode ∈ {negation, prohibition}` 直接列为 P0，而 P0 是 v5 里唯一有双向硬约束、不允许被降权隐藏的类（`cv §3.1`、T09）。也就是说，**v5 保护最强的那一类，恰好是唯一没有反向扫描门的类。** 一个漏采样的正向全称事实会误导效率；一个漏采样的禁令会永久封锁一条已被撤销的能力——方向上更坏。

### 可证伪反例（分两部分，如实标注来源）

**(a) 实盘存在的内联撤销钩子，K17 不扫。** NMC-0003 的 anchor 原文（`NAMING_RECOVERY.md:L11`）：

> 当前母组织 Owner-visible 形态规则：优先单词 / 连写专名；多词短语和短句不进入当前审阅批次，**除非 Owner 后续改变**。

把它按 `cv:645` 抽成 `fact × prohibition × extractive → MUST_NOT`，其 `authority / action / scope` 明示 record 齐备，T07 双向蕴含成立（每条 anchor 都支持它），K13 成立，K14/K16 不适用（`inference_type=extractive`）。anchor 自带的撤销谓词「除非 Owner 后续改变」指向的就是**同 scope 的后继记录**，而 `cv:380` 因为 operator 不是 `ASSERT_ALL` 而不去扫。禁令此后只靠人工发现来撤销。

**(b) 三条已暂停 + 一条已解除 → 必须作为夹具，不能冒充实盘。** 我按 `cv:384` 的夹具要求实测了黑板：`candidates.md:3`、`handoff.md:17`、`handoff.md:30` 全部记为「暂停」，**当前 snapshot 内不存在真实的暂停/解除对**。所以此例只能建成 mutation fixture，不能声称"仓库里现在就有"。但这不削弱 M-2：夹具的形态与 (a) 完全同构（同 scope、同 predicate、后继记录存在），而 (a) 是实盘。

**(b) 的判定链**：三条「已暂停」anchor + 同 scope 一条后继「已解除」anchor。Claim 取 `prohibition × extractive → MUST_NOT(不得 generate)`，`source_set` 只含前三条。K17 因 operator 不匹配而不扫；T06 能重导出同一 canonical（它对**已选 anchor** 忠实，这正是 `cv §8` 第 17 行自己承认「忠实表达已选 anchor 不能防选择性取证」的那一点，但补救只对 `ASSERT_ALL` 生效）；T07 两个方向都成立；K13 无差集。一个已被解除的禁令作为 P0 长期 `blocking`。

### 最小修复

1. `cv:380` 的适用对象从 `→ ASSERT_ALL` 改为 `→ ASSERT_ALL | NOT | MUST_NOT | IF_THEN`，扫描谓词复用 §3.3.1 已冻结的 probe_query `predicate_id + argument_roles + scope`（`cv:358-360`）与 `cv:371` 的重算口径，无需新原语。
2. `cv:770` 与 `cv:380` 统一为 operator 集合表述，不用"事实"这种跨 `claim_type`/`assertion_mode` 歧义词。
3. `cv:380` 增加要求：anchor 文本内出现的条件式撤销子句（形如「除非……后续改变」「待……解除」）必须由确定核登记成 `recovery_entry` 或 `falsifier_set` 项，不得只留在 `statement_nl` 里。
4. 新增变异 `M25b`：三条暂停 + 一条解除，只取前三条生成 `MUST_NOT`；`T25/K17` 必须 `BLOCKED_SELECTIVE_ANCHORING`。

---

## 残留（明确不计入本轮致命判定）

1. **`inference_type` 声明为闭合枚举但从未列出取值。** `cv:314` `inference_type: <closed enum>`，全文只在 `:328/:376/:378` 以 `generalization / extractive / deductive` 出现，`cv:649`「其他组合无 operator，必须由 K14 拒绝」。风险方向是**过拒绝**（安全），不是漏拒绝。后果是可表达性：v2 `consolidated-v1.md:86-95` 曾列六个值，其中 `negative_evidence` 在 v5 无 operator，反例只能借 `fact × negation × extractive → NOT` 表示。归为下位参数化，属 `cv §9.3` 允许未决范围。
2. **命名不一致**：`cv:105` 写 `statement_nl_sha256`，`cv:452/617` 写 `statement_nl.text_sha256`。同一义务两个键名，canonical projection 取后者；需统一，否则 K13 的字段自检可能因键名漂移而漏项。
3. **S3 上一轮判"机制级收敛"的范围差异**：`reattack3-S3.md:10` 判的是 v4，且其 §我主动搜寻（`:32-39`）已列出四项疑点均归为"语义判定归 Reviewer / 信任根 / 参数化"。本文 M-1 不在其列举内，且落点是**机器门的谓词可判定性**，不属它排除的三类。若 S3 认为 `cv:369` 已足以判定 lineage 独立性，需要回答的是 C1 的具体输入应产出什么结果——我预期它必须被拒，但按 v5 现文不会被拒。

---

## 自我修正（本轮我站不住的地方）

1. **我把"门被写进文档"又一次当成了"门能被机器判定"。** `reattack3-S2.md` M-1 里我给出 `abstraction_floor` 的具体结构时，写的是 `|independent_lineage_ids| >= 2`——**这个字段是我自己提的**，v5 照抄。我提的时候没有问"核从哪里解析 lineage id"，也没有回头查实盘 lineage 取值长什么样。这和上一轮我认证 `A(x)` 已修却未验证其存活是同一类错误，而且这次错误出自我的方案本身，不是我的复审漏看。第二次犯同一形状的错，说明我的收敛检查里缺一条固定动作：**每提出一个计数型谓词，必须当场给出它的解析源，并实盘取一个真实值代入。**
2. **我给 K17 设计的覆盖集过窄。** `reattack3-S2.md` M-1 修法里我把反向扫描限定在"事实全称抽取"，理由是防止把 extractive 洗成 generalization；但 `cv:384` 的撤销夹具是我自己写的（三条暂停 + 一条解除），我当时选 `ASSERT_ALL` 只是为了不与 K14 的组合表冲突，没有推过禁令类同样适用。M-2 的 (b) 夹具是我的原产缺陷。
3. **我对 `mirrors_pointer` 的利用不足。** 我在第三轮就测得 25 条 Claim 全为 `claim_type: fact`、17 条 `source_revision: working_tree`，也见过 `authority_role: mirrors_pointer` 这个值，但没有把它读成"材料已经自带独立性分级"的证据，因此提 `abstraction_floor` 时没有想到镜像去重（C2）。带证据的复审必须包括"实盘 schema 里哪些字段被设计丢掉了"，不只是"设计里哪些字段是空的"。

---

## 闭合条件（三条，全部可在 v5 现有机械内判定，不需要新分叉）

1. **C-1（对 M-1）**：确定核能从 anchor 的 source contract 或独立枚举器输出中解析出 `origin_job_id` 与 `mirrors_of`，K16 对二者做核侧重算；`M25a` 两例（同系列两 revision、同指令两镜像）都被拒。
2. **C-2（对 M-2）**：K17 适用集扩到 `ASSERT_ALL | NOT | MUST_NOT | IF_THEN`，`cv:770` 与 `cv:380` 统一；`M25b` 被 `BLOCKED_SELECTIVE_ANCHORING` 捕获。
3. **C-3**：`cv §8` 台账第 16 行在 C-1 完成前，从「设计已修，validator 未实现」降级为「**独立性轴未定，设计未修**」；不允许一个尚不可判定的门继续计入"设计已修"。

三条满足后，我这一侧没有进一步攻击方向。

---

## 诚实边界

1. 本文只证成两件事：**v5 的 `A(x)` 门在它自己引用的那起事故的数据形态上不触发（C1）**；**v5 的 P0 禁令类比正向事实类少一道反向扫描，且该处两行合同互相矛盾（M-2）**。二者都由现场可重跑命令与真实文件行支撑。
2. 我没有证明 v5 会真的产出假绿结论——今天没有任何门能运行（`cv §9.2` 全部 `NOT_RUNNABLE`），我攻击的是合同本身的判定性。
3. 我没有提出新的架构分叉，也不认为需要：方向（三域、双 statement、结论层泄漏、arm-P/arm-U、归纳证据下限）在 v5 已经定死。M-1 是"数什么"，M-2 是"数谁"。
4. C1 依赖 `organization_naming_411_state_v99` 这一真实 lineage 命名；若 Owner 明确禁止"lineage 名含 revision"，仍不解决根因——因为 v5 没有规定 lineage id 的来源，只要来源仍是概率壳自填，换个写法就能重新共线。

## 总结

v5 相对 v4 的两处修复是实质性的，`abstraction_floor`、结论层 `leaked(Q)` 与 arm-P/arm-U 都按预期落地。

但恢复的 `A(x)` 数错了轴：`independent_lineage_ids` 没有确定核可解析的来源，`cv:369` 委托的 §1.1 是 actor 身份轴，而实盘账本已经用 `organization_naming_411_state_v99` 把 lineage 写成了修订号——同一实验系列的两个不可变 revision 同时满足 `cv:369` 与 `cv:371`，正是 `INC-MORPHOTYPE-OVERFIT-003` 的形状；一条 Owner 指令在 `NR:11` 与 `RB1:34` 的镜像又给出第二条虚假独立路径，而材料的 `authority_role: mirrors_pointer`（14/25）在 canonical projection 里已被丢掉。K17 只覆盖 `ASSERT_ALL`，把 `cv:268` 认定为 P0 的 `NOT / MUST_NOT / IF_THEN` 留在欠采样之外，并与 `cv:770` 的"extractive 事实"表述互相矛盾。

本轮判定：**存在机制级新缺陷，尚未收敛**；但 M-1/M-2 的闭合条件都在 v5 现有机械内可判定，完成 C-1 至 C-3 后可宣告机制级收敛。
