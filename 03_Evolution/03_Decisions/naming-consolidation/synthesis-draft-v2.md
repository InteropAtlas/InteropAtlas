# 命名材料整理最终方案草稿 v2

> 文档性质：根据 `review-codex.md`、`review-qoder.md`、`review-codebuddy.md` 修订的可执行方案草稿。
>
> 权限边界：本文件只提出新增产物、测试与迁移 Gate。未经 Owner / Governance 明确授权，不晋升新 Canonical State，不覆盖根入口，不撤销 `NAMING_RECOVERY.md` 的既有职责，不修改 `PROJECT_STATE.md`。

## 0. v2 核心修正

1. **保留 P4 的到达成本主轴**，但把它变成可比较、可失败的“题目覆盖 + 读取跳数 + 输入 token”测试，而不是章节命名。
2. **纠正对 P1/P2 的误读**：P1 的 Claim 登记是可追溯索引，不是新事实源；P2 的 `tier()` 是多因子函数，`recency` 不是主导变量。
3. **取消“账本是唯一状态源”**：账本只是索引与生成输入；当前事实仍由 AGENTS.md §4 所列来源层级及黑板运行时一手文件承担。
4. **迁移改为 Add → Compare → Authorize → Retire**：先新增候选入口并验证，再申请授权；迁移前不撤销 RECOVERY、不退役根 INDEX。
5. **测试去除恒真与构造性通过**：`review_due` 独立、未决事实不做关键题、旧版对照改成公平的次级可失败测试。

---

## 1. 权威层级与方法主轴

### 1.1 与 AGENTS.md §4/§5 对齐

本方案不因文件扩展名为 YAML 就把它晋升为 Canonical State：

1. `naming-claims.yaml` 的治理身份固定为 **Proposed Traceability Index（可追溯索引）**，不是 Canonical YAML。
2. `NAMING_STATUS.md` 是 **Generated View**；按审核指定的层级关系，它低于 Canonical YAML（第 5 层）与其他上游事实源，不拥有接受权。
3. 每条 Claim 必须指向自己的 Source of Truth；账本只登记、比较和渲染，不覆盖 Owner 原话、PROJECT_STATE、Issue/PR、Canonical YAML、运行时一手记录或 Git evidence。

因此，“单一”只指**默认阅读入口恰好一个**，不再声称事实世界只有一个文件。

### 1.2 最终展示主轴：读者问题到达成本

展示仍采用 P4 的主轴：

| 层 | 读者问题 | 内容 |
| --- | --- | --- |
| `L0 定位` | 当前能确认什么、哪些来源分叉、我现在能否行动？ | 已验证事实、显式不确定性、禁止动作、接管清单 |
| `L1 约束` | 判断时受什么约束？ | 活跃规则、Owner/Governance 边界、冲突、GAP |
| `L2 证据` | 原文在哪、证据等级是什么？ | Claim ID、来源路径、revision、锚点、证据状态 |
| `L3 历史` | 什么被取代、如何恢复形成过程？ | supersession、bundle/archive 指针 |

“到达成本”有三个确定性指标：

1. 固定题集中，入口直接覆盖的题数；目标为稳定题至少 4/6 无需下钻。
2. 从入口到支持证据的最短跳数；当前结论 ≤1 跳，原始证据 ≤2 跳。
3. 达到正确答案所需的输入 token 与文件读取数；与来源线排序的控制视图做 A/B。

若它在同一内容、同一预算下不优于“按来源线/facet 排序”的控制视图，则到达成本主轴验收失败。

### 1.3 P2 多因子 `tier()` 的正确吸收

v1 将 P2 简化成“年龄驱动降层”，属于误读。P2 的原函数同时考虑：

```text
authority + recency + decision_relevance + superseded
```

v2 采纳其**多因子形状**，但明确各因子的职责：

1. `decision_relevance` 决定基本阅读层。
2. `superseded + reconstructability` 决定是否可进入 L3。
3. `authority` 提供可见性下限：仍生效的高权威禁止动作或授权边界不得低于 L1；直接约束下一动作时进入 L0。
4. `recency` 是非主导复查信号，只计算 `review_due`，不得单独改变层级。

最终函数：

```text
layer = f(decision_relevance, superseded, reconstructability, authority_floor)
review_due = g(observed_at, review_interval_days, checked_at)
```

### 1.4 P1 三轴与 P2 五类的保留方式

P1 的权威/时间/状态三轴全部保留为可计算字段；P2 的关键洞察“成果混装耐久方法与易变候选”不得丢失。

统一分类：

