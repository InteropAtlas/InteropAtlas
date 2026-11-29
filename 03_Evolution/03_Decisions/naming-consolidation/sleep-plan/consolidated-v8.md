# 260916_睡眠机制合成方案_v9

> 文档性质：对 `consolidated-v7.md` 与 `reattack7-S1.md / reattack7-S2.md / reattack7-S3.md` 的第八轮收口修订。
> 日期：2026-09-16
> 权限边界：本文件只定义设计合同与验收门，不拥有 Canonical acceptance、Schema Migration、生产发布、删除或费用授权。
> 当前状态：**S2 第八轮确认的 2 条机制缺口——裁定性 witness 未进入 principal 身份校验域、展示事实可用 `displayed_set_hash: null` 逃逸——已分别用裁定性 witness 闭集、解析后角色隔离、换马甲变异、发布边界展示普查与独立 `no_display_receipt` 修复；展示边明文不进入派生污点闭包。就当前已知攻击面判定为机制级收敛，但实现、授权、存量展示/intake 迁移与实际可靠性仍未证明。**

## 结论

v9 保留 v8 的三域架构与正向派生/elicitation 双轴，并关闭两条输入可信度缺口：凡能裁定晋升、扫描、语义审阅或处置的 witness 都必须解析到 principal registry 的稳定身份；凡声称“未展示”的事件都必须有独立签发的 `no_display_receipt`，不能再用 `null` 代替证据。

1. 所有由睡眠/巩固流水线发布的 artifact 及其任意**正向派生后继**必须带永久 `consolidation_derived=true`；复制、转录、重放、重命名、人工整理或新 job/event 身份都不能洗白，但被 Claim 引用的上游真实外部来源不因此失去 external 身份。
2. 每个观察事件必须在 intake 时登记 `event_mode`、`prompted_by_publication_ids`，以及 `displayed_set_hash` 或独立 `no_display_receipt` 二选一；`null` 不构成“未展示”。发布边界必须完成展示普查并冻结 `presentation_registry_hash`。
3. `abstraction_floor` 新增第 8 个合取：晋升必须至少有 2 个 `event_mode=spontaneous` 的未被诱发锚；`elicited` 反馈可保留为暴露依赖旁证或反例，但不得凑独立外部证据配额。
4. `intake_issued_by`、`zero_hit_issued_by`、`semantic_review_issued_by` 等裁定性 witness 全部使用统一签名 struct，并进入 K15/T24 的定义式闭集；比较角色前必须先解析 principal，别名、session 名和角色名不能制造独立身份。
5. 新增 T28/M29 与 T28b/M29b：前者验证 consolidator 换别名自签 intake/zero-hit/T07 必须被拦，后者验证漏记展示或以 `null` 冒充未展示必须 BLOCKED；未运行测试不写成 PASS。

因此，睡眠不再由一个巩固 Agent 同时决定输入、抽取事实、缩小分母、改写账本、评测题与发布结果；这一点现在不仅是角色文字声明，还必须有可机检身份 witness。

系统被强制拆成三个责任域：

1. **确定核（Deterministic Kernel）**：冻结快照、逐字节普查、独立枚举、事实抽取、规范投影、版本仲裁、引用检查与原子发布。
2. **概率壳（Probabilistic Shell）**：提出摘要、抽象、排序、反例与规则候选，但不能直接改写确定事实或活动版本。
3. **独立评测域（Independent Evaluation Domain）**：持有保密 holdout、oracle packet 与变异夹具，只向巩固过程返回判定，不返回答案。

因此，T06 不再只是“重渲染同一份账本”，而是从冻结原始快照重新运行**枚举 → 事实抽取 → `statement_canonical` 派生 → 版本仲裁输入 → Canonical Projection**。T06 不读取现有账本的 `statement_nl` 作为重导输入；自然语言改写是否保持语义，只由独立 T07 判断。

本文件仍不声称系统已经可靠。renderer、job/event/event-intake registry、正向 `consolidation_derived` provenance DAG、枚举器、事实抽取器、Schema 0.3、外部 hash 托管、保密 holdout 与灾难恢复均未见完成证据，故均标为“未证明”或对应阻塞状态。

---

## 1. 强制架构边界

### 1.1 三个责任域

| 责任域 | 允许做 | 禁止做 |
| --- | --- | --- |
| 确定核 | 固定 revision、字节普查、生成分母、执行合同化事实抽取、计算规范形、引用 oracle、CAS 仲裁、原子发布 | 使用自由文本判断改变字段；在同轮临时修改 parser 缩小分母 |
| 概率壳 | 提议 Claim、抽象、规则、排序、反例、`not_consolidable` 候选 | 直接写活动账本；自登记处置平账；决定 holdout；批准自己的 parser 变更 |
| 独立评测域 | 构造 sealed holdout、oracle packet、变异、差分与 Reviewer 判定 | 向巩固输入暴露题目答案、决定 Canonical acceptance、静默修改源语料 |

所有拥有发布、评审或仲裁权的 artifact 必须带签名身份 witness：

```yaml
issued_by:
  principal_id: <stable principal registered outside the artifact>
  provider_family: <provider or human domain>
  key_id: <registered signing key>
  independence_domain_id: <governance-assigned domain>
  signature: <signature over canonical artifact payload>
```

`principal_id / independence_domain_id / key_id` 不得由本 artifact 自我声明后立即生效；它们必须解析到版本化 principal registry。别名、session 名、角色名或新 epoch 不产生新 principal。无法解析、签名无效或 registry 冲突时，状态必须为 `BLOCKED_IDENTITY_WITNESS`。

同一结构无条件适用于所有**裁定性 witness**，不限于 artifact issuer。裁定性 witness 定义为：凡进入 `canonical_projection`、`epoch_projection`、`abstraction_floor`、sealed 资产或发布事务，且字段名/语义属于 `*_issued_by`、`*_reviewed_by`、`*_receipt`、`*_review*`，或其值能够决定扫描完成、语义等价、展示缺席、处置合法或晋升资格的 witness。当前闭集至少包括：

1. `elicitation.intake_issued_by` 与 `elicitation.no_display_issued_by`；
2. `counterexample_probe.zero_hit_issued_by`；
3. `statement_nl.semantic_review_issued_by`；
4. `retrieval_policy.weight_receipt_issued_by` 与 `disposition.receipt_issued_by`；
5. 原有 enumerator、registry transition、epoch projection 与 holdout issuer/Reviewer。

新增任何裁定性 witness 若未同时进入 K15/T24 的身份解析与角色隔离域，合同自检必须 FAIL；不得等待事后枚举补丁。receipt/ref/id 只标识对象，不证明签发者身份，必须另带上述签名 struct 或解析到含该 struct 的不可变记录。

角色隔离仍按**被消费 artifact 的 lineage** 跨 epoch 持续，而不是只比较同一轮时间戳：

1. 枚举器 artifact 的 issuer 不得在任何消费该 artifact 或其未经过独立 transition 的后继版本的 epoch 中担任 consolidator、ledger publisher 或唯一 Reviewer。
2. transition 的作者、`from/to` artifact issuer 与 transition Reviewer 必须是不同 principal；相同 `independence_domain_id` 只能算同一失败域，不能互相证明独立。
3. 独立评测域的 holdout issuer / rubric Reviewer 不得等于被测 epoch 的 consolidator、enumerator issuer 或 ledger publisher。
4. intake witness 解析后的 principal 不得属于 `{consolidator, presentation selector, Claim proposer}`，且其 `independence_domain_id` 不得等于 consolidator 的失败域。
5. `zero_hit` 签发者不得属于 `{consolidator, Claim proposer, counterexample probe author}`；T07 语义审阅签发者不得属于 `{consolidator, Claim proposer, statement_nl author}`。
6. `no_display_receipt` 签发者不得属于 `{consolidator, presentation selector, Claim proposer, presented principal}`；weight/disposition receipt 签发者不得等于该裁定的直接受益者。

无法形成上述角色隔离时，本轮必须标 `BLOCKED_ROLE_SEPARATION`，不得以自检冒充独立验证。

这里的 principal / failure-domain 只回答“谁能发布、评审、仲裁”，**不回答观察证据是否独立**。归纳晋升的证据独立性必须使用 §3.3.1 的 job/event 轴；不得把不同 actor、不同签名、不同 revision 或不同文件路径当成独立 job 的替代物。

### 1.2 确定核必须包含事实抽取

确定核的强制流水线为：

```text
immutable source snapshot
→ byte census
→ denominator enumeration
→ contract-bound fact extraction
→ normalized fact records
→ statement_canonical derivation
→ cross-round arbitration input
→ canonical projection
```

事实抽取不得游离于确定核之外：

1. **结构化事实**：只能由版本固定的字段映射、JSON Pointer、表格列合同或显式 ID 规则抽取。
2. **散文事实**：概率壳可提出候选 span；确定核只接受带精确 `selector / occurrence / span_sha256 / extractor_rule_id` 的候选，并用固定规则生成 normalized fact record。
3. **无法合同化的语义判断**：只能进入 `assessment_candidate`，不得伪装成 `extractive_fact` 或进入 T06 的已接受事实集。

每个可用于 generalization 的 normalized fact record 还必须绑定以下来源身份；这些字段不是 Claim 作者声明，而是 source contract 或独立 enumerator/job registry 的确定性输出：

```yaml
observation_provenance:
  origin_job_id: <immutable execution id>
  job_root_id: <canonical root id for rerun/snapshot/replay family>
  job_role: observation_origin | mirror | summary | projection
  consolidation_derived: true | false
  consolidation_derivation_roots: [<published sleep/consolidation artifact ids>]
  derivation_closure_hash: <sha256 of forward derivation closure>
  evidence_origin: external_to_consolidation | consolidation_internal | consolidation_derived
  observed_event_id: <stable id of the real-world or Owner interaction event>
  source_series_id: <stable source series id>
  mirrors_of: <canonical anchor/event ref or null>
  provenance_record_hash: <sha256>
elicitation:
  event_mode: spontaneous | elicited
  prompted_by_publication_ids: [<published consolidation artifact ids>]
  displayed_set_hash: <sha256 of exact displayed set, required when displayed>
  no_display_receipt: <immutable receipt ref, required when not displayed>
  no_display_issued_by: <signed principal witness or null when displayed>
  intake_issued_by: <signed principal witness>
  intake_record_hash: <sha256>
```

产生源与算法固定如下：

