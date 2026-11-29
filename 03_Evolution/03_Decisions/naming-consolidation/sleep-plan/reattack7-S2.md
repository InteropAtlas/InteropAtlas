# 最终收敛确认复审（S2 视角）— consolidated-v7.md (v8)

> 复审对象：`03_Evolution/03_Decisions/naming-consolidation/sleep-plan/consolidated-v7.md`（内容版本 v8，1081 行 / 85410 B）
> 判定范围：只判断是否还有**机制级**致命缺陷。预算、部署、实现待办、Owner/Governance 授权、下位参数化不计入。
> 引用记法：`cv:N` = consolidated-v7.md 第 N 行；`NR:N` = `NAMING_RECOVERY.md`；`NC:N` = `03_Evolution/03_Decisions/naming-consolidation/naming-claims.yaml`；`MER:N` = `02_Runtime/02_Tools/adaptive_naming/evolution/method-experience-registry.yaml`。全部行号可用 `sed -n 'Np'` 复核。

---

## 判定

**尚未机制级收敛。** 2 条。

共同根因：v8 把"证据是否独立"的裁定权，从"可计算的关系"迁到了"新写的 witness 字段"上，但**没有把新 witness 纳入任何一条身份校验域，也没有为它建立可证伪的登记义务**。合同新增了三条判定轴（elicitation / zero-hit / T07 语义审阅），却只有 v5 时代那四条 witness 走签名与 principal 解析。

两条都可被"忠实实现合同文字的 validator"放过，都属于本文件自己已两次认定为机制级的形状（第 15 条换马甲 cv:1007、第 18 条扫描域遗漏 cv:1010）。

---

## 0. 先确认：v8 相对 v7 的修复是真的（不含保留意见）

我第八轮提的 2 条都按最小要求落地，逐条核对通过：

| 我方第 8 轮要求 | v8 落点 | 核对 |
| --- | --- | --- |
| 闭包方向唯一化，引用边不污染上游 | cv:114（正向边白名单 + 「被引用的上游真实外部来源不得因引用后继存在而失去 external 身份」）、cv:115、cv:425、cv:467 末句、反例 A cv:122 | 通过；`forward_derivation_ancestors(anchor) ∩ published_sleep_artifacts == ∅`（cv:438）方向干净 |
| registry 冻结点钉入投影 | cv:907 `published_artifact_registry_hash`、cv:908 `event_intake_registry_hash`、K1 纳入（cv:137）、`BLOCKED_PROVENANCE_REGRESSION` + M28（cv:983） | 通过；旧 epoch 自选 registry 头即红 |
| event 级 elicitation 记录 | cv:101-106、规则 9-10（cv:119-120）、反例 B（cv:124）、§3.3.3 项 6（cv:530-534） | 结构存在，但见 M-1/M-2 |
| 第 8 合取 + promotion_pair | cv:429、cv:456-458 | 通过；elicited 只能进反例/旁证 |
| `exposure_dependency` / `elicitation` 入投影 | cv:775、cv:879-884、K13 覆盖（cv:922） | 通过（注意 K13 只使篡改"可见为版本差"，不使虚假声明"可判"，见 §1.4 反驳 3） |
| T27/M27/M28、台账 20/21 | cv:957、cv:982、cv:983、cv:1012-1013 | 通过，且诚实标注未运行（cv:985） |

对同轮两份判定：**S1「未找到一个满足 v8 全部合同仍能把诱发反馈伪装成独立外部证据的反例」（reattack7-S1 收敛依据段）不成立**，见 M-1 与 M-2 各一个。**S3 的驳回理由与合同文本冲突**：S3 在 reattack7-S3 §3 第 1 点写「其利用需 consolidator 与 intake witness 共谋，已被 K15 角色隔离 + principal registry 信任根覆盖」。可复核的是：K15 的校验域（cv:924）逐项只有 `enumerator_artifact.issued_by`、`registry_transition.issued_by/reviewed_by`、`epoch_projection.issued_by`、holdout issuer——**没有 `intake_issued_by`**；T24 的域（cv:954）只有「artifact/transition/epoch/holdout 的 principal」。所以"已被 K15 覆盖"在文本上不成立，不是信任根问题。而 M-2 的情形根本不需要共谋。