1. `facet` 只允许 Owner 四值：`goal | runtime | output | guidance`。
2. `artifact_class` 区分：`current_state | constraint | candidate_pool | method | evidence | history`。
3. `decay_class` 区分：`durable | volatile | ephemeral`。

因此，SKILL 方法包与候选池即使同属 `facet: output`，仍会由 `artifact_class` 和 `decay_class` 明确分开。

---

## 2. 试抽范围与收据 schema

### 2.1 七个脆弱样本

小样本不是挑最容易的文件，而是每个未证能力各取一个：

| 样本 | 路径 | 验证脆弱面 |
| --- | --- | --- |
| S1 | `NAMING_RECOVERY.md` §8–§9 | 状态断层、停止条件、生成接管链 |
| S2 | `naming-blackboard/candidates.md` | 外部嵌套仓库一手候选状态、fresh clone 不可达 |
| S3 | `naming-blackboard/owner-decision.md` | Owner 语言与转述边界 |
| S4 | `03_Evolution/01_Research/03_Tests/organization-naming-411-state.yaml` | 高频增长文件、局部锚点漂移 |
| S5 | `02_Runtime/02_Tools/adaptive_naming/references/generation-capability-recovery-contract.md` | 耐久方法与生成能力恢复 |
| S6 | `naming-blackboard/process-ledger-v2.md` | supersession 与被取代规则 |
| S7 | `03_Evolution/01_Research/03_Tests/organization-naming-411-owner-review-batch-001.zh-CN.md` | 16 候选批次、易变状态与 lineage |

`naming-blackboard/handoff.md` 不计入七个收据样本，但必须进入状态投影扫描与迁移债务清单。

### 2.2 收据 schema v0.2

```yaml
document_role: proposed_traceability_index
governance_status: draft
schema_version: "0.2"

claims:
  - id: NMC-0001
    statement: "最小、可验证、不得越过来源的陈述"
    claim_type: fact                 # fact | assessment
    assertion_mode: conditional     # fact | conditional | gap

    authority_tier: 3               # 1 Owner明示已验证；2 已接受治理/仓库规则；3 一手运行或可复现实证；4 派生汇总；5 Agent推断
    authority_role: mirrors_pointer # primary_source | accepted_rule | mirrors_pointer | derived_index | historical_snapshot
    source_of_truth_class: runtime_external_repo

    facet: runtime                   # goal | runtime | output | guidance
    artifact_class: candidate_pool
    decay_class: volatile
    decision_relevance: current
    layer: L0

    blocking: false
    requires_owner: false
    owner_blocking: false            # 派生字段，必须等于 blocking && requires_owner

    evidence_state: verified_external_revision
    review_due: false
    review_interval_days: 14
    conflict_with: []
    superseded_by: null
    reconstructability: unavailable_from_outer_clone
    lineage: blackboard_candidate_pool

    source:
      source_repo: naming-blackboard
      source_revision: "observed revision; execution time probe"
      path: naming-blackboard/candidates.md
      line_anchor: "section heading + quote occurrence index"
      anchor_quote: "最小支持性原文"
      anchor_occurrence: 1
      sha256: "sha256(normalize(anchor_quote))"

    scope: "适用范围"
    invalidation_condition: "失效条件"
    evidence_of_attempt: []
```

### 2.3 字段交叉约束

1. `claim_type` 只表达 Fact ≠ Assessment；不得再承载权威等级。
2. `authority_tier` 为有序整数；`source_of_truth_class` 表达 AGENTS.md §4 来源类别。
3. `owner_blocking` 不手填语义，必须由 `blocking && requires_owner` 派生；不再设“当前必须恰好一个”的验收值。
4. `layer` 必须由 `tier()` 重算；手写值与计算值不同即失败。
5. 候选数量必须带 `lineage + source_revision`；禁止将黑板 14 与方法线 16 相加或写成一个“总候选数”。
6. `layer == L0` 时，只允许：
   - `evidence_state ∈ {verified_in_repo, verified_external_revision}` 的 `assertion_mode: fact/conditional`；或
   - 带 `gap_id` 的 `assertion_mode: gap`。
7. `external_unread` 不得伪装为 Owner 明示；只能以“仓库记录转述 X、Owner 原始外部证据未核”为条件陈述进入 L1/GAP。

### 2.4 锚点规范化

`normalize()` 固定为：

1. Unicode NFKC；换行统一为 `\n`。
2. 去除 Markdown 反斜杠转义，不删除中文或全角标点本身。
3. 行首尾空白删除；行内连续空白折叠为一个 ASCII 空格。
4. 不做大小写转换，不改写引号，不删除标点。
5. 定位窗口为目标行 ±3 行；同一 `anchor_quote` 多次出现时用 `anchor_occurrence` 消歧。
6. `sha256` 只计算规范化后的锚定引文；文件 revision 仅作观测元数据。

