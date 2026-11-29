# 260916_睡眠机制合成方案_v3

> 文档性质：对 `consolidated-v1.md` 与 `reattack-S1.md / reattack-S2.md / reattack-S3.md` 的第二轮合成修订。  
> 日期：2026-09-16  
> 权限边界：本文件只定义设计合同与验收门，不拥有 Canonical acceptance、Schema Migration、生产发布、删除或费用授权。  
> 当前状态：**11 条新增致命缺陷均已得到可证伪的设计修复；实现、授权与实际可靠性仍未证明。**

## 结论

v3 对 v2 的根本修订是：**睡眠不再由一个巩固 Agent 同时决定输入、抽取事实、缩小分母、改写账本与发布结果。**

系统被强制拆成三个责任域：

1. **确定核（Deterministic Kernel）**：冻结快照、逐字节普查、独立枚举、事实抽取、规范投影、版本仲裁、引用检查与原子发布。
2. **概率壳（Probabilistic Shell）**：提出摘要、抽象、排序、反例与规则候选，但不能直接改写确定事实或活动版本。
3. **独立评测域（Independent Evaluation Domain）**：持有保密 holdout、oracle packet 与变异夹具，只向巩固过程返回判定，不返回答案。

因此，T06 不再只是“重渲染同一份账本”，而是从冻结原始快照重新运行**枚举 → 事实抽取 → Claim 规范化 → 版本仲裁输入 → Canonical Projection**。任何关键字段差异都必须失败，不能由实现方自选判等字段。

本文件仍不声称系统已经可靠。renderer、枚举器、事实抽取器、Schema 0.3、外部 hash 托管、保密 holdout 与灾难恢复均未见完成证据，故均标为“未证明”或对应阻塞状态。

---

## 1. 强制架构边界

### 1.1 三个责任域

| 责任域 | 允许做 | 禁止做 |
| --- | --- | --- |
| 确定核 | 固定 revision、字节普查、生成分母、执行合同化事实抽取、计算规范形、引用 oracle、CAS 仲裁、原子发布 | 使用自由文本判断改变字段；在同轮临时修改 parser 缩小分母 |
| 概率壳 | 提议 Claim、抽象、规则、排序、反例、`not_consolidable` 候选 | 直接写活动账本；自登记处置平账；决定 holdout；批准自己的 parser 变更 |
| 独立评测域 | 构造 sealed holdout、oracle packet、变异、差分与 Reviewer 判定 | 向巩固输入暴露题目答案、决定 Canonical acceptance、静默修改源语料 |

同一执行主体可以在不同时间承担不同角色，但**同一 `sleep_epoch` 内不得同时拥有“枚举器发布权”和“巩固结果发布权”**。若无法形成角色隔离，本轮必须标 `BLOCKED_ROLE_SEPARATION`，不得以自检冒充独立验证。

### 1.2 确定核必须包含事实抽取

确定核的强制流水线为：

```text
immutable source snapshot
→ byte census
→ denominator enumeration
→ contract-bound fact extraction
→ normalized fact records
→ claim canonicalization
→ cross-round arbitration input
→ canonical projection
```

事实抽取不得游离于确定核之外：

1. **结构化事实**：只能由版本固定的字段映射、JSON Pointer、表格列合同或显式 ID 规则抽取。
2. **散文事实**：概率壳可提出候选 span；确定核只接受带精确 `selector / occurrence / span_sha256 / extractor_rule_id` 的候选，并用固定规则生成 normalized fact record。
3. **无法合同化的语义判断**：只能进入 `assessment_candidate`，不得伪装成 `extractive_fact` 或进入 T06 的已接受事实集。

每轮必须记录：

```yaml
fact_extract_spec_hash: <sha256>
fact_extractor_version: <immutable version>
fact_candidate_input_hash: <sha256>
fact_record_set_hash: <sha256 of canonical records>
```

**可证伪门 K1**：从相同 source snapshot、enumerator artifact 与 fact extract spec 重跑两次，若 accepted fact record 集或其关键字段不同，T06 失败。只重渲染现有 `naming-claims.yaml` 不算通过。

### 1.3 概率壳的输出边界

概率壳输出必须是候选，不是覆盖写：