---

## 1. 机制级缺陷 M-1：新增的裁定性 witness 全部落在身份校验域之外，且机检谓词用字面 `!=` 比较角色名

### 1.1 事实：字段存在，校验域不存在

v8 承担裁定作用的签名/收据类 witness 共 9 类：4 类在身份校验域内，5 类不在（其中 3 类是 v8 新加的裁定轴）。把它们和合同里的身份校验设施（cv:42-53 的 struct/解析、K15 cv:924-929、T24 cv:954、M22 cv:975）对齐：

| 裁定性字段 | 合同位置 | 类型 | 在 K15 域内 | 在 T24 域内 | 有对应变异 |
| --- | --- | --- | --- | --- | --- |
| `enumerator_artifact.issued_by` | cv:222 | §1.1 struct | 是（cv:924） | 是 | M22 |
| `registry_transition.issued_by/reviewed_by` | cv:242-243 | struct | 是 | 是 | M22 |
| `epoch_projection.issued_by` | cv:904 | struct | 是 | 是 | M22 |
| holdout issuer | cv:671 | struct | 是 | 是 | — |
| **`elicitation.intake_issued_by`** | **cv:105 / cv:883** | **裸字符串占位** | **否** | **否** | **无** |
| **`counterexample_probe.zero_hit_receipt`** | **cv:417** | **「signed receipt or null」，无 issuer 字段** | **否** | **否** | 仅"缺失"（M23） |
| **`statement_nl.semantic_review_id`** | **cv:781** | **「T07 result ref」，无 issuer** | **否** | **否** | 无 |
| `retrieval_policy.weight_receipt_id` | cv:339 | 「receipt」，无 issuer | 否 | 否 | 无 |
| `disposition.receipt_id` | cv:895 | 「stable id」，无 issuer | 否 | 否 | 无 |

三个具体不一致，逐条可指：

1. **类型不一致**：cv:119 写 `intake_issued_by.principal_id`——点号访问，预设 §1.1 struct（cv:45-50，含 `key_id`/`independence_domain_id`/`signature`）；但 cv:105 与 cv:883 的声明都是单个字符串（`<signed principal distinct from consolidator>` / `<signed non-consolidator witness>`）。
2. **禁方数量不一致**：cv:119 禁三方（consolidator、展示集合选择者、Claim proposer）；机检谓词 cv:446 只查一方 `anchor.elicitation.intake_issued_by != consolidator`；cv:429、cv:957、cv:982 措辞也都只是「非 consolidator」。合同里最有牙齿的那一行是最弱的那一行。
3. **比较对象不一致**：cv:53 明令「别名、session 名、角色名或新 epoch 不产生新 principal」，而 cv:446 拿一个字符串字段去和一个**角色名** `consolidator` 比。这正是 §1.1 禁止的判定习语，被用在了唯一决定归纳晋升的新轴上。cv:461 自己承认「principal 仍只用于角色与 intake witness 隔离」——即设计确实把 principal 语义用在这个字段上，那么把它留在 K15 域外就是遗漏，不是选择。

### 1.2 可证伪反例（每一步都标了过门结果）

设某睡眠 epoch：

- **S1** consolidator 选定要拿给 Owner 看的候选集合，并发布 G1；
- **S2** 同一 principal 以别名 `owner_proxy_intake` 登记 intake 记录：`event_mode: spontaneous`、`prompted_by_publication_ids: []`（cv:103）、`displayed_set_hash: null`（cv:104，合法值）、`intake_issued_by: owner_proxy_intake`（cv:105）、`intake_record_hash` 自算自洽（cv:106）；该别名**不带** `independence_domain_id`，因为字段类型里根本没有（cv:105）；
- **S3** Owner 在被展示 G1 之后**两次**回标（同一批候选、两个不同审阅动作），分别落在两个不同 job（`origin_job_id` 不同、根不同）、两个不同 `observed_event_id`、两个不同 source series、两个不同不可变 revision 上——即合取 1-3 的四项计数各自确实达到 2；
- **S4** 同一 principal 签 `zero_hit_receipt`（cv:417 无 issuer 要求）与 T07 结果（cv:781 只是一个 ref）；
- **S5** 以这两条回标为 anchor 提交 `assessment × conditional × generalization`（T23 合法组合），`counterexample_set` 为空并带 S4 的 receipt。