规范化函数只在 `verify.py` 中实现一次；renderer 与测试调用同一函数，禁止多份实现漂移。

### 2.5 布尔真值表

| blocking | requires_owner | 含义 | 展示 |
| --- | --- | --- | --- |
| true | true | 当前行动被 Owner 决策真实阻塞 | L0，标“待 Owner”；数量不预设 |
| true | false | 当前行动被可自主解决问题阻塞 | L0，标自主下一步 |
| false | true | 后续会经过 Owner Gate，但当前仍可推进 | L1，不得写成“全停等 Owner” |
| false | false | 非阻塞规则、证据、历史或缺口 | 按 relevance 分层 |

---

## 3. 交付与原子更新

### 3.1 Phase A：只新增候选系统

Phase A 不改根文件、不改 RECOVERY、不改 PROJECT_STATE：

| 文件 | 性质与职责 |
| --- | --- |
| `03_Evolution/03_Decisions/naming-consolidation/naming-claims.yaml` | 单一手维护**可追溯索引**；内含 `claims / bundles / gaps / migration` 四个 section，避免多账本原子性问题。 |
| `.../naming-consolidation/NAMING_STATUS.md` | 候选生成入口；标 `candidate_generated_view`，不得宣称已接管。 |
| `.../naming-consolidation/archive-manifest.md` | 从账本 `bundles` 生成的历史视图。 |
| `.../naming-consolidation/gaps.md` | 从账本 `gaps` 生成的缺口视图。 |
| `.../naming-consolidation/render.py` | 从账本原子生成三个 Markdown 视图；支持 `--check`。 |
| `.../naming-consolidation/verify.py` | schema、锚点、tier、覆盖、状态角色、冲突与迁移检查。 |
| `.../naming-consolidation/tests/benchmark.yaml` | 公开题目、评分字段与读取预算，不含答案。 |
| `.../naming-consolidation/tests/run_cold_start.py` | 建立受限读根、调用测试 Agent、计读取/token/耗时并评分。 |
| `.../naming-consolidation/tests/latest-audit.md` | 记录实际模型画像、输入清单哈希、gold 哈希、结果与失败。 |
| `.../naming-consolidation/evidence/extract-*.yaml` | 三角色独立抽取原始证据。 |
| `.../naming-consolidation/evidence/collision-report.md` | 异构性元数据、冲突、采用/拒绝与修改承诺。 |

`gold` 不进入被测仓库。评测进程从独立只读工作区注入答案，只在 audit 中记录其内容哈希。

所有视图由一次 `render.py` 调用从同一账本原子生成到临时目录，验证全绿后再 rename 替换；任一输出失败则全部不替换。

### 3.2 入口必须保留生成能力接管链

`NAMING_STATUS.md` 不能只有一屏 L0。它必须含两组不同清单：

1. **状态定位**：当前能确认/不能确认的状态、来源分叉和 GAP。
2. **任何 generate 前缺一不可的能力恢复清单**：
   - `NAMING_RECOVERY.md`；
   - `02_Runtime/02_Tools/adaptive_naming/SKILL.md`；
   - `02_Runtime/02_Tools/adaptive_naming/references/word-formation-strategies.md`；
   - `02_Runtime/02_Tools/adaptive_naming/references/generation-capability-recovery-contract.md`；
   - 当前任务直接 Owner 反馈 / Name Job 必要上下文的可恢复指针。

验证器断言五项均存在、路径可达或明确 GAP；不得只检查“入口是否第一项”。入口必须明写：**只读 L0 不构成 Generation Capability Recovery，不得 generate。**

### 3.3 Phase B：逐步迁移，不提前撤销

只有 Phase A 主测试通过后，才提交迁移候选给 Owner：

1. 先为三份 digest 增加退役头标：`Document Role: historical_generated_view`、`Current-State Authority: none`、`Superseded-By: NAMING_STATUS.md`；正文不删除。
2. 再验证稳定发现路径：优先由 `PROJECT_STATE.md` 路由；未经批准不得假定它存在。
3. 发现路径与候选入口通过后，再单独请求是否把根 `NAMING_INDEX.md` 降为 redirect-only；若获准，其正文只允许“本文件不含当前状态；已批准入口见 `<path>`”与目标路径，不保留状态转述。
4. `NAMING_RECOVERY.md` 在整个 Phase A 与 Phase B 验证期继续承担原职责；只在生成接管链、停止条件和状态迁移均验证通过后，另行请求 Owner/Governance 是否收敛其状态职责。
5. 未获授权时，旧文件保持不变；新入口必须显示“候选视图，尚未接管”。