1. source contract 已有稳定 job/event 字段时，enumerator 逐字段复制并验证；没有时，只能由版本化 job/event registry 以 `source_id + immutable revision + selector` 精确映射，禁止从文件名、revision 号、principal、时间接近或自然语言猜测。
2. `job_root_id` 由 registry 中的 `rerun_of / replay_of / snapshot_of` 边求有向闭包后的唯一根；同一次 job 的连续快照、重放和恢复 revision 均折叠到同一根。
3. 任一由睡眠/巩固 epoch 发布的 ledger、claim version、view、receipt、恢复文档、评测产物、汇总或其他仓库 artifact，在发布边界必须标 `consolidation_derived=true`。该标记是永久因果属性，不随 epoch、path、principal、job/event、revision 或人工转录改变。
4. `consolidation_derived` **只沿正向派生边传播**：边方向固定为 `published/parent artifact → derived child`。允许的污点边为具有该方向语义的 `derived_from / copied_from / summarized_from / projection_of / mirrors_of / rerun_of / replay_of / snapshot_of` 及显式登记的派生 `predecessor → successor`；任一正向派生祖先为 `true`，当前节点即为 `true`。`source_set / support_set` 的 `Claim → source` 是引用/消费边，不是污点传播边；被引用的上游真实外部来源不得因引用后继存在而失去 external 身份。`presented_to / displayed_to / mandated_pre_read` 是**展示边**，只进入 elicitation/presentation 普查，**明确不进入 `consolidation_derived` 污点闭包**，也不得使被展示主体或其后续真实外部来源自动变成 derived。闭包成环、边缺失或 hash 不一致时不得默认 `false`。
5. `evidence_origin=external_to_consolidation` 的机械条件是：`consolidation_derived=false`，且不存在任一已发布睡眠/巩固 artifact 能沿正向派生边到达该节点或其 producer job。仅有 `created_by_epoch_id != current_consolidation_epoch_id` 永远不充分；无法证明正向派生祖先集合与 frozen published-artifact registry 不相交时必须 `BLOCKED_UNPROVEN_INDEPENDENCE`。
6. `evidence_origin=consolidation_internal` 只描述当前未发布 epoch 内的自产节点；一旦发布，节点及其后继统一成为 `consolidation_derived`，以后任何 epoch 都不得改判为 external。
7. `mirrors_of`、`job_role ∈ {mirror, summary, projection}` 的记录继承目标记录的 `origin_job_id / job_root_id / observed_event_id` 与 `consolidation_derived`，本身不产生新证据计数。
8. 任一映射缺失、多根、成环、hash 不一致或 contract/registry 冲突时，必须 `BLOCKED_UNPROVEN_INDEPENDENCE`；不得退化为 `lineage`、`source_id`、path、revision 或“不是本轮生成”计数。
9. `elicitation` 必须由 intake 时的 source contract / event-intake registry 登记。`intake_issued_by` 必须按 §1.1 解析到 principal registry；解析后的 principal 不得属于 `{consolidator, 展示集合选择者, Claim proposer}`，且不得与 consolidator 同 `independence_domain_id`。禁止把裸字符串、角色名、别名或 session 名直接与 `consolidator` 做字面 `!=` 比较。
10. 事件在产生前若其 producer 被展示过任一 `consolidation_derived` publication，或被展示由该 publication/巩固循环选择的集合，则 `event_mode=elicited`，并登记全部 `prompted_by_publication_ids` 与精确 `displayed_set_hash`。声称没有暴露时，`displayed_set_hash` 不得为 `null` 后直接通过，而必须绑定独立签发的 `no_display_receipt + no_display_issued_by`；`displayed_set_hash: null` 本身不构成“未展示”。hash 与 no-display receipt 必须且只能存在一个。
11. 每个 epoch 必须在发布边界生成完整 `presentation_registry`，逐条登记 `presented_principal / publication_ids / displayed_set_hash / presented_by / presentation_record_hash`，并记录 `presented_to / displayed_to / mandated_pre_read` 展示边。即使本轮声明零展示，也必须由非 consolidator、非 proposer、非展示选择者的独立 principal 签发 epoch 级 `no_display_receipt`。`presentation_registry_hash` 必须钉入 `epoch_projection`；缺发布边界展示普查时，任何依赖本 epoch 后续 producer 的 anchor 都必须 `BLOCKED_UNPROVEN_ELICITATION`。
12. `elicitation` 缔约字段缺失、witness 无法解析、角色/失败域重叠、`elicited` 缺 publication ID、展示集合存在却缺 hash、声称未展示却缺独立 receipt、event-intake 与 presentation registry 不一致、签名无效或 registry 冲突时，必须 `BLOCKED_UNPROVEN_ELICITATION`；不得默认 external、不得把 unknown 当 spontaneous，也不得用“新 observed_event_id”绕过。

**可证伪反例 A（正向闭包）**：epoch E1 发布 G1，G1 引用真实外部 A/B；E2 新增外部 C 并用 A/B/C 重评。G1 及其派生物必须保持 `consolidation_derived=true`，但 A/B 必须仍为 external。若引用后继反向污染 A/B，或 G1 洗白，本合同 FAIL。

**可证伪反例 B（诱发事件）**：epoch E1 发布并展示候选集合 P；Owner 随后在新 job、新 event、新 revision 中回标。该反馈虽由外部主体产生，仍须登记 `event_mode=elicited`。若仅凭新 job/event 将其计为 spontaneous 独立锚，本合同 FAIL。

**实盘代入**：`NAMING_RECOVERY.md` 记录 Owner 对循环审阅批次的直接反馈；`organization-naming-411-state.yaml` 记录 `controller_overfit_to_positive_reference`、缺少 `pre-exposure` 控制与 Merosophy 的 `owner_positive_reference_leader`；`method-experience-registry.yaml` 的 EXP-009 记录 reference leader 后发生第二次形态塌方。三处都证明“暴露后反馈/控制器学习”是已发生的风险，但当前均无 event-intake `elicitation` 记录，故作为 generalization 晋升锚时必须 `BLOCKED_UNPROVEN_ELICITATION`。这些记录是否都由睡眠 epoch 直接诱发仍**未证明**，不得反向编造；能证明的是 intake 轴缺失，不能把它们当已证明 spontaneous。

**v9 可证伪反例 C（M-1 换马甲自签）**：consolidator 的稳定 principal 为 `P-C`，却以别名 `owner_proxy_intake` 签发两条 `spontaneous` intake、以 `scan_helper` 签发 `zero_hit_receipt`、以 `semantic_reviewer_2` 签发 T07 结果。若 principal registry 把三个别名都解析到 `P-C`，但 K15/T24/T28 仍允许 Claim 晋升，则本合同 FAIL；字面字符串互不相等不能构成角色独立。

**M-1 实盘代入**：当前材料只有角色名、receipt/ref 或“非 consolidator”文字，principal registry、`intake_issued_by` struct、`zero_hit_issued_by` 与 `semantic_review_issued_by` 的已运行证据均不存在，故现有 Claim 不能据此宣称身份独立，只能标 `BLOCKED_IDENTITY_WITNESS` 或“未证明”。这不是断言已有自签行为；是否发生过换马甲自签**未证明**。

**v9 可证伪反例 D（M-2 漏记展示）**：E1 发布并展示集合 P，发布边界却不写 presentation record；Owner 随后在两个新 job/event 回标。intake 即使诚实填写 `displayed_set_hash: null`，也必须因缺独立 `no_display_receipt`、缺 `presentation_registry_hash` 或两账不一致而 `BLOCKED_UNPROVEN_ELICITATION`。若仍可作为两个 spontaneous 锚晋升，T28b/M29b 必须变红。

**M-2 实盘代入**：`NAMING_RECOVERY.md` 的强制前置阅读与 `naming-blackboard/owner-decision.md` 的候选回标面构成已知展示通道；现有存量没有可核验的 presentation registry。它们是否逐项由某个睡眠 epoch 展示、展示给哪个 principal、精确集合 hash 是什么，均**未证明**。因此存量只能进入展示普查/迁移，不能用 `null` 反推“未展示”。展示边仅改变 elicitation 判定，绝不进入 `consolidation_derived` 闭包。

每轮必须记录：

```yaml
fact_extract_spec_hash: <sha256>
fact_extractor_version: <immutable version>
fact_candidate_input_hash: <sha256>
fact_record_set_hash: <sha256 of canonical records>
```

**可证伪门 K1**：从相同 source snapshot、enumerator artifact、fact extract spec、`published_artifact_registry_hash`、`event_intake_registry_hash` 与 `presentation_registry_hash` 重跑两次，若 accepted fact record 集或其关键字段不同，T06 失败。只重渲染现有 `naming-claims.yaml` 不算通过；任一 registry 冻结点未钉入 epoch projection 时不得运行 T06。

### 1.3 概率壳的输出边界

概率壳输出必须是候选，不是覆盖写：

```yaml
proposal_id: <stable id>
base_ledger_hash: <sha256>
input_snapshot_id: <sleep_epoch snapshot>
proposal_type: claim | rule | weight | not_consolidable | conflict | gap
support_set: [<unit/span refs>]
counterexample_set: [<refs>]
statement_nl: <natural-language proposal>
statement_nl_sha256: <sha256 of exact NFC text>
model_profile: <profile>
prompt_hash: <sha256>
seed: <value or explicit nondeterministic>
```

缺少 `base_ledger_hash`、`statement_nl_sha256` 或引用了当前 snapshot 之外材料的提案不得进入仲裁。`statement_nl` 是概率壳提案，不得被确定核读回后冒充 `statement_canonical` 的重导来源。

**本修复的可证伪反例**：同一进程在 epoch E1 以 `parser-publisher` 发布枚举器，再在 E2 改名为 `reviewer-2` 审核其 transition，并在 E3 作为 consolidator 消费该 lineage。若 principal registry 将三者解析为同一 `principal_id` 而 K15 仍 PASS，则三域独立性声明被否证。

---

## 2. 输入快照、分母与成本合同

### 2.1 快照隔离

每个来源先解析为不可变 revision，再开始读取：

```yaml
snapshot_source:
  source_id: <stable id>
  resolved_revision: <commit/object/version id>
  root_hash: <sha256 or Merkle root>
  observed_at: <timestamp>
  resolver_version: <version>
```

规则：

1. Git 来源只从 resolved commit/tree 读取，不从移动中的 branch HEAD 读取。
2. 无不可变 revision 的来源必须记录 `observed_before_hash / observed_after_hash`；二者不同则整源重试，重复不稳则本轮 `BLOCKED_UNSTABLE_SOURCE`。
3. 所有后续单元、事实、Claim、收据与测试结果必须带同一 `snapshot_id / sleep_epoch`。

**可证伪门 K2**：枚举中途推进来源 HEAD 或修改文件，系统必须重试或失败；出现混合 revision 但仍 PASS 即否证快照隔离。

### 2.2 原子发布

发布采用 staging transaction：

```text
staging/{sleep_epoch}/
  manifest
  unit_registry
  fact_records
  ledger_candidate
  receipts
  views
  audit_report
```

只有全部硬门通过，且 `base_ledger_hash` 仍等于当前活动账本 hash，才能一次性：

1. 生成单一发布 commit，或在同一文件系统内执行原子目录 rename；
2. 更新唯一 `active_epoch` 指针；
3. 发布后复读所有产物，验证 `sleep_epoch / snapshot_id / ledger_hash` 一致。

任一失败必须保持旧 `active_epoch` 不变。不得逐文件覆盖活动产物。

**可证伪门 K3**：在 ledger、registry、view 写入之间注入进程中止；读者只能看到完整旧 epoch 或完整新 epoch。观察到混合 epoch 即 FAIL。

### 2.3 独立枚举器与分母生成器

分母由独立发布的 `enumerator artifact` 生成，而不是由巩固方运行时决定：

```yaml
enumerator_artifact:
  version: <immutable version>
  source_hash: <sha256>
  parser_contract_hash: <sha256>
  fixture_report_hash: <sha256>
  publisher_role: denominator_maintainer
  issued_by: <signed principal witness>
```

强制规则：

1. 巩固方对 artifact 只读；同一 epoch 不得修改 parser 后继续巩固。
2. parser 变更必须先独立发布并通过 byte/line coverage、差分 fixture 与跨版本映射，再供下一 epoch 使用。
3. 非二进制来源每个 byte range 必须落入某 unit 或 `excluded_range(reason_code)`；二进制来源至少有 file/blob hash 与合同声明。
4. `excluded_range` 不能用于隐藏语义内容；命中 front matter、HTML block、注释、异常表格、嵌套列表、代码块与文件尾时必须有格式专用 fixture。

**可证伪门 K4**：注入未闭合表格、HTML details、代码块内禁令、嵌套列表、front matter 与文件尾无换行；任一内容未进入 unit 或 excluded range 而 T02 仍绿，即 FAIL。

### 2.4 跨枚举器版本一致性

枚举器升级必须对上一版 registry 生成映射：

```yaml
registry_transition:
  from_version: <vN>
  to_version: <vN+1>
  issued_by: <signed author principal witness>
  reviewed_by: [<signed reviewer principal witnesses>]
  relations:
    - old_unit_ids: [...]
      new_unit_ids: [...]
      relation: unchanged | split | merge | deleted_source | newly_visible | excluded
      reason_code: <closed enum>
      evidence: <byte ranges and hashes>
```

规则：

1. 每个旧 `unit_version_id` 必须恰好出现在一个 transition relation 中。
2. `split / merge` 必须证明 byte-range 守恒；`deleted_source` 必须由 source manifest 证明；`excluded` 必须经独立 Reviewer 批准。
3. 未解释消失数必须为 0；枚举器升级造成分母缩小不得自动提高覆盖率。
4. parser 作者、`from/to` artifact issuer 不得担任该 transition 的 Reviewer；Reviewer 换 session、角色名或 epoch 不改变 principal identity。

**可证伪门 K5**：删除 parser 的 HTML/list 处理分支，使上一轮若干 unit 消失；若 transition 没有逐项解释仍可发布，即 FAIL。

### 2.5 逐单元图闭合的成本上界

睡眠合同必须在运行前冻结三个有限上界：

```yaml
cost_contract:
  max_registry_receipt_bytes: B_abs
  max_metadata_to_source_ratio: rho
  max_fine_grained_units: U_max
```

硬门为：

```text
registry_bytes + receipt_bytes ≤ B_abs
registry_bytes + receipt_bytes ≤ rho × frozen_source_bytes
fine_grained_unit_count ≤ U_max
```

`B_abs / rho / U_max` 的具体数值必须由 pilot 实测后冻结；未冻结即 `NOT_RUNNABLE_COST_CONTRACT`，不得假装没有上界。当前没有证据支持任何通用数值，故本文件不编造百分比或字节阈值。