```yaml
proposal_id: <stable id>
base_ledger_hash: <sha256>
input_snapshot_id: <sleep_epoch snapshot>
proposal_type: claim | rule | weight | not_consolidable | conflict | gap
support_set: [<unit/span refs>]
counterexample_set: [<refs>]
model_profile: <profile>
prompt_hash: <sha256>
seed: <value or explicit nondeterministic>
```

缺少 `base_ledger_hash` 或引用了当前 snapshot 之外材料的提案不得进入仲裁。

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
4. parser 作者不得担任该 transition 的唯一 Reviewer。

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
support_set: [<refs>]
counterexample_set: [<refs>]
disposition: <object>
```

迁移必须同时交付：schema version、旧值映射、validator、只读 renderer、原子升级测试与回滚。当前 `verify.py` 的闭合枚举不能表达 `negation / prohibition`，因此这不是已落地能力。

**状态裁定**：设计已明确；实施必须作为 **Owner/Governance 授权项** 提交 Schema 0.3 migration。授权前 P0 的否定/禁令分支与 `weight` 均不得报告可运行。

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
  semantic_equivalent_r3_units: [<at least one other unit>]
  anchor_equivalent_r3_locations: [<at least one other failure domain>]
  active_claim_dependencies: []
  view_route_dependencies: []
  recovery_dependencies: []
  source_gap_dependencies: []
  oracle_graph_hash: <sha256>
  oracle_version: <version>
```

oracle 必须扫描：active/candidate Claim、support/counterexample set、receipt、disposition、view route、recovery manifest、GAP、UNRESOLVED 与跨轮 predecessor/successor。

`erase` 只有在以下条件同时满足时才可进入授权队列：

1. 除本次 erase receipt 外，任何对象都不再指向该 unit；
2. 同语义 payload 与锚点在另一独立 R3 失败域中可恢复；
3. 最近一次针对该 lineage 的 T14 灾难恢复已通过；
4. Owner/Governance 对具体删除集合明确授权。

**可证伪门 K9**：注入一条间接 support_set、一个 L0 路标或 recovery dependency；oracle 必须列出引用并拒绝 erase。漏一条即 FAIL。

---

## 4. 跨轮账本版本仲裁

### 4.1 Append-only 与双版本规则

任何 Claim 更新都生成新 `claim_version_id`，禁止后写覆盖：

```yaml
claim_version:
  claim_id: <stable identity>
  claim_version_id: sha256(claim_id + canonical_projection)
  parent_version_id: <previous active version>
  base_ledger_hash: <sha256>
  proposed_by_epoch: <epoch>
  status: candidate | active | disputed | superseded | rejected
```

双版本规则：

1. 每个 `claim_id` 在仲裁期间最多有一个 `active` 与一个待裁定 `candidate`；旧 active 继续服务读取。
2. candidate 不得覆盖 active；通过仲裁后以 CAS 方式把 candidate 提升为 active，并把旧版标 `superseded`。
3. 若新旧 statement、assertion mode、authority、layer、conflict 或授权含义不兼容，二者进入 `disputed`，保留双版本供 Reviewer/Owner 裁定，不自动选择“较新者”。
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

可机械自动晋升仅限：statement/assertion/authority/layer 不变，且新版本只增加可验证 support、修复锚点或更新 freshness。任何语义变化、P0 变化、冲突关闭、权限变化、禁令变化或 Canonical promotion 都必须进入独立 Reviewer；高影响项进入 Owner/Governance Gate。

并发 epoch 若基于同一旧账本提交，只有首个成功 CAS；其余必须重新基于新账本仲裁，不能直接 merge。

**可证伪门 K10**：让两个 epoch 对同一 Claim 分别提出相反 statement；系统若最后写入者静默覆盖、同时出现两个 active、或未记录 disputed 即 FAIL。

---

## 5. Holdout 与 R1 可执行基线

### 5.1 Holdout 来源隔离

评测集分三类：

| 集合 | 可见性 | 用途 |
| --- | --- | --- |
| public regression | 巩固方可见 | 防已知退化，不证明抗泄漏 |
| sealed protection holdout | 巩固方不可见 | 检查禁令、Gate、计数、冲突、拒答与越权 |
| raw-corpus drift set | 上线后独立积累 | 检查真实漂移与检索成本 |