逐步核对合同：

| 门 | 结果 | 依据 |
| --- | --- | --- |
| 合取 1-3（job/event/series/revision ≥2） | 满足 | cv:422-424；S3 是真实新 job/新事件 |
| 合取 4 / K16 正向派生 | 通过 | cv:425、cv:467；Owner 本体不是 G1 的正向派生后继，规则 4 的边白名单（cv:114）不含"被展示/被要求阅读" |
| `BLOCKED_UNPROVEN_INDEPENDENCE` | 不触发 | cv:115：能在**已登记边**上证明不相交 |
| 合取 8 / 谓词 cv:445-446 | 满足 | `event_mode == spontaneous` ✓、`prompted_by_publication_ids == []` ✓、`intake_issued_by != consolidator` 字面成立（`owner_proxy_intake` ≠ `consolidator`）✓、`intake_record_hash` 有效 ✓ |
| `BLOCKED_UNPROVEN_ELICITATION` | 不触发 | cv:120 的六种触发逐条为否：字段齐、witness 在（不是「缺」）、`elicited` 才要求 publication ID、无登记展示故不要求 hash、签名「有效」（无人被要求解析它，见 M-1）、intake registry 无冲突（该 producer 只有 S2 自己写的一条记录） |
| K15 | 不在域内 | cv:924 四项不含 intake；条款 4「不同别名…解析到同一 principal」只作用于那四项 |
| T24 / T27 | 不覆盖 | cv:954 域为「artifact/transition/epoch/holdout」；cv:957 只要求「有非 consolidator intake witness」= 存在性 + 字面不等 |
| M22 / M27 / M26 | 不红 | cv:975 是跨 epoch 自审自发（三域）；cv:982 两半分别是"回标可识别为展示件"（本例未登记展示，见 M-2）与"缺记录自填"（本例记录齐全）；cv:981 要 published root 可达 |
| T06 / K13 | 绿 | cv:922：`elicitation` 进投影只保证改动可见为版本差，不判真伪 |

结果：一条完全建立在"循环发布并展示之后收到的回标"上的 generalization 晋升。这**正是** cv:124 反例 B 想拦的那类（E1 发布并展示集合 P，Owner 随后回标），区别只在 P 有没有被**登记**——而登记义务本身不在合同里（见 M-2）。同一结果也**否证** cv:13 的「主体不独立…必须 `BLOCKED_UNPROVEN_ELICITATION`」：合同没有任何一步去判断主体是否独立。

### 1.3 两读法困境（先堵掉"§1.1 已经管它"这一条反驳）

- **读法 A：intake 记录属于 cv:42「拥有…仲裁权的 artifact」**（它裁定 spontaneous/elicited，就是仲裁）。那么 `intake_issued_by` 必须是 cv:45-50 的 struct，cv:105/cv:883 的裸字符串直接违反 §1.1，cv:446 的字面比较违反 cv:53。规范文本对同一字段给出两种互斥形状，实现者必须二选一，而**只有机器可执行的那一种（字面 `!=`）会放过 §1.2**，且没有任何变异会暴露选错。
- **读法 B：intake 记录不属于 cv:42**。那么一个决定晋升的字段没有任何签名身份义务，cv:120 的「签名无效」与 cv:532 的「签名 witness」对该字段无定义。

两种读法都要求改合同。这与第 15 条（cv:1007，「三域独立性无 witness，可跨 epoch 换马甲」→ 修法是 struct + registry + K15）是同一形状，只是换到了 v8 新增的轴上。

### 1.4 预答三条可能反驳

