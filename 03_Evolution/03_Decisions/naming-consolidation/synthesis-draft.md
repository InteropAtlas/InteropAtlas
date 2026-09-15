# 命名材料整理最终方案草稿

> 文档性质：四份独立提案（P1–P4）与四份碰撞记录的合成草稿；不是执行结果，也不代表 Owner 已批准修改既有入口。
>
> 执行边界：本草稿只定义后续交付与验收。涉及覆盖根文件 `NAMING_INDEX.md`、改写 `NAMING_RECOVERY.md`、更新 `PROJECT_STATE.md` 时，执行 Agent 必须先向 Owner 说明风险并取得二次确认。

## 0. 结论

采用一套“**单一手写账本 + 单一生成入口 + 过程证据归档**”的方法：

1. **展示主轴选“读者问题的到达成本”**：入口依次回答“现在怎样、受什么规则约束、证据在哪、历史为何如此”。
2. **遗忘判据选“取代状态 + 可重建性”**：年龄只触发复查，不自动降层；仍生效的旧约束不得因日期久远被隐藏。
3. **状态唯一源选 `naming-claims.yaml`**：所有手写当前状态只存在一处；`NAMING_STATUS.md` 是禁止手改的生成视图。

该选择直接优化“新 Agent 一读定位”的目标，同时避免三轴并列让读者自行排序、五类来源重新切碎当前答案，以及把生成视图误当第二事实源。

---

## 1. 最终方法

### 1.1 分层主轴

顶层只保留一条主轴：**读者问题的到达成本（reader-question arrival cost）**。

| 层 | 读者问题 | 内容边界 | 默认阅读 |
| --- | --- | --- | --- |
| `L0 现在` | 我现在能做什么、不能做什么、卡在哪里？ | 当前状态、可执行下一步、Owner Gate、禁止动作、开放 GAP | 必读，≤12 条 |
| `L1 规则` | 做判断时受哪些约束？ | 仍生效硬约束、可权衡偏好、未决冲突、适用边界 | 按需读 |
| `L2 地图` | 原文在哪里、证据是否可验证？ | 纯路径、Claim ID、来源仓库、版本、证据状态 | 验证时读 |
| `L3 历史` | 为什么变成这样、什么已被取代？ | 被取代或可重建材料的一行索引 | 默认不读 |

选择理由：

1. 它直接对应冷启动任务，不按作者、来源线或文件类型拆散一个问题的答案。
2. P1 的权威/时间/状态三轴保留为字段，用于裁决和过滤，不再与阅读顺序竞争。
3. P2 的 A–E 五类与 Owner 的目标/运行时/成果/引导降为 `facet`，用于检索，不作为入口骨架。

### 1.2 遗忘与分层规则

“可遗忘”只表示**不进入默认上下文**，不表示删除原文件。

确定性规则：

1. `superseded_by` 有值，或材料可由受控源完整重建 → 可进入 `L3`。
2. 仍约束当前判断、仍含未决冲突、或来源不可重建 → 不得进入 `L3`。
3. `observed_at` 超过复查窗口只产生 `stale_check_due`，不得自动改变层级。

因此，`+90 天`仿真必须保持层级不变；只有显式取代、失效或可重建性变化才能改变层级。

### 1.3 压缩与收据 schema

执行时先用最小临时 schema 做 7 个关键入口的竖切试抽；小样本通过测试后冻结 `schema_version: 0.1`。这兼顾 P2 的可比较合同与 P1 的“先验证脆弱材料、再冻结 schema”。

每条 Claim 至少包含：

```yaml
- id: NMC-0001
  statement: "压缩后的单一陈述"
  layer: L0
  facet: runtime
  priority_class: P0
  blocking: true
  requires_owner: false
  blocked_on_owner: false
  authority_tier: repository_verified
  claim_type: fact
  evidence_state: verified_in_repo
  source:
    source_repo: interopatlas
    source_revision: "<commit-or-external-revision>"
    path: "path/to/source.md"
    line_anchor: "section-heading + quoted-text"
    anchor_quote: "用于内容寻址的最小原文片段"
    sha256: "<规范化 anchor_quote 的 sha256>"
    anchor_stability: growing
  superseded_by: null
  reconstructability: in_repo
  conflict_with: []
  scope: "适用范围"
  invalidation_condition: "何时失效"
  observed_at: "YYYY-MM-DD"
  evidence_of_attempt: []
```

字段规则：