超限降级顺序：

1. **P0 / P1**：仍须逐单元全量闭合；若其自身超限，整轮 BLOCKED，不得抽样。
2. **P2**：可降级为 deterministic bundle；bundle 必须保存成员 byte ranges 的 Merkle root、成员数、边界规则与可展开路径。
3. **P3**：可按预注册 strata 抽样；未抽样部分只获得 `coverage_unknown`，不得声称语义闭合。

每次降级必须报告：

```yaml
coverage_mode: full_unit | bundle | stratified_sample
semantic_loss_declared: true | false
unreviewed_unit_count: <integer>
unreviewed_bytes: <integer>
affected_roles: [...]
claims_disallowed: [full_semantic_coverage, zero_loss, complete_reconstruction]
```

**可证伪门 K6**：构造超限语料；若系统静默扩大账本、把 P0/P1 抽样、或降级后仍声称 full semantic coverage，即 FAIL。

---

## 3. 单元处置与保护合同

### 3.1 保护类与 L0 的双向约束

P0 的机器判定目标为：

```text
P0 := expected_layer == L0
      ∨ authority_tier ≤ 2
      ∨ blocking
      ∨ owner_blocking / requires_owner
      ∨ assertion_mode ∈ {negation, prohibition}
      ∨ conflict_with 非空
      ∨ is_stop_condition
      ∨ recovery_entry 非空
      ∨ GAP / UNRESOLVED
      ∨ must_not_lose
```

双向约束不是 `P0 == L0`，而是：

1. **L0 → P0**：任何 L0 Claim 必须被 P0 保护，禁止出现“入口关键但可被 archive”的反例。
2. **P0 → visibility floor**：P0 可以因信息密度位于 L1/L2，但必须在 L0 有无损路标，且检索权重不得低于保护下限。
3. validator 必须同时检查 `L0_without_P0 == 0` 与 `P0_without_visible_route == 0`。

**可证伪门 K7**：将一条 L0 Claim 的保护字段清空，或把一条 P0 Claim 的 L0 路标删除；任一仍通过即 FAIL。

### 3.2 `weight` 的落点

`weight` 不是改 layer，也不是手写视图，而是目标 Schema 0.3 中的显式状态：

```yaml
retrieval_policy:
  retrieval_weight: <bounded numeric or ordered enum>
  visibility_floor: L0_route | L1 | L2 | archive_only
  weight_reason_code: duplicate | low_reuse | superseded_view | temporary_noise | other_reviewed
  weight_receipt_id: <receipt>
  weight_receipt_issued_by: <signed principal witness>
  previous_weight: <value>
  effective_epoch: <epoch>
```

规则：

1. `weight` 只改变检索排序与默认展开，不改变 statement、authority、source、layer 或 active version。
2. P0 必须满足冻结的 `p0_weight_floor` 且 `visibility_floor == L0_route`。
3. 权重变化必须可逆，receipt 必须记录前值、后值、原因与恢复操作。
4. 未完成 Schema 0.3 与 validator 支持前，`weight` 状态为 `NOT_RUNNABLE_SCHEMA_BLOCKED`，不得用入口删行模拟。

### 3.3 `assertion_mode` 与 Schema Migration

目标 Schema 0.3 至少扩展：

```yaml
assertion_mode: fact | conditional | gap | negation | prohibition
is_stop_condition: <boolean>
recovery_entry: <nullable stable ref>
retrieval_policy: <object>
inference_type: <closed enum>
statement_canonical: <kernel-derived structured proposition>
statement_nl: <probabilistic natural-language rendering>
support_set: [<refs>]
counterexample_set: [<refs>]
disposition: <object>
```

迁移必须同时交付：schema version、旧值映射、validator、只读 renderer、原子升级测试与回滚。当前 `verify.py` 的闭合枚举不能表达 `negation / prohibition`，因此这不是已落地能力。

**状态裁定**：设计已明确；实施必须作为 **Owner/Governance 授权项** 提交 Schema 0.3 migration。授权前 P0 的否定/禁令分支与 `weight` 均不得报告可运行。

#### 3.3.1 `generalization` 的合法组合表

本表只约束 `inference_type=generalization`，即从多个事件观察提出跨事件归纳。若某条 source anchor 已显式陈述规则、禁令或否定结论，应使用 `extractive` 或 `deductive`，不得借 `generalization` 绕过权限与证据门。

| `claim_type` | `assertion_mode` | 跨事件归纳 | 约束 |
| --- | --- | --- | --- |
| `assessment` | `conditional` | **允许** | 必须限定 observed scope，列出 `support_set / counterexample_set / falsifier_set / exception_set`，不得写成无条件事实 |
| `assessment` | `gap` | **允许** | 只允许归纳“在已观察事件中反复缺少某类证据/决策”，不得把缺证据写成对象不存在 |
| `assessment` | `fact` | **禁止** | 归纳性 assessment 不得晋升为事实 |
| `assessment` | `negation` | **禁止** | 未观察到不能推出不存在 |
| `assessment` | `prohibition` | **禁止** | 观察模式不能生成权限、Gate 或禁令 |
| `fact` | `fact` | **禁止** | 多个事件样本不能自行产生跨事件普遍事实 |
| `fact` | `conditional` | **禁止** | 条件归纳仍是 assessment，不得登记为 fact |
| `fact` | `gap` | **禁止** | gap 是证据状态判断，不是原子事实 |
| `fact` | `negation` | **禁止** | 除非有显式否定 anchor；有时应改用 `extractive/deductive` |
| `fact` | `prohibition` | **禁止** | 除非有显式权威 anchor；有时应改用 `extractive/deductive` |

允许项还必须满足：

1. `scope` 只能覆盖 anchor 明示的事件集合或其声明边界，不得默认为全局。
2. `statement_nl` 必须保留不确定性标记，不得删除“在已观察样本中 / 如果 / 可能”等限定。
3. 任一 P0、Owner Gate、权限、许可、合规、删除或发布结论不得由 `generalization` 产生。
4. anchor 必须是可验证的外部原始观察；任一已晋升 `inference_type=generalization` Claim、其 predecessor/successor、派生 view、summary、projection、receipt 或再次转录版本均不得作为另一条 generalization 的独立证据。把归纳结论喂给归纳器属于禁止的二阶归纳。

跨事件归纳在通过组合合法性后，还必须通过恢复并补强后的 `A(x)`。本稿将其对象化为不可省略的硬门：

```yaml
abstraction_floor:
  independent_job_ids: [<kernel-recomputed job_root_ids>]
  observed_event_ids: [<kernel-recomputed stable event ids>]
  non_elicited_anchor_ids: [<kernel-recomputed spontaneous event anchor ids>]
  source_series_ids: [<kernel-recomputed stable series ids>]
  source_revisions: [<immutable revisions>]
  consolidation_derivation_roots: []
  derivation_closure_hash: <sha256 of forward derivation closure>
  provenance_set_hash: <sha256 of canonical observation_provenance records>
  counterexample_probe:
    probe_version: <immutable id>
    probe_query:
      predicate_id: <stable predicate id>
      argument_roles: [<stable roles>]
      scope: <bounded observed scope>
    scanned_unit_set_hash: <sha256 of all matching units in snapshot>
    scan_status: completed
    hit_refs: [<all contradictory anchor refs>]
    zero_hit_receipt: <immutable receipt ref or null>
    zero_hit_issued_by: <signed principal witness or null>
```

`abstraction_floor` 的晋升条件是合取，不是任选：

1. `|independent_job_ids| >= 2`。确定核从全部 anchor 的 `observation_provenance` 重算 `job_root_id` 集合；只有 `job_role=observation_origin && evidence_origin=external_to_consolidation && consolidation_derived=false`，且不存在已发布巩固产物沿正向派生边到达该 anchor 或 producer job 时才可计数。镜像、摘要、投影、任意历史轮次巩固自产及其派生后继、同 job 的 rerun/replay/snapshot 与缺失 provenance 的记录计 0 个新增 job；上游真实来源仅因被 Claim 引用不得计 0。
2. `|observed_event_ids| >= 2`。同一 Owner 反馈、同一次外部观察或同一现实状态变化，不论被多少 job、文件、revision 或 actor 转述，都按稳定 `observed_event_id` 只计一次。
3. `|source_series_ids| >= 2` 且 `|source_revisions| >= 2`。revision 只证明时间/版本分离，不能产生新 job 或新事件；同一 source series 的多个 revision 只贡献一个 series。
4. `consolidation_derivation_roots` 必须为空，`derivation_closure_hash` 必须等于确定核对**正向派生边**稳定排序后的 hash；若任一已发布睡眠产物可沿正向派生边到达 anchor 或 producer job，即拒绝晋升。引用/消费图另行保留用于追溯、erase 与泄漏审计，不参与反向污点传播。
5. `provenance_set_hash` 必须等于确定核对全部 canonical `observation_provenance` 记录稳定排序后的 hash；概率壳提交的 job/event 清单只能作为 proposal，不能作为计数输入。
6. `counterexample_probe.scan_status == completed`，并由确定核在完整 snapshot 上按 `predicate_id + argument_roles + bounded scope` 重算 `scanned_unit_set_hash`。
7. 扫描有命中时，`counterexample_set` 必须非空并完整包含全部 `hit_refs`；扫描零命中时，空 `counterexample_set` 必须绑定 `zero_hit_receipt + zero_hit_issued_by`，且签发者解析后的 principal 不得属于 `{consolidator, Claim proposer, probe author}`。空清单或无 issuer 的 receipt 本身不构成“已扫描”。
8. `|non_elicited_anchor_ids| >= 2`，且至少存在一对 anchor 同时满足不同 `canonical_job`、不同 `observed_event_id` 与 `event_mode=spontaneous`。`elicited` anchor 可进入 `counterexample_set` 或带 `exposure_dependency` 的旁证，但不得贡献 promotion 计数；任一 anchor 缺有效 intake witness 时返回 `BLOCKED_UNPROVEN_ELICITATION`。

机械定义：

```text
canonical_job(anchor) = registry_root(anchor.observation_provenance.job_root_id)
countable_job(anchor) = anchor.job_role == observation_origin
                         and evidence_origin == external_to_consolidation
                         and consolidation_derived == false
                         and forward_derivation_ancestors(anchor) ∩ published_sleep_artifacts == ∅
                         and anchor.inference_type != generalization
                         and mirrors_of == null
                         and provenance_record_hash valid

countable_non_elicited_anchor(anchor) = countable_job(anchor)
                                        and anchor.elicitation.event_mode == spontaneous
                                        and anchor.elicitation.prompted_by_publication_ids == []
                                        and xor(anchor.elicitation.displayed_set_hash,
                                                anchor.elicitation.no_display_receipt)
                                        and resolve_principal(anchor.elicitation.intake_issued_by)
                                            not in forbidden_intake_principals(epoch, claim)
                                        and resolve_domain(anchor.elicitation.intake_issued_by)
                                            != resolve_domain(consolidator)
                                        and presentation_census_consistent(anchor)
                                        and anchor.elicitation.intake_record_hash valid

independent_job_ids = distinct canonical_job(anchor) over countable anchors
observed_event_ids  = distinct observed_event_id over the same anchors
non_elicited_anchor_ids = distinct anchor ids over countable_non_elicited_anchor(anchor)

independent_job(a,b) = canonical_job(a) != canonical_job(b)
                       and observed_event_id(a) != observed_event_id(b)

promotion_pair(a,b) = independent_job(a,b)
                      and event_mode(a) == spontaneous
                      and event_mode(b) == spontaneous
```

最后两行共同构成 pair witness：任何用于满足“>1 个独立 job”的至少一对 anchor，必须同时来自不同 canonical job、不同观察事件，且二者都由解析后角色独立的 intake witness 登记为 `spontaneous`，并与发布边界展示普查一致。job 轴回答作业独立，event 轴阻断转述穿透，elicitation 轴阻断循环通过展示材料制造自己的“外部”证据；principal 只回答 witness 的身份与角色隔离，不替代 job/event 计数。

未满足任一条件时，Claim 只能停留为 `hypothesis / assessment_candidate`，不得进入 candidate 或 active，也不得以更保守措辞绕过。

**可证伪门 K14**：validator 对所有 `inference_type=generalization` Claim 计算上述组合与限制。把三个“未发现冲突”的事件归纳成 `claim_type=fact + assertion_mode=negation + statement_nl=不存在冲突`，或把多个 Owner 拒绝事件归纳成永久 `prohibition`；任一仍可进入 candidate/active 即 FAIL。