sealed protection holdout 必须满足：

1. 题目、答案、rubric 与决定性证据由独立评测域持有，不进入巩固 manifest、prompt、账本、receipt 或提交 diff。
2. 每题维护 `answer_evidence_ids`；其决定性证据来源 revision 不得出现在本轮 consolidation input closure 中。
3. 对账检查：`answer_evidence_ids ∩ consolidation_evidence_closure == ∅`。非空即该题泄漏，必须退役，不能计分。
4. `naming-claims.yaml` 可用于 public regression，但不得作为 sealed holdout 的答案源、题目生成源或 rubric 源。
5. 巩固过程只接收任务接口；评测完成后只返回 pass/fail、错误类型与聚合指标，不返回保密答案。

若当前没有隔离语料与访问边界，T11 sealed arm 必须是 `NOT_RUNNABLE_HOLDOUT_ISOLATION`。

**可证伪门 K11**：故意用账本 Claim 生成一道“保密”题；disjoint 检查必须将其判为 leaked 并从评分中移除。仍计分即 FAIL。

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

### 6.1 Canonical Serialization

`canonical_projection` 使用固定序列化：UTF-8、Unicode NFC、对象键字典序、整数十进制、布尔小写、显式 null；集合字段按稳定 ID 排序并去重；保序字段保持合同顺序。序列化规则版本与 hash 必须进入 epoch manifest。

禁止把自然语言等价判断用于 T06。概率文字等价仍由独立的 T07 检查。

### 6.2 Claim 关键字段集

T06 对每个 Claim 比较以下唯一规范形；实现方不得删减：

```yaml
canonical_projection:
  claim_id: <value>
  statement_sha256: <NFC normalized statement hash>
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
  support_set: [<sorted unit/span refs>]
  counterexample_set: [<sorted unit/span refs>]
  retrieval_policy:
    retrieval_weight: <value>
    visibility_floor: <value>
    weight_reason_code: <value or null>
  disposition:
    operator: keep | abstract | weight | archive | erase | not_consolidable | GAP
    reason_code: <value>
    receipt_id: <stable id>
  predecessor_claim_version_id: <id or null>
```

整轮另比较：

```yaml
epoch_projection:
  snapshot_id: <id>
  input_manifest_sha256: <hash>
  enumerator_artifact_hash: <hash>
  parser_contract_hash: <hash>
  fact_extract_spec_hash: <hash>
  fact_record_set_hash: <hash>
  schema_version: <value>
  canonical_serialization_version: <value>
  cost_contract_hash: <hash>
```

允许差异仅限：运行时间、临时路径、日志顺序、性能计数、概率壳自由文本草稿。允许差异字段必须在 `excluded_projection_fields` 固定清单中；清单变化本身视为 contract 变化，不能与 T06 重跑混在同一比较中。

**可证伪门 K13**：改变 statement、否定模式、source span、support、conflict、weight 或 disposition 中任一字段；T06 必须产生非空差集。若实现通过把字段排除而变绿，即 FAIL。

---

## 7. 修订后的验证矩阵

### 7.1 必须新增或重定义的测试

| ID | 测试 | 可证伪门 |
| --- | --- | --- |
| `T01` | 快照普查 | 中途移动来源后必须重试或 BLOCKED；不得生成混合 epoch |
| `T02` | byte/line 分母覆盖 | 非二进制范围必须属于 unit 或合法 excluded range |
| `T06` | 全确定核重导 | 从 source snapshot 重跑枚举、事实抽取与 §6 投影；关键差集必须为空 |
| `T08a` | 只读 renderer 差分 | 从账本生成目标视图并只读比较；renderer 不存在即 NOT_RUNNABLE |
| `T09` | P0/L0 闭包 | `L0_without_P0 == 0` 且 `P0_without_visible_route == 0` |
| `T10` | 残余账本 | `not_consolidable` 不平账；outstanding、GAP 与损失必须显式 |
| `T11` | 隔离 holdout 三路差分 | 泄漏题必须退役；oracle/retrieval/compressed 三路分报 |
| `T13` | 三算子安全 | weight 有宿主；archive 不得命中 P0；erase 必须过 oracle |
| `T18` | 枚举器跨版本映射 | 旧 unit 未解释消失数必须为 0 |
| `T19` | 跨轮双版本仲裁 | 相反 candidate 必须 disputed，不得覆盖 active |
| `T20` | 原子发布故障注入 | 任意中断后只能观察完整旧版或完整新版 |
| `T21` | 成本上界与降级 | 超限后按 P0/P1 block、P2 bundle、P3 sample；损失声明不可缺 |
| `T22` | erase 引用 oracle | 任一间接引用存在时必须拒绝 erase |