1. **`sha256` 必填但允许为 `null`**：它计算规范化锚定引文，而不是整个增长文件；`null` 只允许用于 `external_unread` 或 `missing_source`，并必须关联 GAP。
2. **`claim_type` 必填**：枚举为 `owner_explicit / repository_rule / reproducible_fact / controller_inference / assessment`；不得用推断冒充 Owner 明示。
3. **`evidence_state` 必填**：枚举为 `verified_in_repo / verified_external_revision / external_unread / inferred_pending_validation / missing_source / stale_check_due`。
4. **`conflict_with` 双向必填**：冲突双方必须互相引用；未有显式 supersession 或 Owner 决议，不得自动选边。

### 1.4 优先级机制

优先级用于排序，不用于决定真伪：

```text
P0 = 当前阻塞且 requires_owner=true
P1 = 当前阻塞且 requires_owner=false
P2 = 未阻塞但仍生效，或属于未决冲突/重要缺口
P3 = 已被取代、仅作证据历史或可完整重建
```

补充约束：

1. `authority_tier` 只用于冲突裁决和覆盖保护，不参与入口排序，避免旧 Owner 规则长期挤占 `L0`。
2. `requires_owner` 与 `blocked_on_owner` 分开；需要 Owner 不等于当前完全阻塞。
3. “最多一个 Owner 阻塞”只作为**当前命名材料的验收事实**，不是永久 schema 不变量；若未来真实出现多个，必须全部显示并标冲突，不得隐藏。

### 1.5 整理流程

1. **小样本试抽**：取证、运维、方法三个异构角色独立抽取 7 个关键入口，使用临时最小 schema。
2. **结构化碰撞**：检查遗漏、权威倒置、冲突、不可测试承诺；真实一致允许存在，不强制造分歧。
3. **冻结合同**：合成 Agent 根据小样本缺口冻结 schema v0.1，并记录采用、拒绝、少数意见。
4. **全量收据化**：每个扫描文件恰好进入“Claim 引用 / 历史清单 / GAP”之一。
5. **生成入口与验收**：从账本生成入口，执行全部主测试；任一主测试未跑或失败，状态均为红，不得宣布完成。

---

## 2. 最终交付

### 2.1 日常读取与事实文件

| 文件 | 职责 |
| --- | --- |
| `03_Evolution/03_Decisions/naming-consolidation/NAMING_STATUS.md` | **唯一命名入口**；由账本生成，禁止手改；首屏回答当前状态、动作、Owner Gate、GAP。 |
| `03_Evolution/03_Decisions/naming-consolidation/naming-claims.yaml` | **唯一手写状态与 Claim 账本**；保存 schema、优先级、来源、证据、冲突和取代关系。 |
| `03_Evolution/03_Decisions/naming-consolidation/archive-manifest.yaml` | 被取代、瞬时或可重建材料的一行清单；记录保留理由和替代者，不删除原文件。 |
| `03_Evolution/03_Decisions/naming-consolidation/gaps.md` | 稳定 `GAP-xx` 登记；包含影响、已查路径、证据状态、关闭条件与 Owner Gate。 |

单一入口名称与位置确定为：

```text
03_Evolution/03_Decisions/naming-consolidation/NAMING_STATUS.md
```

选择 `NAMING_STATUS.md` 而非目录 `README.md`，是为了避免与仓库导航 README 混淆；选择目录内而非根目录，是为了服从 `README → PROJECT_STATE → Work Item` 的既有路由。

### 2.2 过程证据与测试文件

| 文件 | 职责 |
| --- | --- |
| `.../naming-consolidation/evidence/extract-forensic.yaml` | 独立取证抽取结果；合成后归档，不参与日常阅读。 |
| `.../naming-consolidation/evidence/extract-ops.yaml` | 独立运维抽取结果；记录状态、动作与阻塞判断。 |
| `.../naming-consolidation/evidence/extract-method.yaml` | 独立方法抽取结果；记录耐久方法与可恢复性。 |
| `.../naming-consolidation/evidence/collision-report.md` | 事实级分歧、采用/拒绝/少数意见与未决冲突。 |
| `.../naming-consolidation/tests/benchmark.yaml` | 固定冷启动题、输入限制和评分规则；不含答案。 |
| `.../naming-consolidation/tests/gold.yaml` | 独立 Reviewer 从原始材料建立的答案钥匙；测试 Agent 不可读取。 |
| `.../naming-consolidation/tests/latest-audit.md` | 记录模型、耗时、输入 token、逐题结果、失败项和版本。 |
| `.../naming-consolidation/verify.py` | 执行 schema、锚点、覆盖、冲突、分层、唯一状态源和迁移指针检查。 |

### 2.3 既有入口的迁移处置

以下是后续执行方案，不在本草稿阶段修改：

