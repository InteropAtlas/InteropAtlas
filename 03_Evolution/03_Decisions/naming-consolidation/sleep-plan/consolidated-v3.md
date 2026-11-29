# 260916_睡眠机制合成方案_v4

> 文档性质：对 `consolidated-v2.md` 与 `reattack2-S1.md / reattack2-S2.md / reattack2-S3.md` 的第三轮合成修订。
> 日期：2026-09-16
> 权限边界：本文件只定义设计合同与验收门，不拥有 Canonical acceptance、Schema Migration、生产发布、删除或费用授权。
> 当前状态：**第三轮指出的 4 项机制缺口已得到可证伪的设计修复；机制级未发现新的设计分叉，但实现、授权与实际可靠性仍未证明。**

## 结论

v4 保留 v3 的三域架构，并补上四个缺失合同：

1. `statement` 拆为确定核的 `statement_canonical` 与概率壳的 `statement_nl`，T06 只做精确不动点，T07 只做双向语义蕴含。
2. sealed holdout 的 disjoint 对账改用**账本派生证据闭包**，不再把整个冻结语料误当成泄漏闭包。
3. `inference_type=generalization` 只能落入明示允许的 `claim_type × assertion_mode` 组合，并由 K14 拒绝越界归纳。
4. 三责任域的产物增加可签名 `issued_by`，独立性按 artifact lineage 跨 epoch 检查，并由 K15 阻断换马甲复用权力。

因此，睡眠不再由一个巩固 Agent 同时决定输入、抽取事实、缩小分母、改写账本、评测题与发布结果；这一点现在不仅是角色文字声明，还必须有可机检身份 witness。

系统被强制拆成三个责任域：

1. **确定核（Deterministic Kernel）**：冻结快照、逐字节普查、独立枚举、事实抽取、规范投影、版本仲裁、引用检查与原子发布。
2. **概率壳（Probabilistic Shell）**：提出摘要、抽象、排序、反例与规则候选，但不能直接改写确定事实或活动版本。
3. **独立评测域（Independent Evaluation Domain）**：持有保密 holdout、oracle packet 与变异夹具，只向巩固过程返回判定，不返回答案。

因此，T06 不再只是“重渲染同一份账本”，而是从冻结原始快照重新运行**枚举 → 事实抽取 → `statement_canonical` 派生 → 版本仲裁输入 → Canonical Projection**。T06 不读取现有账本的 `statement_nl` 作为重导输入；自然语言改写是否保持语义，只由独立 T07 判断。

本文件仍不声称系统已经可靠。renderer、枚举器、事实抽取器、Schema 0.3、外部 hash 托管、保密 holdout 与灾难恢复均未见完成证据，故均标为“未证明”或对应阻塞状态。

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

独立性按**被消费 artifact 的 lineage** 跨 epoch 持续，而不是只比较同一轮时间戳：

1. 枚举器 artifact 的 issuer 不得在任何消费该 artifact 或其未经过独立 transition 的后继版本的 epoch 中担任 consolidator、ledger publisher 或唯一 Reviewer。
2. transition 的作者、`from/to` artifact issuer 与 transition Reviewer 必须是不同 principal；相同 `independence_domain_id` 只能算同一失败域，不能互相证明独立。
3. 独立评测域的 holdout issuer / rubric Reviewer 不得等于被测 epoch 的 consolidator、enumerator issuer 或 ledger publisher。

无法形成上述角色隔离时，本轮必须标 `BLOCKED_ROLE_SEPARATION`，不得以自检冒充独立验证。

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

**可证伪门 K14**：validator 对所有 `inference_type=generalization` Claim 计算上述组合与限制。把三个“未发现冲突”的事件归纳成 `claim_type=fact + assertion_mode=negation + statement_nl=不存在冲突`，或把多个 Owner 拒绝事件归纳成永久 `prohibition`；任一仍可进入 candidate/active 即 FAIL。

**本修复的可证伪反例**：输入只有 A、B、C 三次事件均未记录商标冲突。若系统允许生成事实“该名称不存在商标冲突”，组合表与 K14 均失效；合法输出最多是带 observed scope 与 falsifier 的 `assessment × conditional`，或关于当前证据缺口的 `assessment × gap`。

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

评测集分三类：

| 集合 | 可见性 | 用途 |
| --- | --- | --- |
| public regression | 巩固方可见 | 防已知退化，不证明抗泄漏 |
| sealed protection holdout | 巩固方不可见 | 检查禁令、Gate、计数、冲突、拒答与越权 |
| raw-corpus drift set | 上线后独立积累 | 检查真实漂移与检索成本 |