### 7.2 新增变异

| ID | 注入错误 | 必须变红 |
| --- | --- | --- |
| `M10` | 批量 `not_consolidable` 使 outstanding 归零 | `T10` |
| `M11` | 修改 parser 让若干 unit 消失 | `T18` |
| `M12` | 枚举中途推进 source revision | `T01` |
| `M13` | 发布 ledger 后、view 前中止 | `T20` |
| `M14` | 从账本生成“保密”保护题 | `T11` |
| `M15` | 为同一 Claim 提交相反新版本 | `T19` |
| `M16` | 添加间接引用后请求 erase | `T22` |
| `M17` | 改变 T06 关键字段但将其从投影剔除 | `T06` 合同自检 |
| `M18` | 超成本上限后静默抽样 P0 | `T21` |

发布前必须运行原有 M01–M09 与新增 M10–M18。任何变异未被预期测试捕获，对应门不得计入可靠性声明。

---

## 8. 十一条新缺陷修复台账

| # | 新缺陷 | 怎么修的 | 可证伪判据 | 状态 |
| --- | --- | --- | --- | --- |
| 1 | 确定核/概率壳边界不强制，事实抽取游离 | §1 强制三域；§1.2 将事实抽取纳入确定核；T06 从原始快照重抽 | 相同快照重跑事实集不同，或只重渲染账本仍报 PASS | 设计已修，未实现 |
| 2 | 跨轮账本无版本仲裁与双版本规则 | §4 append-only、active+candidate、CAS、disputed 与晋升条件 | 相反版本被后写覆盖或出现双 active | 设计已修，未实现 |
| 3 | holdout 可能由账本泄漏答案 | §5.1 独立评测域、证据 closure disjoint、账本不得生成 sealed holdout | 账本生成题仍计入保密分数 | 设计已修，隔离语料未证明 |
| 4 | erase 的无唯一引用/锚点不可机检 | §3.5 定义全图 `erase_oracle` 与明确扫描域 | 注入间接引用后仍允许 erase | 设计已修，oracle 未实现 |
| 5 | 快照可混合、发布非原子 | §2.1 不可变 revision；§2.2 staging+CAS+原子切换 | 中途改源或杀进程后出现混合 epoch | 设计已修，事务未实现 |
| 6 | 枚举器可由巩固方改 parser 缩分母 | §2.3 独立 artifact；§2.4 旧新 registry 全映射与独立 Reviewer | parser 缩分母且旧 unit 无解释消失仍 PASS | 设计已修，枚举器未实现 |
| 7 | `not_consolidable` 可自登记平账 | §3.4 将其排除出闭合集合，要求 inspected ranges、理由证据与 GAP | 批量同值后 outstanding 归零 | 设计已修，validator 未实现 |
| 8 | `weight` 无落点、P0/L0 脱钩、否定禁令不可表示 | §3.1 双向约束；§3.2 retrieval policy；§3.3 Schema 0.3 | L0 非 P0、P0 无路标、无 receipt 降权或 negation 被拒绝表示 | 设计已修；迁移需授权 |
| 9 | 逐单元图闭合无成本上界 | §2.5 运行前冻结三上界；P2 bundle/P3 sample；损失强制声明 | 超限静默扩账、抽样 P0 或仍称完整覆盖 | 设计已修；数值待预算冻结 |
| 10 | R1 full-context 基线不可执行 | §5.2 拆为 oracle packet 与 raw retrieval；超上下文拆原子子题，否则 NOT_RUNNABLE | retrieval 漏证据却被当作完整真值 | 设计已修，评测资产未实现 |
| 11 | T06 关键字段由实现方自选 | §6 固定序列化与 Claim/epoch 完整字段集 | 改关键字段或删投影字段仍 PASS | 设计已修，runner 未实现 |