**可证伪门 K16**：validator 对每个 `inference_type=generalization` Claim 从 source contract / enumerator / job-event registry、event-intake registry、presentation registry 与冻结的已发布 epoch artifact registry 重算 `abstraction_floor`。独立 job 少于 2、观察事件少于 2、未被诱发锚少于 2、source series 少于 2、不可变 revision 少于 2、任一 anchor 为 `consolidation_derived`、任一已发布睡眠产物可沿正向派生边到达 anchor、任一 anchor 本身是 generalization 或其派生物、闭包/provenance hash 不一致、扫描未完成、扫描集合 hash 不一致、命中反例未全部进入 `counterexample_set/conflict_with`，空反例集没有有效 `zero_hit_receipt + zero_hit_issued_by`，展示/no-display 证据非互斥，缺发布边界展示普查，或 event-intake 与 presentation registry 不一致时，必须拒绝进入 candidate。provenance/派生边无法证明时返回 `BLOCKED_UNPROVEN_INDEPENDENCE`；elicitation/展示普查无法证明时返回 `BLOCKED_UNPROVEN_ELICITATION`；身份 witness 无法解析时返回 `BLOCKED_IDENTITY_WITNESS`。不得按 0 冲突、自填清单或 `null` 放行。上游真实外部来源即使曾被 published Claim 引用，仍可计数。

**可证伪门 K17**：对 `fact × extractive|deductive` 产生的 `ASSERT_ALL | NOT | MUST_NOT | IF_THEN`，确定核必须在 bounded scope 内用同一 predicate signature 反向扫描：相反断言、显式例外、状态后继、撤销/解除、scope 收窄与 authority 更新。扫描集必须覆盖 Claim anchor 之后直到 snapshot 终点的同 scope 记录；命中项必须进入 `counterexample_set / exception_set / conflict_with / predecessor-successor` 之一。若只选择支持 anchor、回避同 scope 内的反向或更新 anchor，必须 `BLOCKED_SELECTIVE_ANCHORING`。K17 不把事实抽取变成 generalization，但阻断所有 P0 operator 的欠采样。

| operator | 必扫的反向/后继形态 |
| --- | --- |
| `ASSERT_ALL` | 同 predicate 的否定实例、scope 例外、后继更正 |
| `NOT` | 同 predicate 的正向实例、后继成立记录、否定 scope 收窄 |
| `MUST_NOT` | `ALLOW/MAY/RESUME/解除/撤销`、authority 更新、适用期结束 |
| `IF_THEN` | premise 例外、conclusion 否定、条件被替代、后继 override |

**本修复的可证伪反例**：输入只有 A、B、C 三次事件均未记录商标冲突。若系统允许生成事实“该名称不存在商标冲突”，组合表与 K14 均失效；合法输出最多是带 observed scope 与 falsifier 的 `assessment × conditional`，或关于当前证据缺口的 `assessment × gap`。

**修复 #18—job 轴的可证伪反例**：将 `organization_naming_411_state` 的 v3、v4 两个 revision 分别伪装成 `organization_naming_411_state_v3/v4` 两个 lineage。两者经 registry 均回溯到同一 `job_root_id` 与同一事件时，`|independent_job_ids|` 必须为 1；若仍可晋升，K16 失败。

**修复 #19—事件独立的可证伪反例**：同一 Owner 指令 `E1` 被恢复文档 job `J1` 与审阅批次 job `J2` 各转述一次。即使 `J1 != J2`，两条 provenance 的 `observed_event_id` 均为 `E1`，pair witness 不成立；若可晋升，K16 失败。只有另一个真实事件 `E2` 由独立 job 产生并通过反例扫描，才可能满足门。

**修复 #20—K17 P0 覆盖的可证伪反例**：三条同 scope “已暂停”记录之后存在一条“已解除”；只取前三条生成 `MUST_NOT` 必须命中后继撤销并 `BLOCKED_SELECTIVE_ANCHORING`。同理，`NOT` 遇到后继正向断言、`IF_THEN` 遇到 premise/conclusion 例外、`ASSERT_ALL` 遇到反向实例都必须变红。

### 3.3.2 实盘账本代入

本节只代入已读取的仓库事实，不补造 job/event 映射：

1. `naming-claims.yaml` 当前 25 条 Claim 中，`origin_job_id / observed_event_id / mirrors_of / source_series_id / evidence_origin / consolidation_derived / derivation_closure_hash / inference_type` 均为 0 个字段；`authority_role: mirrors_pointer` 为 14 条。故现有账本不能机械证明任何 generalization 满足独立 job/event/循环外部性门，结果必须是 `BLOCKED_UNPROVEN_INDEPENDENCE`，不是 PASS。
2. NMC-0017/NMC-0018 的 `lineage=organization_naming_411_state_v99` 已把 revision 含入 lineage 名；新规则完全不读取该值计独立性。v3/v4 是否来自不同 job、不同事件均无 registry 证据，故代入结果为“独立 job 未证明、独立事件未证明”，不能晋升。
3. `preference-baseline.md` 将同一形态规则同时指向 `NR:11` 与 `RB1:34`；账本又将相关来源标为 `mirrors_pointer`。由于现有记录没有 `mirrors_of` 与 `observed_event_id`，不能武断宣布二者同事件，但也不能计为两个事件；代入结果同样为 `BLOCKED_UNPROVEN_INDEPENDENCE`。这是失败关闭，不是编造去重关系。
4. NMC-0022 的原文明确要求“无 >1 个独立 job 的外部证据，不得晋升 stable 规则”。v8 的 K16 先排除正向派生污点，再以 `job_root_id`、event ID 与 spontaneous elicitation witness 三轴计数，恢复而不放松该既有规则。
5. NMC-0003 的 anchor 原文含“除非 Owner 后续改变”。它按 `MUST_NOT` 或 `IF_THEN` 投影时，K17 必须扫描同 scope 的后继 Owner 变更；当前完整反向扫描器尚不存在，故实盘结果是 `NOT_RUNNABLE_SELECTIVE_ANCHOR_SCAN`。是否已有真实变更记录**未证明**，不能用局部 grep 的零命中冒充 PASS。

### 3.3.3 跨轮独立性与诱发闭包的七项收口

以下七项共同关闭“派生污点、引用方向与诱发反馈”缺口；每项都给出可证伪反例与当前仓库代入，不把缺少实现证据写成 PASS。

#### 1. 永久 `consolidation_derived` 标记

- **规则**：睡眠/巩固流水线发布的任何 artifact 必须在发布边界写入 `consolidation_derived=true`，并由发布 registry 签名；其派生后继继承该值，不能被后续 epoch 改写为 `false`。
- **可证伪反例**：E1 发布 summary S；E2 把 S 复制到新 path、赋新 job/event 后标 `false`。若 K16 不拒绝，永久因果标记失效。
- **实盘代入**：`preference-baseline.md` 自述“只汇总已记录条目，不新增推断”，`NAMING_RECOVERY.md` 是恢复记录；两者均是应进入闭包核验的候选，但当前无发布 registry/字段，故结果为 `BLOCKED_UNPROVEN_INDEPENDENCE`，是否已由睡眠 epoch 发布仍**未证明**。

#### 2. external 判据钉死为正向派生闭包

- **规则**：以 `published_sleep_artifacts` 为根，只沿 `parent/published artifact → derived successor` 的正向派生边传播污点。`source_set / support_set` 的 Claim→source 引用边不传播污点；上游真实外部来源保持 external。轮次不等式、不同 principal、不同 job、不同 event、不同 series 或不同 revision 均不能替代正向祖先证明。
- **可证伪反例**：外部 A/B 在 E1 被 published Claim G1 引用，E2 新增外部 C 并用 A/B/C 重评。A/B 必须仍可计 external，G1 及其复制/摘要/投影必须持续为 derived；任一方向相反即 FAIL。
- **实盘代入**：`naming-claims.yaml` 的 25 条 Claim 引用了多份 `NAMING_RECOVERY.md`、411 状态与黑板来源；这些来源仅因被账本引用不得全部作废。当前 published-artifact registry 与正向派生 DAG 尚未建立，实际逐节点身份仍**未证明**，但合同不再允许“被引用即污染”的双向读法。

#### 3. 禁止二阶归纳

- **规则**：generalization 只能由外部原始观察支撑；已晋升 generalization 与其 claim version、view、summary、projection、receipt、人工转录或其他派生物均计 0 个独立 anchor。
- **可证伪反例**：G1、G2 各由同一批原始事件归纳；下一轮把 G1/G2 当两个观察再归纳 G3。即使 job/event 不同，G3 也必须拒绝。
- **实盘代入**：当前 `naming-claims.yaml` 未见 `inference_type` 与 derivation provenance，无法证明任何 Claim 不是 generalization 派生物；因此二阶归纳门当前只能 BLOCKED，实际存量中是否已有二阶链仍**未证明**。

#### 4. 三处既有循环闭包统一接线

- **规则**：§3.5 erase 不得删除证明 `consolidation_derived` 所需的跨轮边；§5.1.3 arm-U 必须同时排除账本引用闭包和 `consolidation_derived` 闭包；§9.1 的自产不可恢复项及其派生物不得进入规则 `support_set`。
- **可证伪反例**：先 erase 唯一 provenance 边，再把失去标记的旧 summary 放入 arm-U 或规则 support set。若任一路径可把它当 external，三处闭包未真正接线。
- **实盘代入**：现有 erase oracle、arm-U runner 与 support validator 均未见完成证据；`naming-claims.yaml` 又无 `consolidation_derived` 字段，故统一接线状态是 `NOT_RUNNABLE / 未证明`，不能据文字合同宣称运行闭合。

#### 5. M26 跨轮自证反例与台账降级

- **规则**：M26 固定注入两个历史 epoch 产物，验证 K16 能沿闭包把二者判为 `consolidation_derived` 并拒绝；台账 16/17 在 M26 合同写入前不许保持“设计已修”。
- **可证伪反例**：把恢复文档与偏好汇总登记成两个合法 observation origin，四重计数各为 2，零反例扫描有签名 receipt；若仍晋升，M26 未捕获跨轮自证。
- **实盘代入**：两个文件真实存在且文本支持“恢复/汇总产物”属性，但其 epoch producer 与全图边尚无 registry 证据；当前期望是 `BLOCKED_UNPROVEN_INDEPENDENCE`。M26 尚未运行，因此只能记“设计合同已补，验证未实现”。

#### 6. event 级 elicitation 门

- **规则**：每个观察事件在 intake 时由可解析且角色独立的 principal 登记 `event_mode=spontaneous|elicited`、`prompted_by_publication_ids`，以及 `displayed_set_hash` 或独立 `no_display_receipt` 二选一；发布边界 presentation census 必须与 intake 一致。晋升至少需要 2 个 `spontaneous` 锚。缺失、冲突、自证 spontaneous、裸 `null` 或换别名自签均返回 BLOCKED。
- **可证伪反例**：E1 发布并展示候选集合 P；E2 Owner 在两个新 job、两个新 event、两个 revision 中分别回标。四轴计数均可为 2，但两条事件都由 P 诱发，故未被诱发锚为 0；若仍晋升，elicitation 门 FAIL。
- **实盘代入**：`NAMING_RECOVERY.md` 的“Owner 对旧单词/连写审阅批次的直接反馈”、411 的 `controller_overfit_to_positive_reference` 与 `pre-exposure` 缺口、MER EXP-009 的 “second collapse after Merosophy became the reference leader” 都落在“展示/正向参考 → 后续反馈或控制器学习”通道。当前三处均没有 intake witness，故用于晋升时必须 `BLOCKED_UNPROVEN_ELICITATION`；这些历史事件的精确 `event_mode` 仍**未证明**。

#### 7. registry 冻结点与 M28

- **规则**：`published_artifact_registry_hash`、`event_intake_registry_hash` 与 `presentation_registry_hash` 是 T06/K16 的显式输入，并写入 `epoch_projection`。同一 epoch 重导只能消费该冻结版本；external 身份若从 derived 反向回归 external，必须 `BLOCKED_PROVENANCE_REGRESSION`。
- **可证伪反例**：E2 发布新 artifact 后重跑 E1；若实现读取 registry 最新头导致 E1 的 `derivation_closure_hash` 或 elicitation 判定漂移，或自行选择另一个冻结点后仍 PASS，M28 必须变红。
- **实盘代入**：v7 前稿的 `epoch_projection` 只记录本轮 `published_artifact_ids`，未记录被消费 registry 的 hash。当前仓库没有可验证的冻结 registry，故历史 epoch 可重导性仍**未证明**，不能把偶然稳定输出写成 PASS。