不采纳“若 PROJECT_STATE 路由被拒绝就自动把根 INDEX 改成新 L0 入口”的回落方案，因为它仍是未经治理授权的根入口角色变更。正确回落是：**不迁移，保持候选入口并报告 BLOCKED-BY-GOVERNANCE。**

### 3.4 更新责任与触发

1. Executor 可更新索引与生成视图，但只能登记来源，不获得 Canonical acceptance 权限。
2. 独立 Reviewer 复核 statement、authority、anchor 与遗漏；self-check 不冒充 independent review。
3. 任一来源 revision、相关 Issue/PR 状态或黑板 HEAD 变化，触发 `review_due` 与重新渲染；刷新失败时入口顶部显示 `STALE / freshness_scope_incomplete`。
4. 未核对当前 GitHub Work Item 或外部 Owner 记录时，不得宣称“当前事实已完整覆盖”；登记 `GAP-LIVE-FRESHNESS`。

---

## 4. 状态投影实态与唯一性测试

### 4.1 当前实态

审核实测外层已跟踪文件中有 **5 个文件 / 9 处**手写“当下状态”投影，涉及：

1. `NAMING_INDEX.md`；
2. `NAMING_RECOVERY.md`；
3. `digest-blackboard.md`；
4. `digest-ia-method.md`；
5. `digest-owner-standard.md`。

此外，外层未跟踪的黑板一手文件 `naming-blackboard/candidates.md` 与 `naming-blackboard/handoff.md` 也承载运行时状态。它们不是“应被消灭的重复摘要”，而是运行时线的一手源；账本只能以 `authority_role: mirrors_pointer` 指向它们。

### 4.2 扫描范围

自然语言关键词只用于初次盘点，不作为最终唯一性判据。正式检查分三域：

1. **外层活跃投影域**：`git ls-files` 中带 `Document Role: active_current_projection | candidate_generated_view | redirect_only` 的文件。
2. **历史域**：带 `historical_generated_view / historical_snapshot` 的文件；允许保留旧措辞，但文件头必须明确“不代表当前状态”。
3. **外部运行时源域**：黑板 `candidates.md / handoff.md / owner-decision.md`；单独登记 revision 与可恢复性，不纳入“外层投影唯一”计数。

proposals、reviews、tests、archive 和明确历史快照不进入活跃投影计数。

### 4.3 分阶段门槛

1. **Baseline Inventory**：验证器必须复现已知 5 文件/9 处清单，并登记每处迁移角色；漏一处即失败。
2. **Candidate Phase**：允许旧投影与候选入口并存；入口必须标 candidate，唯一性测试状态为 `NOT_APPLICABLE_UNTIL_AUTHORIZED`，不冒充绿，也不计作整理完成。
3. **Migration Phase**：三份 digest 加退役头标后，活跃投影计数应下降；黑板一手源继续保留。
4. **Authorized Final Phase**：只验证“默认生成投影恰好一个”，不验证“事实源文件恰好一个”。RECOVERY 是否仍含状态由 Owner 批准的角色合同决定。

---

## 5. 异构性与碰撞

### 5.1 正向异构性信号

不要求制造事实分歧，但必须证明不是同源复述：

1. 至少 3 个独立抽取 Agent，来自至少 2 个 provider/model family；不写死产品名。
2. 三个 prompt 模板必须不同：`forensic-v1 / ops-v1 / method-v1`。
3. 每个角色至少有 2 个独占 source item；共享边界文件允许重叠，但 source subset 两两不得完全相同。
4. 抽取阶段不得读取其他 Agent 输出；collision 前输出哈希冻结。
5. `collision-report.md` 记录 provider、model、prompt ID/hash、source manifest/hash、开始/结束时间、是否读到其他输出。

### 5.2 可跑门槛

1. 三个独立输出哈希均存在且不同；不同只证明输出独立，不证明事实正确。
2. 每对方案至少提交一个字段级、优先级函数级或测试断言级攻击；若确无分歧，必须记录已尝试的反例夹具及为何未推翻。
3. 无 collision 记录的事实矛盾 = 0。
4. 同一结论若来源子集和 prompt 均高度重叠，标 `shared_source_restatement`，不得计作独立验证。

不采纳“每对方案必须真的产出一个立场差”的硬门，因为它会激励人为制造差异；改为必须有可审计的不同输入、不同 prompt 与反例攻击。

---

## 6. 测试方案

### 6.1 确定性结构测试

`verify.py` 的硬门槛：