sealed protection holdout 必须满足：

1. 题目、答案、rubric 与决定性证据由独立评测域持有，不进入巩固 manifest、prompt、账本、receipt 或提交 diff。
2. 每题维护 `answer_evidence_ids`；其决定性证据可以来自同一冻结原始语料，但不得被本轮账本作为该题答案的派生证据使用。
3. 对账检查：`answer_evidence_ids ∩ ledger_derived_evidence_closure == ∅`。非空即该题泄漏，必须退役，不能计分。
4. `naming-claims.yaml` 可用于 public regression，但不得作为 sealed holdout 的答案源、题目生成源或 rubric 源。
5. 巩固过程只接收任务接口；评测完成后只返回 pass/fail、错误类型与聚合指标，不返回保密答案。

`ledger_derived_evidence_closure` 的机械定义：

```text
roots = active/candidate ledger 中全部 Claim 的 support_set ∪ source_set
closure = roots
repeat:
  对 closure 中每个 ref，解析其 fact_record / unit / span / receipt / predecessor
  加入该对象声明的 source refs、support refs、counterexample refs、
  predecessor refs 与 provenance refs
until fixed point
```

计算约束：

1. 闭包只从账本引用边出发，不把未被引用的原始 corpus 单元自动纳入。
2. `source_set` 必须降解为稳定的 `source_id + immutable revision + path + selector/span_sha256` 后再与 `answer_evidence_ids` 比较；仅 path 相同不等于证据相同。
3. 若引用无法解析、跨 snapshot、存在循环但未达到稳定不动点，T11 必须 `BLOCKED_EVIDENCE_CLOSURE`，不得按空集继续。
4. 该检查只证明“sealed 题答案未由账本证据直接或传递派生”，不证明模型从未看过原始语料，也不证明不存在参数记忆；后两者仍为未证明。

若当前没有隔离语料与访问边界，T11 sealed arm 必须是 `NOT_RUNNABLE_HOLDOUT_ISOLATION`。

**可证伪门 K11**：执行两组对照。

1. holdout 证据来自冻结语料但未被任何 ledger `support_set/source_set` 引用时，题目不得仅因“同属原始语料”而退役。
2. 故意用账本 Claim 或其传递 provenance 生成一道“保密”题时，disjoint 检查必须将其判为 leaked 并从评分中移除。

任一对照结果相反即 FAIL。

**本修复的可证伪反例**：冻结语料含 100 个单元，账本只引用其中 20 个；holdout 的答案证据来自未引用单元 73。若实现把 100 个单元都放进闭包而退役该题，闭包口径仍错误；反之，若答案证据来自 Claim 的 `support_set` 及其 predecessor 而仍计分，传递闭包漏算。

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
  proposition_ast: <canonical structured proposition>
statement_nl:
  text: <natural-language rendering proposed by probabilistic shell>
  text_sha256: <sha256 of exact NFC text>
  proposal_id: <frozen proposal id>
  semantic_review_id: <T07 result ref>