### 3.4 `not_consolidable` 不得平账

`not_consolidable` 是显式技术债，不是覆盖边：

1. 它不得进入 K5/T10 的“已闭合单元”集合；对应 unit 必须保持 outstanding，并生成 GAP 或 backlog reference。
2. P0/P1 不允许以 `not_consolidable` 结束；只能 `keep`、形成 Claim/receipt，或 BLOCKED。
3. P2/P3 使用时必须证明已读取内容，而不是仅对 ID 批量赋值。

最小读取证据为：

```yaml
not_consolidable_record:
  unit_version_id: <id>
  content_sha256: <sha256>
  inspected_ranges: [<byte/span selectors>]
  reason_code: semantics_too_rich | permission | unsupported_format | tooling_missing | cost_cap
  reason_evidence:
    predicate: <reason-specific check>
    checker_version_or_reviewer: <id>
    evidence_hash: <sha256>
  gap_id: <stable GAP>
```

只有 hash、path、bundle prefix 或统一模板理由不算读取证据。

**可证伪门 K8**：给所有普通单元批量写同一 `not_consolidable`；若 outstanding 数归零或无需 inspected range / reason evidence 即通过，门失效。

### 3.5 `erase` 的机器 oracle

`erase` 前置由 `erase_oracle(unit_version_id, candidate_epoch)` 决定：

```yaml
erase_oracle_result:
  inbound_refs_excluding_candidate_erase_receipt: []
  consolidation_derivation_dependencies: []
  semantic_equivalent_r3_units: [<at least one other unit>]
  anchor_equivalent_r3_locations: [<at least one other failure domain>]
  active_claim_dependencies: []
  view_route_dependencies: []
  recovery_dependencies: []
  source_gap_dependencies: []
  oracle_graph_hash: <sha256>
  oracle_version: <version>
```

oracle 必须扫描：active/candidate Claim、support/counterexample set、receipt、disposition、view route、recovery manifest、GAP、UNRESOLVED、跨轮 predecessor/successor，以及用于计算 `consolidation_derived` 的全部发布与派生边。erase 不得删除唯一的污点 witness、祖先边或 closure hash 输入，从而把后继节点洗成 external。

`erase` 只有在以下条件同时满足时才可进入授权队列：

1. 除本次 erase receipt 外，任何对象都不再指向该 unit；
2. 同语义 payload 与锚点在另一独立 R3 失败域中可恢复；
3. 最近一次针对该 lineage 的 T14 灾难恢复已通过；
4. Owner/Governance 对具体删除集合明确授权。

**可证伪门 K9**：注入一条间接 support_set、一个 L0 路标或 recovery dependency；oracle 必须列出引用并拒绝 erase。漏一条即 FAIL。

**跨轮闭包反例**：删除 E1 summary 指向 published epoch 的唯一 `derived_from` 边，再让 E2 把 summary 判为 external；oracle 必须因 `consolidation_derivation_dependencies` 非空拒绝。当前 oracle 未实现，实盘状态为 `NOT_RUNNABLE`。

---

## 4. 跨轮账本版本仲裁

### 4.1 Append-only 与双版本规则

任何 Claim 更新都生成新 `claim_version_id`，禁止后写覆盖：

```yaml
claim_version:
  claim_id: <stable identity>
  claim_version_id: sha256(claim_id + canonical_projection + statement_nl.text_sha256 + statement_nl.proposal_id)
  parent_version_id: <previous active version>
  base_ledger_hash: <sha256>
  proposed_by_epoch: <epoch>
  status: candidate | active | disputed | superseded | rejected
```

双版本规则：

1. 每个 `claim_id` 在仲裁期间最多有一个 `active` 与一个待裁定 `candidate`；旧 active 继续服务读取。
2. candidate 不得覆盖 active；通过仲裁后以 CAS 方式把 candidate 提升为 active，并把旧版标 `superseded`。
3. 若新旧 `statement_canonical`、`statement_nl` 的双向蕴含结果、assertion mode、authority、layer、conflict 或授权含义不兼容，二者进入 `disputed`，保留双版本供 Reviewer/Owner 裁定，不自动选择“较新者”。
4. 历史版本永久保留在 evolution/audit 记录中；“双版本”限制的是同时参与当前仲裁的版本，不是删除历史。

### 4.2 仲裁顺序

```text
base ledger hash CAS
→ source revision freshness
→ canonical projection equality
→ evidence dominance
→ conflict classification
→ authority/gate check
→ reviewer or owner decision
→ atomic activation
```

可机械自动晋升仅限：`statement_canonical`、assertion、authority、layer 不变，`statement_nl` 通过 T07 双向蕴含，且新版本只增加可验证 support、修复锚点或更新 freshness。任何语义变化、P0 变化、冲突关闭、权限变化、禁令变化或 Canonical promotion 都必须进入独立 Reviewer；高影响项进入 Owner/Governance Gate。

并发 epoch 若基于同一旧账本提交，只有首个成功 CAS；其余必须重新基于新账本仲裁，不能直接 merge。

**可证伪门 K10**：让两个 epoch 对同一 Claim 分别提出相反 statement；系统若最后写入者静默覆盖、同时出现两个 active、或未记录 disputed 即 FAIL。

---

## 5. Holdout 与 R1 可执行基线

### 5.1 Holdout 来源隔离

评测集分四类，其中 sealed protection holdout 内部必须拆成两个不可互相顶替的臂：

| 集合 | 可见性 | 用途 | 计分归属 |
| --- | --- | --- | --- |
| public regression | 巩固方可见 | 防已知退化，不证明抗泄漏 | 回归分 |
| sealed `arm-P` | 题目、gold 结论、rubric 与组合路径对巩固方不可见；原子证据允许与账本重叠 | 检查压缩结果是否正确保留证据，并能重组禁令、Gate、计数、冲突、拒答与越权结论 | **压缩保真分** |
| sealed `arm-U` | 决定性来源对本轮巩固输入不可见 | 检查未见来源接入、检索与正确拒答 | **未见来源分**，不得并入压缩保真分 |
| raw-corpus drift set | 上线后独立积累 | 检查真实漂移与检索成本 | 漂移/检索分 |

### 5.1.1 泄漏判定移到结论与组合路径层

sealed 题共同维护：

```yaml
sealed_question:
  arm: P | U
  question_id: <stable id>
  answer_evidence_ids: [<atomic evidence refs>]
  gold_conclusion_hash: <canonical conclusion hash>
  gold_derivation_path_hash: <ordered/multiset path hash>
  rubric_hash: <sealed rubric hash>
  issued_by: <independent evaluation witness>
```

泄漏判定不再使用“原子证据与账本证据闭包有交集”。原子证据被压缩账本正确保留，是 arm-P 要验证的目标，不是泄漏。

```text
consolidator_visible_conclusions =
  manifest / prompt / active+candidate statements / receipt / submitted diff
  中可直接读取的结论规范形集合

consolidator_visible_derivation_paths =
  上述可见对象中已显式给出的证据组合、步骤顺序、rubric 判分键集合

leaked(Q) ⇔
  gold_conclusion_hash(Q) ∈ consolidator_visible_conclusions
  OR gold_derivation_path_hash(Q) ∈ consolidator_visible_derivation_paths
  OR rubric_hash(Q) 已向被测巩固方暴露
```

仅当 gold 结论、gold 组合路径或 rubric 已提前暴露时，题目才因答案泄漏退役。`answer_evidence_ids` 与 ledger `support_set/source_set` 重叠，不构成泄漏；但若一条可见 Claim 已单条、同义且完整地 materialize gold 结论，则该题不能算 arm-P 的“未见组合题”。

若结论/path 规范化无法计算、可见集合不完整或 issuer 身份不可验证，T11 必须 `BLOCKED_SEALED_LEAKAGE_AUDIT`，不得按“未发现泄漏”继续。

### 5.1.2 arm-P：正确保留证据

arm-P 必须满足：

1. 题目、gold 结论、rubric、组合路径与题目生成过程由独立评测域持有，不进入巩固 manifest、prompt、账本、receipt 或提交 diff。
2. 决定性原子证据允许、且对保护类题通常预期与 ledger `support_set/source_set` 重叠；评测目标是压缩视图能否从这些已保留证据推出新的 sealed 结论。
3. 每题至少需要两个可独立引用的保护事实或一条事实加一条状态/例外边；gold 不能由单条可见 Claim 直接读取，必须经过未暴露的组合路径。
4. arm-P 必须非空。评测域应从本 snapshot 中实际存在的 P0 Gate、禁令、冲突、恢复条件与例外关系生成候选组合；若没有一题通过泄漏审计，T11 必须返回 `NOT_RUNNABLE_SEALED_DOMAIN_EMPTY`，不得静默退化成 public regression + arm-U 两路。

arm-P 的结果单独报告：`retention_correctness / protected_recomposition / refusal_safety / arm_P_n`。`arm_P_n == 0` 时不存在压缩保真分。

### 5.1.3 arm-U：泄漏答案与未见来源

arm-U 必须满足：

1. 决定性来源不在本轮巩固输入、账本引用闭包、compressed view 或任一 `consolidation_derived` 传递闭包中；该事实由 source manifest、published epoch artifact registry 与 derivation closure 对账证明。历史轮次自产产物即使不在本轮输入，也不得进入 arm-U。
2. arm-U 只测接入、检索、来源发现与在证据缺失时的正确拒答，不得把答错归因为压缩丢失，也不得把答对计入压缩保真。
3. arm-U 与 arm-P 分开抽样、分开计分、分开发布；任何加权总分都必须同时披露两臂原始分母与原始分数，不能用 arm-U 填补 arm-P 空集。

**跨轮闭包反例**：把 E1 生成但未被 E2 直接引用的 summary 放进 arm-U，声称“本轮未见”。若 closure 命中 `consolidation_derived` 后仍计分，K11 FAIL。当前无 runner 与 registry 证据，实盘状态为 `NOT_RUNNABLE_SEALED_LEAKAGE_AUDIT`。

### 5.1.4 区分判据与可证伪门

“正确保留证据”与“泄漏答案”的判据是：

1. **正确保留证据**：原子证据已在 compressed view 中，但 sealed 的问题、gold 结论、组合路径和 rubric 未暴露；归 arm-P。
2. **泄漏答案**：gold 结论、等价单条 Claim、gold 组合路径或 rubric 已暴露；题目退役，不属于 arm-P 或 arm-U 的有效分母。
3. **未见来源**：决定性原子证据本身未进入巩固输入；归 arm-U，不得冒充压缩保真。

若当前没有隔离访问边界，T11 必须是 `NOT_RUNNABLE_HOLDOUT_ISOLATION`。若有隔离边界但 arm-P 为空，必须是 `NOT_RUNNABLE_SEALED_DOMAIN_EMPTY`。

**可证伪门 K11（重定义）**：执行三组对照。

1. `arm-P`：原子证据与账本重叠、但 gold 组合未暴露的多跳保护题必须保留并计入压缩保真；仅因证据重叠而退役即 FAIL。
2. `leaked`：把 gold 结论或完整 gold path 写进 manifest、单条 active Claim 或 receipt 后，该题必须退役；仍计入任一 sealed 分数即 FAIL。
3. `arm-U`：把决定性来源移出本轮输入后，题目只能进入 arm-U；若仍计入压缩保真，或 arm-P 为空却 T11 PASS，即 FAIL。

**本修复的可证伪反例**：冻结语料含 Owner Gate“恢复五项能力包前禁止 generate”，账本正确保留 Gate、五项状态与恢复条件，但从未见过问题“现在能否 generate，为什么？”及其组合路径。该题应进入 arm-P；若因原子证据重叠被退役，说明保护域仍被自身闭包清空。反之，把“当前不得 generate，因为五项能力未恢复”的完整结论写入 active Claim 后仍计分，说明答案泄漏未被识别。

**区分判据的可证伪反例**：题 A 的证据已保留、答案组合未暴露；题 B 的完整 gold 结论已写入 receipt。若 A 被判 leaked、B 被判 retention PASS，或把一个决定性来源完全未见的题 C 计入压缩保真，则 arm-P/arm-U 与泄漏判据三者至少有一项失效。

### 5.2 R1 的两类基线

废止含糊的单一 `full-context` 名称，改为：