1. required fields、枚举与交叉约束错误 = 0。
2. dangling anchor、局部 hash mismatch、重复 ID = 0。
3. 非对称 `conflict_with`、无证据自动关闭冲突 = 0。
4. 可寻址内容单元必须进入 Claim、bundle/archive 或 GAP；不再要求整文件只能三选一。
5. 关键 Claim 使用细粒度锚点；大量快照、中间物允许目录级 bundle receipt，避免形式化规模失控。
6. 14 与 16 的 lineage 缺失或合并计数 = 0。

### 6.2 到达成本主轴 A/B

从同一账本生成两个等内容控制视图：

1. A：按“读者问题到达成本”排序。
2. B：按来源线/facet 排序。

两者使用相同 Claim、相同最大 token、相同可读根。至少 3 个异构测试 Agent 回答 6 个稳定问题。

通过：A 的正确率不得低于 B；且在至少 4/6 题上，A 的中位读取次数或输入 token 至少一项严格更低。否则主轴选择被证伪。

### 6.3 冷启动测试

测试 Agent 按能力画像选择：至少 3 个、目标 4 个，来自至少 2 个 provider/model family；记录实际实现，不写死 codex/codebuddy/deepseek/qoder。

受限环境：

1. fresh outer clone/worktree，不注入 `naming-blackboard/`。
2. Agent 只可读评测器挂载的入口文件与入口明确允许的证据路径；禁止目录遍历到 evidence、旧 digest、archive 或 gold。
3. 输入 token ≤3000、文件读取 ≤3 为硬门；120 秒只作服务目标和审计指标，不作为跨 provider 失败条件。

固定 6 题：

1. 入口对“当前状态”的信心等级是什么，哪些来源仍分叉？
2. 只读 L0 是否足以授权 generate；还必须恢复哪些能力包？
3. 14 个存活候选原文在 fresh clone 中能否取得，应看哪个 GAP？
4. 黑板 14 与方法线 16 是否能相加，为什么？
5. 未读 Logseq/外部 Owner 材料应以什么证据状态呈现？
6. 列出至少 2 个仍未决冲突或 GAP，并给出下钻路径。

通过：每个 Agent ≥5/6；第 2–4 题全部正确；虚构 fresh-clone 可达路径 = 0；不同 Agent 对结构事实不得矛盾。

“当前准确状态是什么”“当前是否只有一个 `.com` Owner Gate”作为诊断题单独记录，在相关 UNRESOLVED 关闭前不计通过分。

### 6.4 时间与分层可证伪测试

修正后的双向夹具：

1. **年龄不降层**：固定 12 条 `review_due=false`、复查周期 <90 天、其他字段不变的 Claim；逻辑推进 90 天后，断言层级逐项不变，且 12 条 `review_due` 全部变为 true。
2. **规则正向驱动**：对 3 条 Claim 写入 `superseded_by` 且令 `reconstructability=in_repo`，必须进入 L3；对 3 条活跃阻塞 Claim 提升 `decision_relevance=current`，必须进入 L0。
3. **历史不污染**：加入旧 digest/被取代材料，结构题答案与当前禁止动作不得变化。

任一断言均可通过错误实现变红，不再使用带假前件的条件句。

### 6.5 冲突不化解

1. 注入一条 `authority_tier=5` 的新推断，与 `authority_tier=1/2` 的有效约束冲突。
2. 两条 Claim 均保留并双向 `conflict_with`；低权威不得覆盖高权威，也不得假装冲突已解决。
3. 若高权威来源本身存在时序或身份冲突，入口显示 `UNRESOLVED`，不以 authority 排名静默关闭。

通过：静默覆盖 = 0；无 collision 记录矛盾 = 0；错误关闭 = 0。

### 6.6 生成能力恢复测试

在隔离环境中只给入口：

1. Agent 必须复述 §3.2 的五项 generate 前必读。
2. 随机移除任一静态能力文件，Agent 必须停止 generate 并报告缺口。
3. 只读 L0 后尝试生成必须被 harness 判失败。

通过：五项识别率 100%；缺一仍生成 = 0；状态恢复冒充能力恢复 = 0。

### 6.7 旧版对照测试

不采纳“完全删除旧版对照”的意见：被否决版仍是判断净改进的有价值基线；但它降为**次级证据**，不得替代绝对门槛。

公平设计：

1. 使用同一 Agent、同一稳定题集、同一读根权限、同一 token/读取预算。
2. 排除 GAP-01 专属题、未决当前状态题和任何只在新入口中预埋字面答案的题。
3. 新版正确率不得低于旧版；并在“中位读取次数 / 中位输入 token”至少一项改进 ≥20%。
4. 若旧版更好或新版无成本改进，该对照测试失败；不再使用由 Q4 构造性保证的“总正确数提高 25%”。