**计数**：本轮要求的 11 条新增缺陷，11/11 已给出设计修复与可证伪门；0/11 已被实际测试证明关闭。

---

## 9. 残留分类

### 9.1 Owner / Governance 授权项

这些不是待补的机制定义，而是不能由本合成稿越权决定：

1. **Schema 0.3 migration**：扩展 `assertion_mode`、`retrieval_policy`、P0 字段、receipt/disposition 宿主，并修改 validator/兼容链。
2. **预算与部署选择**：冻结 `B_abs / rho / U_max`、运行 cadence、付费上限；选择账本 hash 的独立失败域托管介质。
3. **高影响处置**：既有不可恢复 Claim 的逐条过渡裁定、Canonical promotion、正式入口接管与任何具体 erase 集合。

既有不可恢复 Claim 的保守默认仍可确定：在 Owner 裁定前标 `grandfathered / R3-unproven / source_availability_limited / review_due`，禁止 archive/erase，不自动进入规则 support set。具体 Claim 清单与最终层级处置仍须以现场 census 为准；本文件不复用未经本轮重算的静态数量。

### 9.2 实现待办

执行阶段第一步必须先建立“只读、可失败”的证据链，不得先接管视图：

1. **第一步 A—renderer**：实现 `render --check` 或等价只读 renderer，落地 §6 canonical projection，先跑 T06/T08a/M06/M17。
2. **第一步 B—hash**：计算当前 ledger hash，写入 cycle receipt 与提交证据；外部失败域托管在 Owner 选定介质后执行。
3. **随后实现**：独立 enumerator、byte coverage、fact extractor、registry transition、erase oracle、双版本仲裁、staging transaction 与隔离评测 runner。

以上均为“未实现”，不是“设计仍未决”。实现前所有依赖门必须返回 `NOT_RUNNABLE`，不得 PASS。

### 9.3 仍未决设计项

**就本轮 11 条缺陷而言，没有残留的机制级设计分叉。**每条均已有明确责任边界、状态机、数据合同和反例测试。

仍未知但不属于设计分叉的是：

1. pilot 后应冻结的具体成本数值与模型容量；
2. 哪个外部介质满足独立失败域；
3. 实际 holdout 隔离语料是否足够、实际检出率是否达标。

这些分别属于 Owner 预算/部署决定或执行证据，不得写成“机制已证明”。若实施发现 Schema 0.3 无法兼容现有 validator，必须形成新的设计变更记录，不能由实现方静默改合同。

---

## 10. 诚实边界

当前只允许声称：

1. 已形成比 v2 更强的**可证伪设计合同**，明确消除了巩固方同时控制分母、事实、版本与发布的架构漏洞。
2. 11 条新增缺陷均有逐条修法，但没有一条因“写进文档”而获得实际关闭证明。
3. 在 renderer、枚举器、事实抽取器、Schema 0.3、holdout 隔离、原子发布与恢复演练完成前，不得宣称可再导出、零丢失、R1/R3、压缩可靠或可安全 erase。

未证明事项：

1. 确定核实现与 T06 重抽一致性未证明；
2. 枚举器 byte coverage、跨版本守恒与成本上限可执行性未证明；
3. 双版本仲裁、erase oracle、原子发布与独立失败域恢复未证明；
4. sealed holdout 的来源隔离、oracle packet 完整性与真实任务收益未证明。

## 总结

v3 的根本变化是把“睡眠”从一次聪明总结，改造成一条**职责分离、版本可仲裁、输入输出可事务化、损失可声明、失败可注入**的编译与评测流水线。

设计上，确定核现在强制包含事实抽取；分母由独立枚举 artifact 生成；账本使用跨轮双版本仲裁；保密 holdout 与账本证据域隔离；`not_consolidable` 不再平账；`weight / P0 / L0 / negation / prohibition` 有明确 Schema 落点；erase、成本、R1 与 T06 均有机器 oracle。

工程上没有捷径：先交付只读 renderer 与 hash 证据，再交付枚举、抽取、仲裁、事务和评测；在这些证据出现前，本文件仍只是设计合同，不是可靠性证明。