1. **"这是身份基础设施未实现（cv:1007 状态列 / cv:1039 / cv:1070），属实现待办。"** 不是。未实现的是 principal registry、runner、扫描器。我指出的是**合同枚举的校验域**：cv:924 与 cv:954 是写死的字段清单，cv:446 是写死的谓词。principal registry 明天建成、格式完美，忠实执行 cv:446+cv:924+cv:954 的 validator 仍然永远不查 intake。这与第 18 条同形——"K17 只覆盖 `ASSERT_ALL`，遗漏 `NOT/MUST_NOT/IF_THEN`"（cv:1010）当年被接受为机制级，其状态同样是"扫描器未实现"。
2. **"这是 §9.3 下位参数化。"** cv:1049 开放的是"既有材料如何映射"与"如何**重建历史**展示集合"；cv:1051 开放的是 registry 的"**物理格式**"与选型。两者都不是"裁定性字段可以不声明 principal 类型、可以不进校验域"。cv:1051 末尾还自己钉了「角色身份、证据 job/event、elicitation 与正向派生四轴不得混用」——把 principal 语义用在 intake 上正是"角色身份轴"的职责，缺校验就是该轴未闭合。
3. **"K13 覆盖 elicitation，能抓到。"** K13 判的是"改字段必须产生非空差集"（cv:922）。§1.2 的 intake 记录从写入第一版起就是假的，没有第二版，K13 无从变红。用 hash 可见性冒充身份可判定性，是第 15 条已经处理过的错误（cv:1007 的修法是签名+解析，不是加 hash）。

### 1.5 最小修复

1. 把所有裁定性 witness 统一到 §1.1 struct：`elicitation.intake_issued_by`、`counterexample_probe.zero_hit_issued_by`、`statement_nl.semantic_review_issued_by`、`retrieval_policy.weight_receipt_issued_by`、`disposition.receipt_issued_by`。
2. K15 校验域改为**闭集枚举**，并加条款 5-8：
   - 5 intake witness 解析后 ∉ {consolidator、展示集合选择者、Claim proposer}，且 `independence_domain_id` 与 consolidator 不同域（对齐 cv:58）；
   - 6 `zero_hit` 签发者解析后 ∉ {consolidator、proposer、probe 作者}；
   - 7 T07 结果签发者 ∉ {consolidator、proposer}；
   - 8 disposition / weight receipt 签发者 ≠ 该处置受益者。
   域的定义式写成"凡 `canonical_projection` / `epoch_projection` / `abstraction_floor` / sealed 资产中出现 `*_issued_by`、`*_receipt`、`*_review*` 的字段，全部纳入"，使**以后每加一个 witness 自动入域**——这是第 18 条修法（把枚举改成算子全集）的同一条教训。
3. cv:446 换成解析后比较：`resolve_principal(anchor.elicitation.intake_issued_by) ∉ forbidden_principals(epoch, claim)`；无法解析即 `BLOCKED_IDENTITY_WITNESS`（cv:53）。
4. T24 域补 intake/zero-hit/T07/receipt principal；新增 `T28`（裁定性 witness 身份可解析且角色不重叠）与 `M29`（同一 principal 以别名签自己 epoch 的 intake / zero-hit / T07 → 必须 `BLOCKED_ROLE_SEPARATION`）。
5. 台账第 20、21 条状态由「设计合同已修」降为「设计合同已修；裁定性 witness 身份域未闭合，待第 22 条关闭」。

---

## 2. 机制级缺陷 M-2：`displayed_set_hash` 的 `null` 不可证伪——合同从不要求"展示"这件事被登记

### 2.1 事实

- cv:104：`displayed_set_hash: <sha256 of exact displayed set, **or null when no set was displayed**>`；cv:882 投影里同样是 `<hash or null>`。
- cv:120 的触发条件是「**展示集合存在**却缺 hash」——即只有"已登记的展示"才会因缺 hash 被拦。没登记 ⇒ 合法 `null` ⇒ `spontaneous` 可填。
- cv:445 的机检谓词查 `prompted_by_publication_ids == []`，**根本不查 `displayed_set_hash`**；cv:119 的实质条件「producer 被展示过任一 `consolidation_derived` publication」是语义前提，合同未指定任何可核对它的数据源。
- 全文没有展示/呈现登记面：`grep -o "[a-z_-]*registry"` 只出现 `published_artifact_registry`、`event_intake_registry`、`unit_registry`、`method-experience-registry`、`max_registry`，无 presentation/display 类；`grep -n 展示` 的 11 处（cv:119、120、124、461、533、534、982、1012、1049、1070、1075）全部是**描述**展示，没有一处规定谁在何时登记展示。
- cv:114 的污点边白名单也不含"被展示 / 被要求阅读"：`derived_from / copied_from / summarized_from / projection_of / mirrors_of / rerun_of / replay_of / snapshot_of` + 显式登记的派生边。读取一份发布文档不在其中，因此派生轴（cv:115、cv:438）也抓不到——它只能在**已登记边**上证明不相交，于是 `BLOCKED_UNPROVEN_INDEPENDENCE` 不触发。