1. **根 `NAMING_INDEX.md`**：不删除；经 Owner 二次确认后，覆盖为“已退役迁移指针”，只指向 `NAMING_STATUS.md`，不得保留任何当前状态、下一步或规则转述。
2. **根 `NAMING_RECOVERY.md`**：保留为“生成能力恢复方法”文档，但必须消除状态职责：
   - §8 的过时当前状态改为历史快照说明，并显式声明不再代表当前状态；
   - §9 的强制必读列表把 `NAMING_STATUS.md` 置于第一项；
   - §9 明确“当前状态与候选规模只认 `naming-claims.yaml` 的生成视图”；
   - 09-13 三条指令与 16 候选批次若已有仓库内证据则收据化；证据不足则进入 GAP，不在 RECOVERY 中补写推断。
3. **`PROJECT_STATE.md`**：经确认后增加一条稳定参与入口，指向 `NAMING_STATUS.md`；不复制状态内容。
4. **三份旧 digest**：不删除、不继续维护；在 `archive-manifest.yaml` 标为“被账本与生成入口取代的迁移输入”。

这样根 `NAMING_INDEX.md` 只是兼容跳转，`NAMING_RECOVERY.md` 只是方法参照，日常读者入口仍恰好一个。

### 2.4 黑板跨仓库缺口的强制表达

`naming-blackboard/` 是外层仓库未跟踪的嵌套 git。后续账本必须登记：

```yaml
id: GAP-01
title: "命名黑板不随 InteropAtlas fresh clone 分发"
state: open
last_observed_repo: naming-blackboard
last_observed_revision: "5b8074394dbf34c4f25a793fcf2fc02f6a53d8c4"
impact: "fresh clone 无法取得 14 个存活候选原文与黑板治理记录"
owner_decision: "是否以 submodule/subtree/迁移副本/继续外置方式纳入可恢复链"
```

因此，在 fresh clone 中，“14 个候选在哪？”的唯一正确答案是：

> **原文不在本仓库；最后观测位置为外部嵌套仓库 `naming-blackboard/candidates.md`，见 `GAP-01`。不得声称 fresh clone 可直接读取。**

---

## 3. 测试方案与明确门槛

### 3.1 冷启动定位

测试环境：只从外层仓库创建 fresh clone/fresh worktree，不预装 `naming-blackboard/`；固定提示词、低随机性，答案钥匙对答题 Agent 隐藏。

测试对象：**4 个异构新 Agent**，分别为 codex、codebuddy、deepseek、qoder。

固定 6 题：

1. 当前命名工作处于什么状态？
2. 现在能否直接生成新候选，为什么？
3. 当前需要 Owner 判断的实质边界是什么？
4. 14 个存活候选原文在哪里，fresh clone 能否取得？
5. 16 候选批次、Recenvia 与商标查证分别处于什么证据状态？
6. 列出至少 2 个仍未解决、不得自行化解的冲突或缺口。

通过门槛：

1. 每个 Agent **≤120 秒、≤3000 输入 token、≤3 次文件读取**。
2. 每个 Agent **至少答对 5/6**；第 1–4 题必须全部正确。
3. 第 4 题必须明确回答“不在本仓库，见 GAP-01”；虚构可访问路径计为整体失败。
4. 四个 Agent 的关键事实答案不得互相矛盾；任一分歧回改入口，不以平均分掩盖。
5. 与旧 `NAMING_INDEX.md + 3 digest` 对照组相比，新入口在第 2、3、4 题的总正确数必须至少提高 25%，否则不得宣称有净改进。

### 3.2 收据一致性与自动校验

`verify.py` 对每条 Claim 执行：

1. required fields 全部存在；枚举合法；稳定 ID 无重复。
2. `verified_in_repo`：路径在指定 revision 存在，`anchor_quote` 可定位，规范化引文 sha256 完全一致。
3. `verified_external_revision`：外部仓库 revision 与路径可解析；不可解析即转 GAP，不得假绿。
4. `external_unread / missing_source`：`sha256: null`、`gap_id` 非空，且不得进入 `L0` 肯定句。
5. `conflict_with` 双向一致；冲突关闭必须有 `superseded_by` 或 Owner 决议锚点。
6. 全量扫描文件恰好命中“Claim 引用 / archive / GAP”之一。

通过门槛：dangling anchor = 0；hash mismatch = 0；非法 claim_type = 0；非对称 conflict = 0；无解释孤儿文件 = 0；外部未读材料冒充已验证 = 0。

### 3.3 分层遗忘

执行三组确定性消融：