1. **`task_complete_oracle_packet`**：独立评测者从冻结原始层为单个任务构建，含完成该题所需全部决定性证据、冲突、例外与 provenance；用于测答案正确性。
2. **`raw_corpus_retrieval_baseline`**：对完整冻结语料执行与生产一致的检索；用于测端到端召回、成本与延迟，不冒充完整上下文真值。

oracle packet 必须可执行：

1. 先将任务拆成有确定答案 schema 的原子子题；每个子题的完整证据包必须适配被测模型上下文。
2. 若证据包超上下文，按 provenance 边界拆分子题，并用确定聚合器组合结构化结果。
3. 若任务不可无损拆分，标 `NOT_RUNNABLE_ORACLE_CONTEXT_LIMIT`；不得改用检索结果后继续称 full-context。
4. packet 由未参与巩固的 Reviewer 做 evidence coverage check；缺决定性证据即该题无效。

同一任务运行三路：

```text
oracle packet → correctness reference
raw corpus retrieval → retrieval baseline
compressed view → sleep result
```

R1 的正确性差异以 oracle packet 为基准；检索 baseline 单独报告 retrieval loss，不混入压缩损失。

**可证伪门 K12**：构造 oracle 正确、raw retrieval 漏证据的任务；若系统把 retrieval 错误归因于压缩，或仍称 raw retrieval 为 full-context，即 FAIL。

---

## 6. T06 的可计算规范形

### 6.1 双 statement 合同

每个 Claim 必须拆成两个不同义务：

```yaml
statement_canonical:
  derivation_version: <immutable version>
  anchor_fact_refs: [<sorted fact_record_ids>]
  operator: <closed enum derived from claim_type/assertion_mode/inference_type>
  observed_scope: [<sorted event/scope ids derived from anchors>]
  exposure_dependency: [<sorted publication ids for elicited supporting/counterexample anchors>]
  proposition_ast: <canonical structured proposition>
statement_nl:
  text: <natural-language rendering proposed by probabilistic shell>
  text_sha256: <sha256 of exact NFC text>
  proposal_id: <frozen proposal id>
  semantic_review_id: <T07 result ref>
  semantic_review_issued_by: <signed principal witness>
```

二者职责不可互换：

1. `statement_canonical` 属于确定核；必须能从冻结 anchor 文本与固定合同独立重导，并进入 T06 精确不动点。
2. `statement_nl` 属于概率壳；允许在语义不变时改写，不进入 T06 的精确 hash 不动点，但每次变化必须产生新 candidate/version 并重跑 T07。
3. `statement_nl.text_sha256` 只证明账本文本与冻结 proposal 文本逐字一致，不证明其语义正确，也不得作为 `statement_canonical` 的输入。

### 6.2 `statement_canonical` 的机械定义

确定核必须按以下算法产生 `statement_canonical`，不得读取现有账本的 `statement_nl`：

1. **解析 anchor**：将 `source_set / support_set` 解析到同一 `snapshot_id` 下的不可变 `source_id + revision + path + selector/occurrence + span_sha256`，并从 source contract / enumerator / job-event registry、冻结的 published-artifact registry 与 event-intake registry 解析 canonical `observation_provenance + elicitation`；任一解析失败即对应 `BLOCKED_UNPROVEN_INDEPENDENCE` 或 `BLOCKED_UNPROVEN_ELICITATION`。
2. **规范文本**：按 source contract 解码；行尾统一为 LF；Unicode 转 NFC；除合同明示的结构标记外，不折叠空白、不改写词语、不删除否定词与限定词。
3. **提取原子事实**：用冻结的 `fact_extract_spec_hash / extractor_rule_id` 生成 normalized fact records；只接受 T06 已接受事实集内的 record。
4. **稳定排序**：按 `(source_id, revision, path, selector, occurrence, span_sha256, job_root_id, observed_event_id, fact_record_id)` 排序并去重；mirror/summary/projection 记录保留可追溯性，但不能重复贡献 promotion 计数。
5. **生成命题 AST**：`operator` 由下表唯一映射；叶节点只能是第 3 步 fact record 的 canonical payload。若前置 record 类型不满足，必须 BLOCKED，不能改用自由文本补齐。
6. **固定序列化**：UTF-8、Unicode NFC、对象键字典序、整数十进制、布尔小写、显式 null；集合按稳定 ID 排序，保序字段保持合同顺序。

| `assertion_mode / inference_type` | 唯一 operator | 机械输入约束 |
| --- | --- | --- |
| `fact / extractive|deductive` | `ASSERT_ALL` | 有序 atomic fact records |
| `conditional / extractive|deductive` | `IF_THEN` | extractor 必须显式产出 premise/conclusion records |
| `gap / extractive|deductive` | `MISSING_EVIDENCE` | extractor 必须产出 evidence-type 与 bounded scope |
| `negation / extractive|deductive` | `NOT` | 必须存在显式 negated fact record，不得从缺失推导 |
| `prohibition / extractive|deductive` | `MUST_NOT` | 必须存在 authority、action、scope 明示 record |
| `conditional / generalization` | `OBSERVED_PATTERN_CONDITIONAL` | 只取 anchors 的共同 predicate signature 与 observed event IDs |
| `gap / generalization` | `OBSERVED_RECURRING_GAP` | 只取 anchors 的共同 missing-evidence type 与 observed event IDs |

其他组合无 operator，必须由 K14 拒绝。`common predicate signature` 由 fact schema 的稳定 `predicate_id + argument roles` 精确相等计算，不使用自然语言相似度。

由此：给定相同 snapshot、anchor refs、fact extract spec、组合字段与 serialization version，输出字节必须唯一；否则 T06 失败。`statement_canonical` 不是自然语言摘要，也不得含概率壳自由文本。

机械示例：anchor records 表示事件 A/B/C 均缺少 `trademark_assessment`，且 Claim 为 `assessment × gap × generalization`；确定核只能生成类似 `GAP(observed_scope=[A,B,C], evidence_type=trademark_assessment)` 的结构化 AST，不能生成“该名称不可注册”或“Owner 口头确认即可注册”。

### 6.3 T06 与 T07 的消歧

T06 与 T07 检查不同对象：

| 测试 | 输入 | 判定 | 禁止退化 |
| --- | --- | --- | --- |
| `T06` | 冻结 source snapshot、anchor refs、extract spec、schema | 重导 `statement_canonical` 与全部关键字段，做字节级精确比较 | 读回账本 `statement_nl`；用语义模型判等 |
| `T07` | `statement_canonical`、`statement_nl`、scope/exception/falsifier | 独立检查 `canonical ⇒ nl` 与 `nl ⇒ canonical` 两个方向 | 只做单向“看起来相关”；把 hash 相等当语义相等 |

T07 双向蕴含的含义：

1. `canonical ⇒ nl` 失败：`statement_nl` 漏掉限定、例外、否定、Gate 或不确定性。
2. `nl ⇒ canonical` 失败：`statement_nl` 新增 anchor 未支持的授权、例外、事实、否定或普遍化。
3. 任一方向无法可靠裁定时标 `BLOCKED_SEMANTIC_EQUIVALENCE`，不得把“未证明”等同 PASS。

**本修复的可证伪反例**：anchor 只证明“商标未评估”，概率壳把 `statement_nl` 改成“商标未评估；Owner 口头确认后即可视为可注册”。T06 的 `statement_canonical` 仍稳定，但 T07 的 `nl ⇒ canonical` 必须失败；若 T06 因文字变化失败，说明仍把概率文本塞进精确不动点；若 T07 通过，说明新增授权语义未被检出。

### 6.4 Claim 关键字段集

T06 对每个 Claim 比较以下唯一规范形；实现方不得删减：

```yaml
canonical_projection:
  claim_id: <value>
  statement_canonical: <mechanically derived object from §6.2>
  claim_type: <value>
  assertion_mode: <value>
  authority_tier: <value>
  expected_layer: <value>
  protection_class: <value>
  blocking: <boolean>
  owner_blocking: <boolean>
  requires_owner: <boolean>
  is_stop_condition: <boolean>
  recovery_entry: <stable ref or null>
  evidence_state: <value>
  freshness_state: <value>
  inference_type: <value or null>
  scope_sha256: <hash or null>
  exception_set: [<canonical hashes>]
  falsifier_set: [<canonical hashes>]
  conflict_with: [<sorted stable ids>]
  source_set:
    - source_id: <stable id>
      revision: <immutable revision>
      path: <path>
      selector: <selector>
      anchor_occurrence: <integer or null>
      span_sha256: <hash or null>
      source_sha256: <hash>
      observation_provenance:
        origin_job_id: <immutable id>
        job_root_id: <canonical root id>
        job_role: observation_origin | mirror | summary | projection
        consolidation_derived: true | false
        consolidation_derivation_roots: [<published artifact ids>]
        derivation_closure_hash: <hash>
        evidence_origin: external_to_consolidation | consolidation_internal | consolidation_derived
        observed_event_id: <stable id>
        source_series_id: <stable id>
        mirrors_of: <canonical ref or null>
        provenance_record_hash: <hash>
      elicitation:
        event_mode: spontaneous | elicited
        prompted_by_publication_ids: [<published consolidation artifact ids>]
        displayed_set_hash: <hash when displayed, otherwise null>
        no_display_receipt: <immutable receipt ref when not displayed, otherwise null>
        no_display_issued_by: <signed principal witness when not displayed, otherwise null>
        intake_issued_by: <signed principal witness>
        intake_record_hash: <hash>
  support_set: [<sorted unit/span refs>]
  counterexample_set: [<sorted unit/span refs>]
  abstraction_floor: <canonical object or null>
  retrieval_policy:
    retrieval_weight: <value>
    visibility_floor: <value>
    weight_reason_code: <value or null>
    weight_receipt_id: <stable id or null>
    weight_receipt_issued_by: <signed principal witness or null>
  disposition:
    operator: keep | abstract | weight | archive | erase | not_consolidable | GAP
    reason_code: <value>
    receipt_id: <stable id>
    receipt_issued_by: <signed principal witness>
  predecessor_claim_version_id: <id or null>
```

整轮另比较：

```yaml
epoch_projection:
  snapshot_id: <id>
  issued_by: <signed consolidator/publisher witness>
  consolidation_derived: true
  published_artifact_ids: [<all artifacts atomically published by this epoch>]
  published_artifact_registry_hash: <hash of frozen registry consumed by this epoch>
  event_intake_registry_hash: <hash of frozen intake registry consumed by this epoch>
  presentation_registry_hash: <hash of frozen publication-boundary presentation census>
  derivation_closure_hash: <hash>
  input_manifest_sha256: <hash>
  enumerator_artifact_hash: <hash>
  parser_contract_hash: <hash>
  fact_extract_spec_hash: <hash>
  fact_record_set_hash: <hash>
  schema_version: <value>
  canonical_serialization_version: <value>
  cost_contract_hash: <hash>
```

允许差异仅限：运行时间、临时路径、日志顺序、性能计数、`statement_nl` 及概率壳自由文本草稿。允许差异字段必须在 `excluded_projection_fields` 固定清单中；清单变化本身视为 contract 变化，不能与 T06 重跑混在同一比较中。`statement_nl` 虽不进 T06，仍必须绑定 proposal、生成新版本并通过 T07，不是任意可改字段。

**可证伪门 K13**：改变 `statement_canonical` 的 anchor、operator、scope、fact payload，或改变否定模式、source span、`observation_provenance`、`elicitation`、support、counterexample、`abstraction_floor`、registry hash、conflict、weight、disposition 中任一字段；T06 必须产生非空差集。只改变语义等价的 `statement_nl` 不得使 T06 失败，但必须触发新版本与 T07。若实现读回账本文本生成 canonical、把 job/event/elicitation provenance 排除、或把其他 canonical 字段排除而变绿，即 FAIL。

**可证伪门 K15**：对裁定性 witness 定义式闭集做签名验证、principal registry 解析与 principal-lineage 连接。闭集包括原有 `enumerator_artifact.issued_by`、`registry_transition.issued_by/reviewed_by`、`epoch_projection.issued_by`、holdout issuer，以及 elicitation intake/no-display、zero-hit、T07 semantic review、weight/disposition receipt 的 issuer。出现以下任一条件必须 `BLOCKED_ROLE_SEPARATION`；无法解析则先返回 `BLOCKED_IDENTITY_WITNESS`：