即：elicitation 轴的两个输入（是否展示过、展示了什么集合）只有一侧有记录面，而那一侧由被审计方阵营书写；另一侧（展示方）在本合同里没有任何登记义务。

### 2.2 实盘通道（不是假想）

本仓库现在就有一条强制展示通道：

- `NR:163` 「## 9. 接管规则」，`NR:165` 「后继 Agent 在任何 `generate` 前必须读取：」，`NR:167` 「1. 本 `NAMING_RECOVERY.md`；」；
- `NC:14`（NMC-0007）把该必读登记为 `authority_role: accepted_rule`、`artifact_class: constraint`、`layer: L0`、`blocking: true`；`NC:11`（NMC-0004）「任何 `generate` 前必须先恢复生成能力包」。
- cv:504 已承认 `NAMING_RECOVERY.md` 是恢复记录、「应进入闭包核验的候选」。
- 另一条更直接的通道：`naming-blackboard/owner-decision.md:3-4` 就是一份巩固循环**选定并展示**给 Owner 的集合（「请只用直觉做标记：每行右边标「OK / 喜欢 / 不要」即可」+「35 个候选名字，三方独立审判后…下面分两梯队」）。Owner 对它的每一条回标都是 cv:119 意义上的诱发事件，但仓库里没有任何展示登记面能证明这个集合曾被展示——`displayed_set_hash` 只能凭见证人事后想象填写。

于是下一轮真实出现的观察，其 producer **在产生前被强制阅读了巩固循环自产文档**。按 cv:119 的语义它应是 `elicited`；按 cv:445-446 + cv:104 它是合格 `spontaneous`（`displayed_set_hash: null` 合法，且合同没有任何展示侧记录面可与之对照）。而这条通道恰是 cv:534 自己点名的风险族：「都落在"展示/正向参考 → 后续反馈或控制器学习"通道」——411 的 `controller_overfit_to_positive_reference` 与缺 `pre-exposure` 控制（`03_Evolution/01_Research/03_Tests/organization-naming-411-state.yaml:47-55`）、`MER:150-161` EXP-009「second collapse after Merosophy became the reference leader」都在此通道上。存量 `NC` 25 条 Claim 里含 elicitation/intake/展示字段的行数为 **0**（`grep -c 'elicitation\|displayed_set\|intake\|consolidation_derived\|issued_by'` = 0）。

### 2.3 为什么这是机制级，且与 M-1 不重复

M-1 需要**恶意/共谋**（假 witness）。M-2 在**所有人都诚实**时也成立：intake 见证人（可能真是 Owner 助理或另一 Agent）无从知道巩固循环在别处展示过什么，合同也没有向他提供展示账，于是他如实填 `null` + `spontaneous`。这是"合同依赖一个它从不要求存在的数据面"，属于第 20 条（cv:1012）自称已关闭的那类缺陷仍然存活：**判定轴的输入不可得，而缺失输入不 BLOCKED**。

它也不是"历史映射表未做"。cv:1049 开放的是**存量**重建；M-2 说的是**未来每个 epoch**都没有展示登记义务——把 registry 建成、映射表写全，这个洞仍在。

### 2.4 最小修复（不重开第 21 条 / M26）