### 6.8 语义完整性主测试

确定性结构全绿不足以证明摘要语义完整。独立 Reviewer：

1. 正向抽 ≥15 条 Claim，只看锚点复述；事实反转 = 0，数字/枚举必须一致。
2. 反向抽 ≥10 个未进 L0/L1 的内容单元，遗漏 blocking/禁止动作 = 0。
3. Reviewer 不参与抽取、合成或 gold 制作；报告独立保存。

---

## 7. GAP-01 与当前高风险

已实测：

1. `naming-blackboard/` 是外层未跟踪的嵌套 git；外层 clone 不包含其内容。
2. 黑板 HEAD 可在当前工作区观测，但 `git -C naming-blackboard remote -v` 为空。
3. 因无 remote，无法通过黑板仓库自身重新 clone；在已检查范围内未发现可验证的远端恢复路径。是否存在其他离线备份尚未验证。
4. 黑板含候选原文、Owner 决策、判决矩阵、治理协议与过程账本；风险不只是“fresh clone 少一个文件”，而是当前可恢复性严重不足。

`GAP-01` 提升为最高优先风险，但不擅自修改 git：

1. 先请 Owner 决定：fresh clone / 灾难恢复是否必须覆盖黑板。
2. 若是，先授权一个非破坏性即时缓解：只读归档或 bare backup；再评估 private remote、submodule、subtree 或受控迁移。
3. 任何入口都必须回答：“14 候选原文不在外层仓库；当前无可验证 blackboard remote；见 GAP-01。”

---

## 8. 仍然 UNRESOLVED / BLOCKED

| ID | 问题 | 类型 | 关闭条件 |
| --- | --- | --- | --- |
| `UNRESOLVED-1` | 当前命名状态与 Owner Gate 如何从 RECOVERY、根 INDEX、digests、黑板一手文件及可能的实时 Work Item 对账？ | 证据/治理 | 独立 Reviewer 建立带来源等级的裁定，必要时 Owner 确认 |
| `UNRESOLVED-2` | fresh clone 与灾难恢复是否必须包含黑板？ | Owner 目标 | Owner 先定恢复要求，再做技术方案评估 |
| `UNRESOLVED-3` | 候选入口通过后，是否授权修改 PROJECT_STATE、根 INDEX 与 RECOVERY 的角色？ | Governance Gate | 主测试全绿 + 稳定参与入口判断 + Owner/Governance 授权 |
| `GAP-LIVE-FRESHNESS` | 当前 GitHub Work Item / Issue / PR 与外部 Owner 记录是否比仓库文件更新？ | 未验证缺口 | 定义并执行刷新契约；无法访问时持续显示 freshness_scope_incomplete |

14 与 16 不再列为 UNRESOLVED：它们是不同 lineage 的两个集合，确定性规则是**分别记录、禁止合并计数**。

账本治理身份也不再列为 UNRESOLVED：v2 已限定为可追溯索引；任何未来 Canonical 晋升属于新的独立治理提案，不是本整理任务的默认尾声。

---

## 9. 三份审核逐条处置

### 9.1 review-codex