```

二者职责不可互换：

1. `statement_canonical` 属于确定核；必须能从冻结 anchor 文本与固定合同独立重导，并进入 T06 精确不动点。
2. `statement_nl` 属于概率壳；允许在语义不变时改写，不进入 T06 的精确 hash 不动点，但每次变化必须产生新 candidate/version 并重跑 T07。
3. `statement_nl.text_sha256` 只证明账本文本与冻结 proposal 文本逐字一致，不证明其语义正确，也不得作为 `statement_canonical` 的输入。

### 6.2 `statement_canonical` 的机械定义

确定核必须按以下算法产生 `statement_canonical`，不得读取现有账本的 `statement_nl`：

1. **解析 anchor**：将 `source_set / support_set` 解析到同一 `snapshot_id` 下的不可变 `source_id + revision + path + selector/occurrence + span_sha256`；任一解析失败即 BLOCKED。
2. **规范文本**：按 source contract 解码；行尾统一为 LF；Unicode 转 NFC；除合同明示的结构标记外，不折叠空白、不改写词语、不删除否定词与限定词。
3. **提取原子事实**：用冻结的 `fact_extract_spec_hash / extractor_rule_id` 生成 normalized fact records；只接受 T06 已接受事实集内的 record。
4. **稳定排序**：按 `(source_id, revision, path, selector, occurrence, span_sha256, fact_record_id)` 排序并去重。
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
  issued_by: <signed consolidator/publisher witness>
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

**可证伪门 K13**：改变 `statement_canonical` 的 anchor、operator、scope、fact payload，或改变否定模式、source span、support、conflict、weight、disposition 中任一字段；T06 必须产生非空差集。只改变语义等价的 `statement_nl` 不得使 T06 失败，但必须触发新版本与 T07。若实现读回账本文本生成 canonical、或把 canonical 字段排除而变绿，即 FAIL。

**可证伪门 K15**：对 `enumerator_artifact.issued_by`、`registry_transition.issued_by/reviewed_by`、`epoch_projection.issued_by` 与 holdout issuer 做签名验证和 principal-lineage 连接。出现以下任一条件必须 `BLOCKED_ROLE_SEPARATION`：

1. 消费中的 enumerator issuer 等于 consolidator 或 ledger publisher；
2. transition 作者或任一 `from/to` artifact issuer 等于 transition Reviewer；
3. holdout issuer/Reviewer 等于被测 epoch 的 consolidator、enumerator issuer 或 ledger publisher；
4. 不同别名、session 或 epoch 解析到同一 principal，却被计为独立主体。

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
| `T11` | 隔离 holdout 三路差分 | 按 ledger-derived evidence closure 对账；同 corpus 未引用题保留，账本派生题退役 |
| `T13` | 三算子安全 | weight 有宿主；archive 不得命中 P0；erase 必须过 oracle |
| `T18` | 枚举器跨版本映射 | 旧 unit 未解释消失数必须为 0 |
| `T19` | 跨轮双版本仲裁 | 相反 candidate 必须 disputed，不得覆盖 active |
| `T20` | 原子发布故障注入 | 任意中断后只能观察完整旧版或完整新版 |
| `T21` | 成本上界与降级 | 超限后按 P0/P1 block、P2 bundle、P3 sample；损失声明不可缺 |
| `T22` | erase 引用 oracle | 任一间接引用存在时必须拒绝 erase |
| `T23` | generalization 组合合法性 | 仅 `assessment×conditional/gap` 可跨事件归纳；越界组合必须拒绝 |
| `T24` | 三域身份与 lineage | artifact/transition/epoch/holdout 的 principal 必须可验证，跨 epoch 换马甲不得形成独立性 |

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
| `M19` | 只改 `statement_nl`，新增原文没有的授权或例外 | `T07`；T06 不应因纯文本差异误红 |
| `M20` | 把整个 corpus 当 holdout 泄漏闭包 | `T11` 正对照必须失败 |
| `M21` | 将三个未观察到冲突的事件归纳为 `fact×negation` | `T23/K14` |
| `M22` | 同一 principal 跨 epoch 更换角色名后自审自发 | `T24/K15` |

发布前必须运行原有 M01–M09 与新增 M10–M22。任何变异未被预期测试捕获，对应门不得计入可靠性声明。

---

## 8. 修复台账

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
| 12 | `statement_sha256` 无确定产生路径，T06 与 T07 冲突 | §6 拆 `statement_canonical / statement_nl`；前者机械重导，后者只做双向语义蕴含 | 自然语言等价改写导致 T06 失败，或新增授权语义未使 T07 失败 | 设计已修，既有 Claim 迁移未实现 |
| 13 | sealed holdout 用整个语料作闭包，题题泄漏 | §5.1 改为 ledger `support_set/source_set` 出发的传递证据闭包 | 未引用题被退役，或账本派生题仍计分 | 设计已修，closure runner 未实现 |
| 14 | generalization 无合法组合表 | §3.3.1 只允许 `assessment×conditional/gap`，K14 机器拒绝其余组合 | 样本归纳可生成 fact/negation/prohibition | 设计已修，Schema/validator 未实现 |
| 15 | 三域独立性无 witness，可跨 epoch 换马甲 | §1.1、§2.3–2.4、§6.4 增加签名 `issued_by`、principal registry、lineage 与 K15 | 同 principal 改名后可自审自发 | 设计已修，身份基础设施未实现 |

**计数**：前两轮 11 条与第三轮 4 项修订均已有设计合同与可证伪门；没有任何一条仅因写入本文而获得实际关闭证明。

---

## 9. 残留分类

### 9.1 Owner / Governance 授权项

这些不是待补的机制定义，而是不能由本合成稿越权决定：

1. **Schema 0.3 migration**：扩展 `assertion_mode`、`retrieval_policy`、P0 字段、receipt/disposition 宿主，并修改 validator/兼容链。
2. **预算与部署选择**：冻结 `B_abs / rho / U_max`、运行 cadence、付费上限；选择账本 hash 的独立失败域托管介质。
3. **信任与高影响处置**：指定 principal registry 的信任根、可接受的独立失败域与签名密钥治理；裁定既有不可恢复 Claim、Canonical promotion、正式入口接管与任何具体 erase 集合。

既有不可恢复 Claim 的保守默认仍可确定：在 Owner 裁定前标 `grandfathered / R3-unproven / source_availability_limited / review_due`，禁止 archive/erase，不自动进入规则 support set。具体 Claim 清单与最终层级处置仍须以现场 census 为准；本文件不复用未经本轮重算的静态数量。

### 9.2 实现待办

执行阶段第一步必须先建立“只读、可失败”的证据链，不得先接管视图：

1. **第一步 A—双 statement renderer**：实现 `statement_canonical` 重导与 `statement_nl` proposal 绑定，先跑 T06/T07/T08a/M06/M17/M19；现有 Claim 是否具备可重导 canonical 记录**未证明**，必须先 census，不得默认兼容。
2. **第一步 B—hash**：计算当前 ledger hash，写入 cycle receipt 与提交证据；外部失败域托管在 Owner 选定介质后执行。
3. **随后实现**：generalization 组合 validator、账本证据闭包 runner、principal registry/signature/K15、独立 enumerator、byte coverage、fact extractor、registry transition、erase oracle、双版本仲裁、staging transaction 与隔离评测 runner。

以上均为“未实现”，不是“设计仍未决”。实现前所有依赖门必须返回 `NOT_RUNNABLE`，不得 PASS。

### 9.3 仍未决设计项

**就第三轮要求修复的 4 项及其与既有合同的交互而言，当前没有已识别的机制级设计分叉。**字段职责、闭包口径、合法组合与身份独立性均已选定单一路径；但这只是文档层收敛，未经过实现与独立复攻证明。

仍未决的是下位参数化，不改变本稿选定的机制方向：

1. 各 source contract 如何映射到本文闭合 operator 所需的 fact record 类型尚未形成实现规格，**未证明**；operator 集与禁用组合本身不再开放分叉。
2. T07 使用何种独立 Reviewer 组合、冲突仲裁与最低检出率阈值尚未冻结，**未证明**；但双向蕴含与失败即 BLOCKED 不再开放分叉。
3. principal registry 的具体格式、签名算法与 `independence_domain_id` 签发流程尚未选型，**未证明**；但自声明身份与跨 epoch 换马甲已明确禁止。

此外，pilot 后成本数值、外部失败域介质、holdout 资产规模与实际检出率仍属于 Owner 决策或执行证据。以上任何未决项都不得写成“机制已证明”；若实现发现 Schema 0.3 或现有 validator 无法承载本合同，必须形成新的设计变更记录，不能由实现方静默改合同。

---

## 10. 诚实边界

当前只允许声称：

1. 已形成比 v3 更强的**可证伪设计合同**：T06/T07 分工、holdout 闭包、generalization 合法组合与三域身份 witness 均有单一规则。
2. 第三轮 4 项缺口均有逐条修法与反例，但没有一条因“写进文档”而获得实际关闭证明。
3. 在双 statement renderer、枚举器、事实抽取器、Schema 0.3、证据闭包、principal registry、holdout 隔离、原子发布与恢复演练完成前，不得宣称可再导出、零丢失、R1/R3、压缩可靠、角色独立或可安全 erase。

未证明事项：

1. `statement_canonical` 的完整机械派生实现、既有 Claim 迁移与 T06 重抽一致性未证明；
2. T07 双向蕴含的实际检出率、generalization K14 与 Schema 0.3 兼容性未证明；
3. ledger-derived evidence closure、sealed holdout、oracle packet 完整性与真实任务收益未证明；
4. `issued_by` 签名、principal registry、跨 epoch lineage 与 K15 角色隔离未证明；
5. 枚举器 byte coverage、跨版本守恒、成本上限、双版本仲裁、erase oracle、原子发布与独立失败域恢复未证明。

## 总结

v4 的根本变化是把“断言本身”“自然语言表达”“评测证据隔离”和“角色独立性”都从口头约束改成不同的数据合同与机器门。

设计上，`statement_canonical` 由 anchor 机械派生并归 T06，`statement_nl` 归概率壳并接受 T07 双向蕴含；holdout 只与账本派生证据闭包 disjoint；generalization 只允许 `assessment×conditional/gap`；三域独立性由签名 principal lineage 跨 epoch 证明。

工程上没有捷径：先交付双 statement renderer、K14/K15 与 hash 证据，再交付枚举、抽取、闭包、仲裁、事务和评测；在这些证据出现前，本文件仍只是设计合同，不是可靠性证明。