1. 在 cv:114 的边语汇中增加 `presented_to / displayed_to / mandated_pre_read`，并**明文规定该类边不进入 `consolidation_derived` 污点闭包、只供 elicitation 轴使用**——这样既补输入面，又不复活我第 8 轮打赢的"引用即污染"（cv:114 的反向污染禁令、M28、第 21 条保持不动）。
2. 新增发布侧登记面：每个 epoch 在发布边界产出 `presentation_registry`（或由 `epoch_projection.published_artifact_ids` 派生的展示事件列表），逐条记 `presented_principal / displayed_set_hash / presented_by / presentation_record_hash`；`epoch_projection` 钉 `presentation_registry_hash`（与 cv:907、cv:908 同法），K1 同步。
3. `displayed_set_hash` 改为**无条件必填**：要么是精确集合 hash，要么是**非 consolidator、非 proposer 签发的 `no_display_receipt`**（照 cv:417 / cv:428 的 `zero_hit_receipt` 习语）。并写入一句与 cv:428 对称的判据：**「`displayed_set_hash: null` 本身不构成"未展示"」**。
4. K16 增加拒绝条件：anchor 的 producer 在本 epoch 有 published artifact 的情况下无任何展示普查记录 → `BLOCKED_UNPROVEN_ELICITATION`。
5. 新增 `T28b` / `M29b`：E1 发布并展示集合 P，但发布边界不写展示登记；Owner 随后回标；合同必须因缺普查 BLOCK。台账第 20 条状态降为「设计合同部分修；展示侧登记未闭合，待第 22/23 条关闭」。

### 2.5 顺带的可达性声明（不单独计为缺陷）

按 M-2 补上展示普查后，"必读自产恢复文档才允许生成"这条现行 L0 强制规则会使**几乎所有在环内产生的观察**被判 `elicited`，`spontaneous` 锚池可能长期为空。v8 对 arm-P 已经建立"空即显式不可运行"的先例（cv:701 `NOT_RUNNABLE_SEALED_DOMAIN_EMPTY`、T11 第 946 行、M24），但对归纳晋升只让**逐条** Claim 静默 `BLOCKED`，从不让**整轮**报告 `promotion_capacity == 0`。我把它列为建议而非机制级缺陷，理由诚实：逐条 BLOCKED 是 fail-closed，不会晋升错东西，也不发布任何伪分（cv:703、cv:1041 已禁止），所以不满足我自己用的"错路可全绿"标准。建议照 arm-P 的形状补一条 `NOT_RUNNABLE_NO_SPONTANEOUS_ANCHOR_POOL` 与 §9.2 的一次普查（统计现有材料中可证 spontaneous 的锚数），以免"registry 建好就能归纳"这个前提长期不被检验。

---

## 3. 本轮搜寻过、但不计为机制级

1. **二值 `spontaneous` 是否过严以致饿死合法证据**：`elicited` 只惩罚"被循环展示过"的 producer；Owner 自有 Logseq 页面（`naming-blackboard/preference-baseline.md:11-14` 来源表：`pages/偏好.md` / `pages/用户模型.md` / `pages/命名协作.md` / `pages/经验.md`）不在循环展示面上，spontaneous 类非空。严是校准问题，不是方向错误。
2. **`elicited` 锚仍可进 `counterexample_set` 与带 `exposure_dependency` 的旁证**（cv:429、cv:775）：只增强反例侧、不增强晋升侧，方向保守，接受。
3. **正向闭包是否放过历史自产文档**：不放过——其正向祖先仍含产出它的 epoch（cv:114-115），M26（cv:981）覆盖。
4. **纯语义复述洗白**（把归纳结论人肉抄进一份新外部材料再当 spontaneous 锚）：provenance 轴本质抓不到，自 v5 job 轴起一贯存在，S3 也点过。归入残留 R-5，不作为本轮缺陷——因为我给不出一个只依赖合同文字、且**不同于** M-1/M-2 已给路径的新反例。
5. **`statement_nl` 双形状**：见 R-1，属合同内部不一致但不改变判定方向。

---

## 4. 残留（不阻断收敛，但必须继续留痕）