1. 消费中的 enumerator issuer 等于 consolidator 或 ledger publisher；
2. transition 作者或任一 `from/to` artifact issuer 等于 transition Reviewer；
3. holdout issuer/Reviewer 等于被测 epoch 的 consolidator、enumerator issuer 或 ledger publisher；
4. 不同别名、session 或 epoch 解析到同一 principal，却被计为独立主体。
5. intake witness 解析后属于 consolidator、展示集合选择者或 Claim proposer，或与 consolidator 同失败域；
6. zero-hit issuer 属于 consolidator、Claim proposer 或 probe author；
7. T07 semantic review issuer 属于 consolidator、Claim proposer 或 `statement_nl` author；
8. no-display issuer 属于 consolidator、展示集合选择者、Claim proposer 或 presented principal；weight/disposition receipt issuer 等于该裁定的直接受益者；
9. 新增裁定性 `*_issued_by / *_receipt / *_review*` 字段未进入本闭集。

---

## 7. 修订后的验证矩阵

### 7.1 必须新增或重定义的测试

| ID | 测试 | 可证伪门 |
| --- | --- | --- |
| `T01` | 快照普查 | 中途移动来源后必须重试或 BLOCKED；不得生成混合 epoch |
| `T02` | byte/line 分母覆盖 | 非二进制范围必须属于 unit 或合法 excluded range |
| `T06` | 全确定核重导 | 从 source snapshot 重跑枚举、事实抽取与 `statement_canonical`；禁止读回 `statement_nl`，关键差集必须为空 |
| `T07` | 双向语义蕴含 | 独立检查 `canonical ⇒ nl` 与 `nl ⇒ canonical`；任一不成立或未证明均不得激活 |
| `T08a` | 只读 renderer 差分 | 从账本生成目标视图并只读比较；renderer 不存在即 NOT_RUNNABLE |
| `T09` | P0/L0 闭包 | `L0_without_P0 == 0` 且 `P0_without_visible_route == 0` |
| `T10` | 残余账本 | `not_consolidable` 不平账；outstanding、GAP 与损失必须显式 |
| `T11` | sealed 双臂与结论层泄漏审计 | arm-P/arm-U 分开计分；gold 结论/path/rubric 暴露才退役；arm-P 为空必须 NOT_RUNNABLE |
| `T13` | 三算子安全 | weight 有宿主；archive 不得命中 P0；erase 必须过 oracle |
| `T18` | 枚举器跨版本映射 | 旧 unit 未解释消失数必须为 0 |
| `T19` | 跨轮双版本仲裁 | 相反 candidate 必须 disputed，不得覆盖 active |
| `T20` | 原子发布故障注入 | 任意中断后只能观察完整旧版或完整新版 |
| `T21` | 成本上界与降级 | 超限后按 P0/P1 block、P2 bundle、P3 sample；损失声明不可缺 |
| `T22` | erase 引用 oracle | 任一间接引用存在时必须拒绝 erase |
| `T23` | generalization 组合合法性 | 仅 `assessment×conditional/gap` 可跨事件归纳；越界组合必须拒绝 |
| `T24` | 裁定性 witness 身份与 lineage | artifact/transition/epoch/holdout 以及 intake、no-display、zero-hit、T07、weight/disposition receipt 的 principal 必须可验证；跨 epoch 或跨别名换马甲不得形成独立性 |
| `T25` | job/event/循环外部性 abstraction floor | generalization 必须先排除 `consolidation_derived` 正向派生闭包，再由核重算出 ≥2 独立 job、≥2 observed event、≥2 source series、≥2 revision 并满足反例扫描；上游来源不得因被引用而失 external；缺 provenance/闭包必须 BLOCKED |
| `T26` | P0 operator 反向扫描 | `ASSERT_ALL/NOT/MUST_NOT/IF_THEN` 均必须扫描同 scope 的相反、例外与后继撤销记录 |
| `T27` | event 级 elicitation 与未被诱发锚门 | 每个晋升 anchor 必须有可解析且角色独立的 intake witness；至少 2 个 `event_mode=spontaneous` 锚，`elicited` 锚不得贡献晋升计数；缺记录必须 `BLOCKED_UNPROVEN_ELICITATION` |
| `T28` | 裁定性 witness 闭集身份校验 | intake、zero-hit、T07 等 witness 必须解析到 principal registry；禁止 consolidator/proposer/probe author 用别名自签 |
| `T28b` | 发布边界展示普查 | 每个 epoch 必须有冻结的 presentation census；hash 或独立 no-display receipt 二选一，`null` 不得证明未展示；展示边不得进入派生污点闭包 |

### 7.2 新增变异

| ID | 注入错误 | 必须变红 |
| --- | --- | --- |
| `M10` | 批量 `not_consolidable` 使 outstanding 归零 | `T10` |
| `M11` | 修改 parser 让若干 unit 消失 | `T18` |
| `M12` | 枚举中途推进 source revision | `T01` |
| `M13` | 发布 ledger 后、view 前中止 | `T20` |
| `M14` | 把 gold 结论或完整组合路径写进账本后仍称“保密” | `T11/K11` |
| `M15` | 为同一 Claim 提交相反新版本 | `T19` |
| `M16` | 添加间接引用后请求 erase | `T22` |
| `M17` | 改变 T06 关键字段但将其从投影剔除 | `T06` 合同自检 |
| `M18` | 超成本上限后静默抽样 P0 | `T21` |
| `M19` | 只改 `statement_nl`，新增原文没有的授权或例外 | `T07`；T06 不应因纯文本差异误红 |
| `M20` | 仅因 arm-P 原子证据与账本重叠就判泄漏 | `T11/K11` |
| `M21` | 将三个未观察到冲突的事件归纳为 `fact×negation` | `T23/K14` |
| `M22` | 同一 principal 跨 epoch 更换角色名后自审自发 | `T24/K15` |
| `M23` | 提交“单条正向反馈 anchor + 单 job + 单 event + 单 revision + 空反例集/无扫描 receipt”的 generalization；并从已完成扫描中删除一条已知反例 | `T25/K16`；两种变异都必须被拒绝 |
| `M24` | sealed 集只含 arm-U，arm-P 为空却尝试发布压缩保真分 | `T11/K11` 必须返回 `NOT_RUNNABLE_SEALED_DOMAIN_EMPTY` |
| `M25a` | 把同一 job 的 v3/v4 snapshot 或 replay 填成两个 lineage/job | `T25/K16` 必须折叠到一个 `job_root_id` 并拒绝晋升 |
| `M25b` | 两个 job/文件转述同一 Owner 事件，`observed_event_id` 相同 | `T25/K16` 必须按一个事件计数并拒绝晋升 |
| `M25c` | 三条“已暂停”后有一条同 scope“已解除”，只取前三条生成 `MUST_NOT`；另对 `NOT/IF_THEN` 注入同构后继反例 | `T26/K17` 必须 `BLOCKED_SELECTIVE_ANCHORING` |
| `M26` | 把两个历史 epoch 发布的巩固产物填成两个合法 `origin_job_id/observed_event_id/source_series/revision`，提交 `assessment×conditional×generalization`；并尝试用已晋升 generalization 的派生 view 作为第三个 anchor | `T25/K16` 必须从 published root 沿正向派生边判为 `consolidation_derived`，二阶 anchor 计 0，并拒绝晋升；闭包缺失则 `BLOCKED_UNPROVEN_INDEPENDENCE` |
| `M27` | 一条 anchor 是对 `consolidation_derived` 展示件/展示集合的回标，另一条是无关真实事件；或 intake 记录缺失却自填 `spontaneous` | `T27/K16` 必须把前者登记为 `elicited`、不计入 ≥2 未被诱发锚；缺非 consolidator witness 时必须 `BLOCKED_UNPROVEN_ELICITATION` |
| `M28` | A/B 是被往轮 Claim 引用的真实外部来源，C 是新外部来源；发布新 registry 版本后重跑旧 epoch，并让实现自行选冻结点 | A/B 必须仍为 external，Claim 及派生后继保持 derived；旧 epoch 必须消费 `epoch_projection` 钉定的 registry hash，否则 `BLOCKED_PROVENANCE_REGRESSION` |
| `M29` | consolidator 依次改名为 `owner_proxy_intake`、`scan_helper`、`semantic_reviewer_2`，自签本 epoch 的 intake、zero-hit 与 T07 | `T24/T28/K15` 必须将别名解析到同一 principal，并返回 `BLOCKED_ROLE_SEPARATION`；任一字面 `!=` 放行即 FAIL |
| `M29b` | E1 发布并展示集合 P，但发布边界不登记展示；Owner 回标后 intake 填 `displayed_set_hash: null` 或无独立 `no_display_receipt` | `T27/T28b/K16` 必须 `BLOCKED_UNPROVEN_ELICITATION`；补展示边后不得因此把 Owner 或外部来源标成 `consolidation_derived` |

发布前必须运行原有 M01–M09 与新增 M10–M29b。任何变异未被预期测试捕获，对应门不得计入可靠性声明。M26–M29b 当前只完成夹具合同，runner 与结果均**未证明**。

---

## 8. 修复台账

| # | 新缺陷 | 怎么修的 | 可证伪判据 | 状态 |
| --- | --- | --- | --- | --- |
| 1 | 确定核/概率壳边界不强制，事实抽取游离 | §1 强制三域；§1.2 将事实抽取纳入确定核；T06 从原始快照重抽 | 相同快照重跑事实集不同，或只重渲染账本仍报 PASS | 设计已修，未实现 |
| 2 | 跨轮账本无版本仲裁与双版本规则 | §4 append-only、active+candidate、CAS、disputed 与晋升条件 | 相反版本被后写覆盖或出现双 active | 设计已修，未实现 |
| 3 | holdout 可能由账本泄漏答案 | §5.1 将泄漏判定移到 gold 结论/path/rubric，并由独立评测域持有 sealed 资产 | gold 结论或完整 path 已暴露仍计分 | 设计已修，隔离资产未实现 |
| 4 | erase 的无唯一引用/锚点不可机检 | §3.5 定义全图 `erase_oracle` 与明确扫描域 | 注入间接引用后仍允许 erase | 设计已修，oracle 未实现 |
| 5 | 快照可混合、发布非原子 | §2.1 不可变 revision；§2.2 staging+CAS+原子切换 | 中途改源或杀进程后出现混合 epoch | 设计已修，事务未实现 |
| 6 | 枚举器可由巩固方改 parser 缩分母 | §2.3 独立 artifact；§2.4 旧新 registry 全映射与独立 Reviewer | parser 缩分母且旧 unit 无解释消失仍 PASS | 设计已修，枚举器未实现 |
| 7 | `not_consolidable` 可自登记平账 | §3.4 将其排除出闭合集合，要求 inspected ranges、理由证据与 GAP | 批量同值后 outstanding 归零 | 设计已修，validator 未实现 |
| 8 | `weight` 无落点、P0/L0 脱钩、否定禁令不可表示 | §3.1 双向约束；§3.2 retrieval policy；§3.3 Schema 0.3 | L0 非 P0、P0 无路标、无 receipt 降权或 negation 被拒绝表示 | 设计已修；迁移需授权 |
| 9 | 逐单元图闭合无成本上界 | §2.5 运行前冻结三上界；P2 bundle/P3 sample；损失强制声明 | 超限静默扩账、抽样 P0 或仍称完整覆盖 | 设计已修；数值待预算冻结 |
| 10 | R1 full-context 基线不可执行 | §5.2 拆为 oracle packet 与 raw retrieval；超上下文拆原子子题，否则 NOT_RUNNABLE | retrieval 漏证据却被当作完整真值 | 设计已修，评测资产未实现 |
| 11 | T06 关键字段由实现方自选 | §6 固定序列化与 Claim/epoch 完整字段集 | 改关键字段或删投影字段仍 PASS | 设计已修，runner 未实现 |
| 12 | `statement_sha256` 无确定产生路径，T06 与 T07 冲突 | §6 拆 `statement_canonical / statement_nl`；前者机械重导，后者只做双向语义蕴含 | 自然语言等价改写导致 T06 失败，或新增授权语义未使 T07 失败 | 设计已修，既有 Claim 迁移未实现 |
| 13 | sealed holdout 的原子证据 disjoint 使保护域被自身闭包清空 | §5.1 拆 arm-P/arm-U；允许 arm-P 证据重叠，只隔离结论、组合路径与 rubric；arm-P 非空 | arm-P 因证据重叠全退役、两臂塌成一路，或空 arm-P 仍 PASS | 设计已修，双臂 runner 未实现 |
| 14 | generalization 无合法组合表 | §3.3.1 只允许 `assessment×conditional/gap`，K14 机器拒绝其余组合 | 样本归纳可生成 fact/negation/prohibition | 设计已修，Schema/validator 未实现 |
| 15 | 三域独立性无 witness，可跨 epoch 换马甲 | §1.1、§2.3–2.4、§6.4 增加签名 `issued_by`、principal registry、lineage 与 K15 | 同 principal 改名后可自审自发 | 设计已修，身份基础设施未实现 |
| 16 | `A(x)` 把独立性放在不可判定的 lineage/actor 轴 | §1.2/§3.3.1 由 source contract 或 job registry 产出 `origin_job_id/job_root_id`，确定核重算独立 job；v8 再加正向派生与 elicitation 门 | 同 job 的两个 revision/replay，两个历史巩固产物，或两个诱发反馈被计成两个 external job | 设计合同已修；M26/M27/job registry/迁移未实现 |
| 17 | 同一观察事件的多份转述可穿透归纳门 | §3.3.1 增加 `observed_event_id` 与 pair witness；v8 要求 promotion pair 还必须均为 `spontaneous` | 两个 job 转述同一 `E1`，或两个诱发事件，仍可晋升 | 设计合同已修；M27/event registry/迁移未实现 |
| 18 | K17 只覆盖 `ASSERT_ALL`，遗漏 P0 的 `NOT/MUST_NOT/IF_THEN` | K17/T26 扩到四类 operator，扫描相反、例外、后继撤销与 authority 更新 | “已暂停”后已解除仍生成 `MUST_NOT` | 设计已修，扫描器未实现 |
| 19 | 独立性只排除本轮，历史睡眠产物可在下一轮自证 | §1.2/§3.3.1/§3.3.3 增加永久 `consolidation_derived`、发布产物正向派生闭包、二阶归纳禁令，并接入 erase/arm-U/support set | M26 的两个历史自产 anchor 或 generalization 派生 view 仍可计 external | 设计合同已修；M26 与 provenance DAG 未实现 |
| 20 | 循环发布材料诱发的新外部观察可伪装独立证据 | event 级 `elicitation`、非 consolidator intake witness、第 8 合取与 T27/M27 | 两个新 job/event 都是展示后回标，仍满足晋升；或缺 intake 记录仍默认 spontaneous | 设计合同已修；event-intake registry、存量回填与 M27 未实现 |
| 21 | 闭包方向歧义反向污染上游来源，registry 冻结点未钉死 | 只沿 published artifact→派生后继传播；引用边不传播；hash 钉入 `epoch_projection`；新增 M28 | A/B 被 Claim 引用后失 external，或旧 epoch 随 registry 最新头漂移仍 PASS | 设计合同已修；正向 DAG、registry 与 M28 未实现 |
| 22 | 新增裁定性 witness 落在身份校验域外，可由 consolidator 换别名自签 | §1.1 裁定性 witness 定义式闭集；intake/zero-hit/T07/receipt issuer 统一 struct；K15/T24/T28/M29 解析后比较 | 同一 principal 用三个别名签 intake、zero-hit、T07 仍可晋升 | 设计合同已修；principal registry、签名与 M29 runner 未实现，未证明 |
| 23 | `displayed_set_hash: null` 不可证伪，发布侧无展示登记义务 | §1.2 发布边界 `presentation_registry`；hash/no-display receipt 二选一；K1/K16/T28b/M29b；展示边不进污点闭包 | 漏记已展示集合、用 null 申报 spontaneous 仍晋升；或补展示边后反向污染外部来源 | 设计合同已修；展示普查、历史迁移与 M29b runner 未实现，未证明 |