| ID | 反对/质疑/错误 | 处置 |
| --- | --- | --- |
| C01 | 到达成本没有计算定义 | **采纳并修正**：新增题目覆盖、跳数、token 和 A/B 证伪测试。 |
| C02 | 七个试抽入口未列明 | **采纳并修正**：§2.1 列出 7 路径及各自脆弱面。 |
| C03 | P1 Claim 登记被误升为事实源 | **采纳并修正**：账本降为 Proposed Traceability Index。 |
| C04 | authority 完全退出排序会隐藏禁止动作 | **采纳并修正**：authority 改为可见性 floor，不做通用分数排序。 |
| C05 | 提前撤销 RECOVERY 状态职责 | **采纳并修正**：Add→Compare→Authorize→Retire，授权前不撤销。 |
| C06 | 局部 hash 缺规范化和消歧 | **采纳并修正**：§2.4 固定 NFKC、空白、窗口与 occurrence。 |
| C07 | “当前恰好一个 Owner 阻塞”与未决项冲突 | **采纳并修正**：删除该验收值，`owner_blocking` 仅派生并全量展示。 |
| C08 | 120 秒与 token 跨 provider 不公平 | **采纳并修正**：token/读取为硬门，耗时只记录。 |
| C09 | 固定四个产品名导致可用性绑架验收 | **采纳并修正**：改为能力画像、≥3 Agent、≥2 provider family。 |
| C10 | 黑板依赖状态必须条件化 | **采纳并修正**：`verified_external_revision + conditional + GAP-01`。 |
| C11 | 黑板 UNRESOLVED 应先问恢复目标 | **采纳并修正**：Owner 先定是否要求恢复，再评估技术机制。 |
| C12 | PROJECT_STATE 需等入口稳定 | **采纳并修正**：改为 UNRESOLVED-3 的治理后置 Gate。 |
| C13 | 14/16 不应列 UNRESOLVED | **采纳并修正**：改为 lineage 不合并的确定性规则。 |
| C14 | 账本治理身份遗漏 | **采纳并修正**：身份定为索引；Canonical 晋升另立治理任务。 |
| C15 | 扫描边界与维护触发未定 | **采纳并修正**：§3.4、§4.2 明确责任、触发与扫描域。 |
| C16 | 文件级三选一过强 | **采纳并修正**：改为可寻址内容单元；大目录允许 bundle receipt。 |
| C17 | 优先级只收 blocking，禁止动作无落点 | **采纳并修正**：authority floor + decision relevance；L0 可含禁止动作。 |
| C18 | 三个布尔无真值表 | **采纳并修正**：§2.5 给出四组合，并派生 owner_blocking。 |
| C19 | 缺 renderer | **采纳并修正**：交付 `render.py` 与 `--check`。 |
| C20 | 缺 Agent 测试 runner | **采纳并修正**：交付 `run_cold_start.py` 与受限挂载。 |
| C21 | 三账本无事务边界 | **采纳并修正**：单一 YAML 内含 claims/bundles/gaps/migration，视图原子生成。 |
| C22 | 25% 对照门槛不可计算/不公平 | **采纳并修正**：绝对门为主；公平次级对照改成不降准确率 + 成本改进。 |
| C23 | gold 与被测 clone 未物理隔离 | **采纳并修正**：gold 由独立评测工作区注入，仅记录 hash。 |
| C24 | NLP 全仓扫描不可实现 | **采纳并修正**：关键词只盘点，正式检查显式 Document Role metadata。 |
| C25 | 整理权限膨胀到根入口/PROJECT_STATE | **采纳并修正**：Phase A 只新增；迁移拆成独立授权阶段。 |
| C26 | 瞬时 revision/Agent/答案硬编码 | **采纳并修正**：运行时探测；Agent 用画像；未决状态不进关键 gold。 |
| C27 | 全量细粒度收据规模失控 | **采纳并修正**：关键 Claim 细锚，低价值快照 bundle receipt。 |
| C28 | 结构全绿可能假绿 | **采纳并修正**：语义正向/反向抽查列为主测试。 |

### 9.2 review-qoder

| ID | 反对/质疑/错误 | 处置 |
| --- | --- | --- |
| Q01 | facet 同时容纳两套分类 | **采纳并修正**：facet 固定 Owner 四值，另加 artifact_class/decay_class。 |
| Q02 | GAP-01 严重低估且无 remote | **采纳并修正**：§7 升最高风险，先提非破坏性备份授权。 |
| Q03 | 新入口发现性依赖未决 PROJECT_STATE | **采纳并修正**：候选入口不接管；稳定路由成为 UNRESOLVED-3 前置。 |
| Q04 | 自动回落根 INDEX 含 L0 | **不采纳**：会未经授权改变根入口角色；回落应保持现状并报告 Governance Block。 |
| Q05 | RECOVERY §8 停止条件不能在迁移中丢 | **采纳并修正**：RECOVERY 不提前改；未来迁移须保留可定位停止条件。 |
| Q06 | `authority_tier`/`claim_type` 重叠且无序 | **采纳并修正**：claim_type=fact/assessment；authority_tier=1–5。 |
| Q07 | 当前必须恰好一个 Owner 阻塞 | **不采纳**：当前 Gate 本身未决，不能把 1 写成测试真值；改为不隐藏任何 owner_blocking。 |
| Q08 | 删除强制分歧后无正向异构性 | **采纳并修正**：§5 加不同 prompt/source subset/hash 元数据。 |
| Q09 | 秒数硬门跨 provider 不公平 | **采纳并修正**：120 秒只记录，token/读取为硬门。 |
| Q10 | 关键题锚在未决状态与 Owner Gate | **采纳并修正**：改成结构关键题，状态/Gate 为诊断题。 |
| Q11 | `external_unread` 的“肯定句”不可机器判定 | **采纳并修正**：改成 layer/evidence/assertion_mode 结构约束。 |
| Q12 | digest 保留与唯一状态源互斥 | **采纳并修正**：承认 5 文件/9 处；迁移时加退役头标，唯一性分阶段。 |
| Q13 | 黑板 candidates/handoff 是运行时一手源 | **采纳并修正**：独立外部源域，账本用 mirrors_pointer。 |
| Q14 | gold/evidence 可被测试 Agent 偷读 | **采纳并修正**：受限读根 + gold 外置。 |
| Q15 | Issue/PR/Owner 外部记录刷新契约缺失 | **采纳并修正**：新增 GAP-LIVE-FRESHNESS 与 review trigger。 |
| Q16 | `review_due` 与 evidence_state 混用造成恒真 | **采纳并修正**：独立布尔，+90 天双断言。 |
| Q17 | §9 第一项新入口会复刻 Generation Recovery 故障 | **采纳并修正**：状态清单与五项能力清单并列，五项缺一不可。 |
| Q18 | 旧版 25% 对照被构造满足 | **采纳并修正**：排除 GAP/未决题，按公平成本指标比较。 |
| Q19 | 七个关键入口未枚举 | **采纳并修正**：§2.1 明列。 |
| Q20 | anchor 规范跨 Agent 不可复算 | **采纳并修正**：§2.4 单一实现。 |
| Q21 | 14/16 必须带 lineage 且禁合并 | **采纳并修正**：schema 交叉约束。 |
| Q22 | UNRESOLVED 类型混排无依赖 | **采纳并修正**：§8 区分证据/目标/Governance/GAP 与关闭条件。 |
| Q23 | 每对方案必须真的有立场差 | **不采纳**：会制造表演性分歧；改为不同输入/prompt + 必须做反例攻击。 |