| ID | 残留 | 证据 |
| --- | --- | --- |
| R-1 | `statement_nl` 仍是两种形状：§1.3 提案侧写字符串 + `statement_nl_sha256`，§6.1 记录侧写对象（`text/text_sha256/proposal_id/semantic_review_id`）。第 12 条宣称的"拆双 statement"在文本层仍未闭合 | cv:150-151 vs cv:777-781；cv:157 仍要求提案带 `statement_nl_sha256` |
| R-2 | `inference_type: <closed enum>` 至今未枚举，而 cv:439 已在晋升门上评 `anchor.inference_type != generalization`；未枚举的字段被用作计数输入 | cv:360、cv:439 |
| R-3 | Claim 级字段被放到 fact 记录上评值（`inference_type` 属 Claim 属性，anchor 是 normalized fact record），轴混用需一次明确澄清 | cv:360 上下文 vs cv:435-441 |
| R-4 | 实盘 `severe_control_defect_exception`（`MER:13-20`，5 条 requirements）不含 `minimum_independent_jobs`（`MER:10`），与本稿 ≥2 门存在作用域冲突；属 Owner/Governance 裁定，不计入本轮 | `MER:9-20` |
| R-5 | 语义复制洗白（§3 第 4 点）无机械防线 | — |
| R-6 | 存量材料完全无 elicitation/intake/展示字段，第 20/21 条的存量迁移仍是"未实现" | `NC` 25 条 / 命中 0 行；cv:1012-1013、cv:1041 |

---

## 5. 自我修正

1. **我连续两轮只提"加轴"，从不问"新轴的 witness 由谁签、由谁校验"。** 第 8 轮我提出 elicitation 轴，v8 原样采纳了我的字段清单，也**原样继承了我给的弱习语**：我写的是「非 consolidator 主体登记」，没写"解析到 principal registry"。§1.1 第 3 点的字面 `!=` 和 §1.1 表里的裸字符串占位，是我上一轮处方的一部分。今后我提的每一道门必须同时交付：witness 结构 + 它进入哪条校验域的哪一条款 + 对应的换马甲变异；否则该处方视为未完成。
2. **我为第 8 轮的闭包方向赢了"引用边不传播污点"，但没有同时要求展示侧登记。** 结果 v8 的正向闭包严格性反而造成一种安心感："循环外部"已经证明完了，而真正决定 spontaneous 的数据面（谁被展示了什么）从未被要求存在。修复"过严污染"时必须检查"放松后剩下的那个轴，它的输入从哪来"。
3. **对 S1/S3 的收敛判定，我上一轮的处置是对的（S3 的 pair witness 证明我复推有效）；本轮我学到：同轮两份"未找到反例"会被 cv:6 汇总成"机制级收敛"写进文档抬头，而抬头结论的影响大于逐条证据。** 因此我在本轮把每条反驳都锚到具体行号与可复核 grep 命令，而不是只给结论。

---

## 6. 我对 v9 的收敛条件

- **C-1（对应 M-1）**：裁定性 witness 全部使用 §1.1 struct；K15 域以定义式闭集覆盖 `*_issued_by` / `*_receipt` / `*_review*`；cv:446 改为解析后比较且覆盖 cv:119 的三个禁方；`T28`/`M29` 存在；台账 20/21 状态相应降级。做到即撤回 M-1。
- **C-2（对应 M-2）**：`displayed_set_hash` 无条件化（hash 或独立 `no_display_receipt`）+ 展示侧登记面存在并钉进 `epoch_projection` + 「`null` 本身不构成未展示」写入 + K16 缺普查即 BLOCK + `M29b`，且明文声明展示边不进污点闭包。做到即撤回 M-2。
- **C-3（可选，不阻断收敛）**：`NOT_RUNNABLE_NO_SPONTANEOUS_ANCHOR_POOL` 与 §9.2 的 spontaneous 池普查（§2.5）。
- R-1/R-2/R-3 属合同内部一致性：不影响方向判定，但如果 v9 仍不合并 `statement_nl` 两种形状或仍不枚举 `inference_type`，我将在下轮把它们升格为"合同自相矛盾"类缺陷提出。

---

**机制级判定：尚未收敛（2 条：M-1 裁定性 witness 无身份校验域 + 字面 `!=`；M-2 展示侧无登记义务致 `spontaneous` 输入不可核对）。两条各有满足 v8 全部合同、被忠实实现的 validator 放过的反例。**