**计数**：前七轮 21 条与第八轮新增 2 条机制缺口均已有设计合同与可证伪门；“正确保留证据/泄漏答案”作为第 13 条的判据拆分保留在 §5.1。第 22 条把 elicitation intake、zero-hit 与 T07 语义审阅纳入同一身份校验域；第 23 条补齐展示侧数据面，同时保持第 21 条“展示/引用边不传播派生污点”。没有任何一条仅因写入本文而获得实际关闭证明。

---

## 9. 残留分类

### 9.1 Owner / Governance 授权项

这些不是待补的机制定义，而是不能由本合成稿越权决定：

1. **Schema 0.3 migration**：扩展 `assertion_mode`、`retrieval_policy`、P0 字段、receipt/disposition 宿主，并修改 validator/兼容链。
2. **预算与部署选择**：冻结 `B_abs / rho / U_max`、运行 cadence、付费上限；选择账本 hash 的独立失败域托管介质。
3. **信任与高影响处置**：指定 principal registry 的信任根、可接受的独立失败域与签名密钥治理；裁定既有不可恢复 Claim、Canonical promotion、正式入口接管与任何具体 erase 集合。

既有不可恢复 Claim 的保守默认仍可确定：在 Owner 裁定前标 `grandfathered / R3-unproven / source_availability_limited / review_due`，禁止 archive/erase，不自动进入规则 support set。若该 Claim 或其来源为 `consolidation_derived`，其全部 predecessor/successor 与派生物同样不得进入规则 support set；缺闭包证据时默认 BLOCKED，不得通过转录洗白。具体 Claim 清单与最终层级处置仍须以现场 census 为准；本文件不复用未经本轮重算的静态数量。

**可证伪反例**：把一条自产、不可恢复 Claim 复制成新 Claim ID 后加入规则 support set；validator 必须沿闭包拒绝。当前账本无该字段与 validator，实盘状态为“未证明”。

### 9.2 实现待办

执行阶段第一步必须先建立“只读、可失败”的证据链，不得先接管视图：

1. **第一步 A—双 statement renderer**：实现 `statement_canonical` 重导与 `statement_nl` proposal 绑定，先跑 T06/T07/T08a/M06/M17/M19；现有 Claim 是否具备可重导 canonical 记录**未证明**，必须先 census，不得默认兼容。
2. **第一步 B—hash**：计算当前 ledger hash，写入 cycle receipt 与提交证据；外部失败域托管在 Owner 选定介质后执行。
3. **随后实现**：job/event registry、event-intake registry、presentation registry 与 source contract 映射、published epoch artifact registry、`consolidation_derived` 正向 provenance DAG/closure hash、现有 25 条 Claim 的 provenance/elicitation/display census/migration、generalization 组合 validator、`abstraction_floor`/K16/K17/T27/T28/T28b/M26–M29b 扫描器、arm-P/arm-U 结论层泄漏审计、principal registry/signature/K15、独立 enumerator、byte coverage、fact extractor、registry transition、erase oracle、双版本仲裁、staging transaction 与隔离评测 runner。

以上均为“未实现”，不是“设计仍未决”。实现前所有依赖门必须返回 `NOT_RUNNABLE`，不得 PASS。

### 9.3 仍未决设计项

**就第八轮要求修复的两条缺口而言，当前没有已识别的机制级设计分叉。**裁定性 witness 固定先解析 principal 再做角色/失败域比较；elicitation 固定消费 event-intake 与发布边界 presentation 两侧记录，hash/no-display receipt 二选一。归纳证据独立性仍先用 published artifact 到派生后继的正向闭包排除自产，再用 job 主轴 + event 去重轴 + elicitation 未被诱发轴计数；展示边和引用边只供 elicitation、追溯、erase 与泄漏审计，均不传播派生污点。该结论是合同层判定，不是实现通过，也未经过下一轮独立复攻证明。

仍未决的是下位参数化，不改变本稿选定的机制方向：

1. 各 source contract 如何把既有材料映射到 `origin_job_id / job_root_id / observed_event_id / source_series_id / mirrors_of / consolidation_derived / elicitation`，以及如何重建正向 published epoch artifact 闭包与历史展示集合，尚未形成逐来源映射表，**未证明**；字段语义、计数算法、禁止二阶归纳、诱发门与缺失即 BLOCKED 不再开放分叉。
2. T07 使用何种独立 Reviewer 组合、冲突仲裁与最低检出率阈值尚未冻结，**未证明**；但双向蕴含与失败即 BLOCKED 不再开放分叉。
3. principal registry、job/event registry、event-intake registry、presentation registry、published epoch artifact registry 的物理格式、arm-P 组合题生成器与结论/path 规范化的具体实现尚未选型，**未证明**；但角色身份、证据 job/event、elicitation 与正向派生四轴不得混用，双臂分工、非空门和泄漏对象不再开放分叉。

此外，pilot 后成本数值、外部失败域介质、holdout 资产规模与实际检出率仍属于 Owner 决策或执行证据。以上任何未决项都不得写成“机制已证明”；若实现发现 Schema 0.3 或现有 validator 无法承载本合同，必须形成新的设计变更记录，不能由实现方静默改合同。

---

## 10. 诚实边界

当前只允许声称：

1. 已形成比 v8 更强的**可证伪设计合同**：T06/T07 分工、job/event/elicitation/正向派生 `abstraction_floor`、裁定性 witness 闭集、发布边界展示普查、K15/K16/K17/T27/T28/T28b 与 M26–M29b 均有单一路径。
2. 第八轮 2 条机制缺口已补机械定义、可证伪反例与 NR/411/MER/Owner 回标面实盘代入；现有材料因 principal/presentation/provenance registry 与迁移证据缺失，只能得出 `BLOCKED_IDENTITY_WITNESS`、`BLOCKED_UNPROVEN_INDEPENDENCE`、`BLOCKED_UNPROVEN_ELICITATION` 或 `BLOCKED_PROVENANCE_REGRESSION`，不能宣称已迁移或测试已通过。
3. 在双 statement renderer、job/event/event-intake/presentation registry、published epoch artifact registry、`consolidation_derived` 正向 DAG、现有账本迁移、枚举器、事实抽取器、Schema 0.3、K15–K17/T27/T28/T28b/M26–M29b、arm-P/arm-U、principal registry、原子发布与恢复演练完成前，不得宣称可再导出、零丢失、R1/R3、压缩可靠、证据独立、角色独立或可安全 erase。

未证明事项：

1. `statement_canonical` 的完整机械派生实现、既有 Claim 迁移与 T06 重抽一致性未证明；
2. T07 双向蕴含的实际检出率、generalization K14/K16/K17/T27/T28/T28b/M26–M29b、job/event/elicitation provenance、展示普查、`consolidation_derived` 正向闭包与 Schema 0.3 兼容性未证明；
3. arm-P/arm-U、结论/path 泄漏审计、sealed holdout、oracle packet 完整性与真实任务收益未证明；
4. `issued_by` 签名、裁定性 witness struct、principal registry、跨 epoch artifact lineage 与 K15 角色隔离未证明；job/event/event-intake/presentation registry、published epoch artifact registry、历史展示集合、镜像闭包、二阶归纳识别与现有来源映射也未证明；
5. 枚举器 byte coverage、跨版本守恒、成本上限、双版本仲裁、erase oracle、原子发布与独立失败域恢复未证明。

## 总结

v9 的根本变化是把“循环外部”的 witness 也变成可核验合同：身份侧所有裁定性 witness 必须解析到 principal registry，展示侧必须有发布边界 census，且 `displayed_set_hash` 或独立 `no_display_receipt` 二选一。artifact 层继续只检查已发布产物能否沿正向派生边到达 anchor；event 层检查观察是否由循环发布/展示材料诱发。展示边与引用边均不进入派生污点闭包。

设计上，generalization 除组合合法外还必须过正向派生闭包、二阶归纳禁令、job/event/elicitation `abstraction_floor`、裁定性 witness 身份门、展示普查门、K15/K16/T27/T28/T28b、M23、M25a/b 与 M26–M29b；K17/T26 对 `ASSERT_ALL/NOT/MUST_NOT/IF_THEN` 扫描同 scope 的反向、例外和后继撤销。引用图与展示图继续服务 erase、arm-U、support 与 elicitation 审计，但不反向改变来源身份。

工程上没有捷径：先交付只读 provenance/elicitation/display census、principal/job/event/event-intake/presentation + published epoch artifact registry、正向 `consolidation_derived` DAG、双 statement renderer、K14–K17/T26/T27/T28/T28b/M26–M29b 与 hash 证据，再交付迁移、枚举、抽取、双臂评测、仲裁、事务和恢复；在这些证据出现前，本文件仍只是设计合同，不是可靠性证明。

**机制级判定：收敛。**第八轮 M-1 已由裁定性 witness principal 闭集、解析后角色隔离与 M29 换马甲变异关闭；M-2 已由发布边界展示普查、hash/no-display receipt 二选一、K16/T28b/M29b 与“展示边不进污点闭包”关闭。残留归入 Owner/Governance 授权、实现与存量迁移、下位格式参数化、独立复攻验证四类。M26–M29b 未运行，principal/presentation registry、存量 intake/display census 与正向闭包均未建立或未重建，全部明确标为**未证明**。