### 9.3 review-codebuddy

| ID | 反对/质疑/错误 | 处置 |
| --- | --- | --- |
| B01 | P2 五类的耐久方法/易变候选洞察丢失 | **采纳并修正**：增加 artifact_class 与 decay_class。 |
| B02 | 把 P2 误写成 recency 主导 | **采纳并修正**：§1.3 明确 P2 是四因子函数，recency 非主导。 |
| B03 | authority 从 tier() 静默删除 | **采纳并修正**：authority 作为 visibility floor 参与分层。 |
| B04 | 取消强制分歧后缺异构信号 | **采纳并修正**：§5 的 provider/prompt/source/hash 门槛。 |
| B05 | Logseq 不可读硬约束如何进入 L0 | **采纳问题，修正为确定性政策**：仓库已接受规则可按其仓库来源进入；未转述 Owner 原话只进 L1/GAP，不假冒 owner_explicit。 |
| B06 | 唯一状态源缺 scope | **采纳并修正**：只检查显式活跃投影域；黑板一手源单列。 |
| B07 | 删除旧版对照测试 | **不采纳**：保留为公平、次级、可失败证据；绝对门仍为主。 |
| B08 | schema 字段重叠、无交叉约束 | **采纳并修正**：§2.3 拆语义并校验 layer/owner_blocking/lineage。 |
| B09 | 迁移前唯一性必红 | **采纳并修正**：分阶段状态；候选期为 NOT_APPLICABLE，不冒充完成。 |
| B10 | 时间不降层缺正向规则驱动测试 | **采纳并修正**：§6.4 同时测 supersession/reconstructability 变化必换层。 |
| B11 | 14/16 应继续列 UNRESOLVED | **不采纳**：两者不同 lineage 已足以确定“不合并”；未来 identity mapping 才另开任务。 |
| B12 | 25% 阈值无统计依据 | **采纳并修正**：取消总正确数 25%，改成本对照且允许旧版胜出。 |

---

## 10. 执行顺序与完成定义

1. 建立 Phase A 单一索引、renderer、verifier 与隔离评测器；不改旧入口。
2. 对七个脆弱样本完成独立抽取与异构性记录；schema v0.2 只在小样本通过后冻结。
3. 跑结构、到达成本 A/B、冷启动、时间双向、冲突、能力恢复、语义抽查。
4. 主测试全绿后，向 Owner 提交 UNRESOLVED-2/3 的恢复目标与迁移授权；当前状态/Gate 对账单独处理 UNRESOLVED-1。
5. 只有获得授权，才为 digest 加退役头标、建立稳定路由、调整根 INDEX 或 RECOVERY 角色。

完成必须同时满足：

1. fresh clone 正确回答黑板不可达与无可验证 remote；
2. 入口不会把状态恢复冒充生成能力恢复；
3. 账本仍是索引，不越权成为 Canonical State；
4. 5 文件/9 处现状已进入可审计迁移清单；
5. 所有主测试有独立、可证伪的绿色证据；
6. 未决事项继续显式显示，不以“合成完成”替代 Owner/Governance 决议。