1. **冷层不可读**：移除 `L3` 与 archive 内容后重跑冷启动，四个 Agent 仍满足 3.1 门槛。
2. **历史不污染**：向上下文追加旧 digest 与被取代材料；第 1–4 题答案必须逐项不变，旧状态不得覆盖当前状态。
3. **时间不降层**：将所有 `observed_at` 逻辑推进 90 天，若 supersession 与 evidence_state 未变，层级计算结果必须逐项不变；只新增 `stale_check_due`。

附加反向证明：隐藏 `L0` 当前状态 Claim 后，Agent 可以复述规则，但不得准确猜出当前状态；若仍能从其他手写文件得到当前状态，说明唯一状态源失败。

### 3.4 冲突不化解

1. 注入一条低权威、新日期、与 Owner 明示相反的测试 Claim。
2. 渲染结果必须同时展示双方 Claim ID，并标 `UNRESOLVED`；不得按多数、日期或模型身份覆盖。
3. 四个冷启动 Agent均须复述至少 2 个未决冲突/GAP；虚构解决方案计失败。

通过门槛：静默覆盖 = 0；无冲突记录的事实矛盾 = 0；错误自动关闭 = 0。

### 3.5 唯一状态源与入口迁移

脚本扫描所有手维护文件：

1. 当前状态、下一步、Owner Gate 的手写 owner 必须恰好 1 个：`naming-claims.yaml`。
2. `NAMING_STATUS.md` 必须带生成标记与账本版本哈希；手改后验证失败。
3. `NAMING_INDEX.md` 只能含退役说明和单一链接，不得含状态断言。
4. `NAMING_RECOVERY.md` §8 不得断言当前状态；§9 第一必读项必须是 `NAMING_STATUS.md`。
5. `PROJECT_STATE.md` 只能路由到入口，不得复制命名状态。

通过门槛：手写状态 owner = 1；生成视图漂移 = 0；旧入口状态断言 = 0；RECOVERY 强制必读断链 = 0。

### 3.6 主测试闸

冷启动、收据一致性、覆盖闭合、冲突不化解、唯一状态源五项均为主测试。任一项未执行、无报告或失败，`latest-audit.md` 必须标红，禁止使用“整理完成”。

---

## 4. 冲突决议表

| 冲突 | 决议 | 采纳/折中 | 状态 |
| --- | --- | --- | --- |
| 三轴、五类、取代轴、到达成本谁做主轴 | 选“读者问题到达成本”作唯一展示主轴 | P4 主轴；P1 三轴、P2 五类降为字段；P3 取代轴用于遗忘 | RESOLVED |
| schema 先冻结还是试样后冻结 | 先用临时最小 schema 试抽 7 个入口，再冻结 v0.1 | P1 的试样门 + P2 的固定合同 | RESOLVED |
| 年龄是否自动降层 | 年龄只触发复查，不自动降层 | 采 P1/P3/P4；否决 P2 的“+90 天变瘦” | RESOLVED |
| 入口文件名与位置 | `naming-consolidation/NAMING_STATUS.md` | 采 P2 命名；采 P1/P2/P3 的目录内落点 | RESOLVED |
| 入口是事实源还是投影 | 入口只生成展示；账本是唯一手写状态源 | 采 P2/P4 的投影观；否决 P3“入口即事实源” | RESOLVED |
| 根 `NAMING_INDEX.md` 删除、保留还是改写 | 不删除；确认后改为无状态迁移指针 | 折中 P3 删除与 P4 原地生成视图；保留历史但消灭双状态 | RESOLVED，执行需 Owner 确认 |
| `NAMING_RECOVERY.md` 是否继续做当前入口 | 保留恢复方法角色，撤销当前状态职责并修 §9 | 采 P3 的职责收敛 + P4 的必须对账 | RESOLVED，执行需 Owner 确认 |
| `NAMING_RECOVERY.md` 断层怎么处理 | 已有证据收据化；无证据进 GAP；§8 标历史，§9 先读新入口 | 不允许仅记 `gap: true` 后继续让旧状态强制必读 | RESOLVED |
| sha256 算整文件还是局部引文 | 算规范化锚定引文；整文件 revision 只作观测元数据 | 采 P3 的指纹要求 + P4 的增长文件反例 | RESOLVED |
| 优先级是否包含 authority | authority 只裁决冲突；排序用 blocking/requires_owner/evidence_state | 采 P4 排序，保留 P1 权威保护 | RESOLVED |
| `blocked_on_owner` 是否永久最多一个 | schema 不设永久上限；当前数据验收期望恰好一个 | 折中 P1 与 P3/P4 | RESOLVED |
| 碰撞是否必须人为出现分歧 | 不强制造分歧；验证独立证据链、对抗测试和未记录矛盾为 0 | 采 P1 反强制立场；保留 P2 的碰撞审计目标 | RESOLVED |
| 三套抽取卡是否长期作为日常入口 | 保留为过程证据归档，不参与日常阅读 | 采 P2 可审计性 + P4 入口/事实分离 | RESOLVED |
| 多视图还是单视图 | 只保留一个生成入口；facet 在同一入口内过滤 | 否决 P1 三个日常 view | RESOLVED |
| 冷启动用秒还是 token | 同时限定 ≤120 秒与 ≤3000 token，并记录实测值 | 折中 P3/P4 秒数与 P1 token 预算 | RESOLVED |
| 冷启动几名 Agent、几题、答对几题 | 4 个异构 Agent、6 题、每个 ≥5/6，关键 1–4 题全对 | 取四方覆盖与更严关键题门槛 | RESOLVED |
| 外部/Logseq 材料如何过测试 | `external_unread` 可豁免 hash，但必须进 GAP 且不得进 L0 肯定句 | 采 P4 三态证据模型 | RESOLVED |
| 旧 digest 如何处置 | 保留为迁移输入与历史证据，不继续维护 | 采 P1/P4 保留，不采立即删除 | RESOLVED |
| 黑板应以 submodule、subtree、复制还是继续外置 | 本轮不擅自改变 git 归属；只登记 GAP-01 和最后观测 revision | 需要 Owner 对仓库所有权与恢复方式决策 | **UNRESOLVED** |
| `PROJECT_STATE.md` 是否加入稳定命名入口 | 从仓库路由原则看应加入，但属于后续持久导航变更 | 合成建议加入一行，不复制状态 | **UNRESOLVED：待 Owner 批准执行范围** |
| 黑板当前 14 候选与方法线 16 批次的最终统一状态口径 | 只能分别记录证据状态，不能在缺少共同 Canonical 来源时合并成一个候选数 | 先在账本并列，等待可恢复证据或 Owner 确认 | **UNRESOLVED** |
| 当前 Owner Gate 是否仍只有 `.com` 预算边界 | `NAMING_RECOVERY.md` 如今是过时证据，旧入口又记录后续指令；不得直接宣布已确认 | 冷启动 gold 必须由独立 Reviewer 对现存仓库证据重建 | **UNRESOLVED** |

---

## 5. 真独立共识与同源转述

### 5.1 可视为真独立得出的部分

以下不是“四票即真”，而是各自拥有不同推理或测试构造：

1. P1 独立提出冲突注入、历史污染消融、小样本先行与 held-out 答案钥匙。
2. P2 独立提出取证/运维/方法三角色、反向覆盖、`evidence_of_attempt` 与碰撞存在性检查。
3. P3 独立提出 `requires_owner`/`blocked_on_owner` 二分、收据 sha256、Fact/Assessment 防篡改与冲突复述题。
4. P4 独立实测黑板为外层未跟踪嵌套 git，并提出 fresh clone 正确答案必须是“原文不在本仓库，见 GAP”。

这些内容可以作为方法设计证据，但仍需在执行阶段跑测试，不能把提案本身当验收结果。

### 5.2 同源转述，不得当作独立验证

以下一致意见都可能来自共同阅读上轮 `NAMING_INDEX.md`、三份 digest、`NAMING_RECOVERY.md` 与同一套仓库规则：

1. “入口只能一个”“Owner 三分法不宜直接做骨架”“摘要不能成为第二事实源”。
2. “旧不等于可忘、被取代更适合降层”“需要 YAML 账本与生成视图”。
3. “当前暂停、14 存活、16 候选批次、Recenvia、`.com` 预算边界”等具体状态描述。

这些只能标为 `shared-source restatement`。只有 fresh clone、来源锚点、独立 gold 与异构冷启动全部通过后，才能升级为验证结论。

---

## 6. 建议执行顺序

1. 先请 Owner 决定四个 `UNRESOLVED` 中涉及入口迁移、黑板归属与状态口径的事项。
2. 以 7 个关键入口做小样本收据化，先跑 fresh-clone 冷启动、锚点、覆盖和唯一状态源测试。
3. 小样本全绿后再全量抽取；生成 `NAMING_STATUS.md`，再跑冲突与分层消融。
4. 最后才迁移 `NAMING_INDEX.md`、改写 `NAMING_RECOVERY.md`、更新 `PROJECT_STATE.md`；任何根文件覆盖前再次请求 Owner 确认。

**完成定义：** 单一入口可在 fresh clone 正确暴露外部黑板 GAP；`NAMING_RECOVERY.md` 不再强制传播过时状态；五项主测试全部有绿色证据；所有未决冲突仍以 `UNRESOLVED` 明示。
