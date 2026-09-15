# IA 命名方法线 · 分层记忆摘要

> Document Role: historical_generated_view | Current-State Authority: none | Superseded-By: `NAMING_STATUS.md` | Migration: mirrors_pointer；不再断言当下状态。

> 作用：让新 Agent 快速定位 **Adaptive Naming Skill 及其全部记录**（#411 命名方法工作流，08-30~09-14 约 105 次命名提交）的当下状态、规则与可遗忘历史，不必逐个翻文件。
> 层级：**L0 当下状态 → L1 抽象概念与规则（带优先级 + 来源）→ L2 源文件地图 → L3 可遗忘 / 归档**。
> 生成方式：只读整理既有材料；未找到即标「缺口」，未编造。路径一律相对仓库根。

---

## L0 · 当下状态（最重要的结论，≤10 条）

1. **稳定入口与当前版本**：`02_Runtime/02_Tools/adaptive_naming/SKILL.md` 是 Naming Controller 的唯一稳定入口，当前版本 **v0.4.1**。v0.3.3 作为 job-level Controller baseline 已通过 #411 真实 Fit Test 回归（2026-09-11：13 exercised_pass / 3 not_triggered / 0 fail）。

2. **v0.4.1 唯一控制硬化 = Generation Capability Recovery Gate**：任何 `generate` 前必须恢复「生成能力包」并留下 Generation Contract；缺 `workflow_patterns` 或 `construction_portfolio` 一律不得生成。根源是 #411 反复出现的 `scheduler_bypass / method_underuse / construction_mode_collapse`——「状态恢复了，但真正生成时方法工具箱没恢复」。

3. **核心不变量（SKILL.md §3 共 23 条）最要紧的三组**：① `State Recovery ≠ Generation Capability Recovery`；② `Workflow Pattern ≠ Construction Operator`（「怎么组织工作」≠「怎么造词」）；③ `Value Model ≠ Name Job`、reality 只更新 feasibility、Owner 决定最终采用、单次候选胜负不改稳定 Skill。

4. **现实命名空间高度拥挤**：成熟 lexical/concept surface 的 exact `.com` 命中率极低——DELIVERY-008 的 11 项 advance 全部 0/11 可注册；RESCUE-001 变体 3/12、RESCUE-002 最终 0 survivor。结论不是「方法失败」，而是成熟语义表面的现实命名空间高度拥挤；因此转向 **Transformation Rescue / Territory Reset** 而非加严末端筛选。

5. **方法由来（genesis）**：prior-art 研究（Issue #407/#408）→ G0–G8 方法地图（9 份 Method Profile + 46 份 Task Packets + 5 份共用评估）→ Adaptive Naming v0.3.x（thin Controller + progressive disclosure）→ 2026-09-11 Goal Alignment Audit 找出外层缺口 → v0.4.0（Search Landscape / Workflow+Construction 双调度 / Runtime Adapter / Method Evolution Outer Loop）→ v0.4.1（生成能力恢复门）。**G0–G8 benchmark 本体已停用，只有提炼进 Adaptive Naming 的组件继续有效**。

6. **当前 delivery 状态（最新，2026-09-13 Owner 新指令之后）**：Owner 三条新指令——**注意力第一、全部既定筛选前置、先达标再优化**；形态规则 = 单词 / 连写专名（多词短语与短句移出审阅批次）。`organization-naming-411-owner-review-batch-001.zh-CN.md` 已交付 **16 个单词/连写候选**，其 exact `.com` 均已在 exposure 前观察为可直接注册（未购买），等待 Owner 用 `OK / 喜欢 / 不要` + 自然语言理由标记（这些标签即主观质量训练数据）。

7. **候选幸存状态**：唯一 preliminary internal survivor = **Recenvia**（RESCUE-001 产物，不升级、不展示）；历史 Owner-positive 参考 = **Merosophy**（可用但中文发音难）、**Multifinality**、**Coemera**（弱正向）。这些名称被 `prohibited_as_template_or_seed`，只作 comparison。

8. **两大未闭合方法缺口（已入 Experience Registry 为 hypothesis，未 promotion）**：**HYP-004**（Owner-visible morphotype 偏好探测，触发 = 形态偏好未知且影响搜索分配）与 **HYP-005**（正向参考抽象化为 latent virtues vs surface morphology + 批次泛化/多样性审计），针对 `INC-MORPHOTYPE-OVERFIT-003`（对 Merosophy 正反馈的形态过拟合）。

9. **证据纪律分支（state.yaml v85–v99）**：留痕合同 / 证据对账 / 程序防线 / 真实试行 / model-aware 语义验证合同一整条「证据 pilot」分支已沉淀在 `03_Evolution/01_Research/03_Tests/naming-evidence-pilot/`，但全程 `stable_skill_changed: false`、`winner: not_established`、`stable_promotion: false`——**未晋升稳定 Skill**。

10. **一处未对账断层（关键缺口）**：`NAMING_RECOVERY.md`（稳定恢复入口）仍停在「停止静默生成，等待 Owner 预算边界判断」（exact `.com` 二级市场预算 vs 低购置成本），**尚未收录 09-13 Owner 新指令与 16 候选批次**。恢复入口落后于最新交付指令，后继 Agent 若只读 NAMING_RECOVERY 会漏掉当前交付模式。

---

## L1 · 抽象概念与规则（带优先级 + 来源）

> 优先级三档：**硬约束**（违反即故障/不得执行）、**软偏好**（任务内可调、需 provenance）、**加分**（优秀方向，非及格门槛）。

### 硬约束

| # | 规则 | 来源 |
|---|---|---|
| H1 | **Generation Contract 前置于任何 generate**；缺 `workflow_patterns` 或 `construction_portfolio` 不得生成，不得从「补一批名字/generate N」直接跳进候选。 | `02_Runtime/02_Tools/adaptive_naming/SKILL.md` §7.4；`references/generation-capability-recovery-contract.md` §1/§3 |
| H2 | **State Recovery ≠ Generation Capability Recovery**：接管后只恢复「做到哪」不得生成，须同时恢复「怎么做」。 | `SKILL.md` §3-23；`NAMING_RECOVERY.md` §9 |
| H3 | exploration 默认 **≥3 个真正不同的 construction family**；换前缀/后缀/第二普通词不算不同 family。 | `generation-capability-recovery-contract.md` §3.1；`SKILL.md` §7.4 |
| H4 | **Owner-positive 名称只能抽象潜在品质**，禁作词根/后缀/音节/拼写/表面模板/seed。 | `NAMING_RECOVERY.md` §2；`generation-capability-recovery-contract.md` §3.1；`SKILL.md` §3-10 |
| H5 | **Reality negative claim 须有可审计查询合同**；单次空搜索结果不得写 `no_material_collision_found`，不得写绝对 `clear/available`。 | `references/reality-screening-contract.md` §2；`SKILL.md` §3-19/§14 |
| H6 | **Reality 只更新 feasibility**，不得因现实被占反向篡改 intrinsic quality。 | `reality-screening-contract.md` 核心原则；`SKILL.md` §3-14 |
| H7 | **硬约束须有 provenance**；搜索属性（词数/透明度/构词法）默认不是硬约束，无法回答「谁要求的、证据在哪」即默认非 hard。 | `SKILL.md` §3-5/§4.1 |
| H8 | **generation / reviewer isolation 必须诚实**；runtime 做不到真隔离就降级 claim（`best_effort_same_context`），不伪装 blind。 | `SKILL.md` §3-13/§10；`evals/regression-cases.yaml` REG-003/REG-019 |
| H9 | **稳定方法变更须 regression + rollback/supersede**；promotion 需 ≥2 独立 Naming Job 一致证据（或严重控制缺陷例外）。 | `SKILL.md` §18/§19；`references/adaptive-system-evolution-and-runtime.md` §7.3 |
| H10 | **单次候选胜负 / 单批失败不得直接改稳定 Skill**；先 export experience_candidate 进 Registry。 | `SKILL.md` §2 Level 3/§18 |
| H11 | **Workflow Pattern ≠ Construction Operator**；「怎么工作」与「怎么造词」两层不得混为「方法」。 | `SKILL.md` §3-8/§7；`prior-art-adoption-map.md` §1 |

### 软偏好

| # | 规则 | 来源 |
|---|---|---|
| S1 | #411 中 **simple natural compound 降预算**，不作主预算；若用 compound 至少一侧来自有辨识度 territory material。 | `generation-capability-recovery-contract.md` §5.1 |
| S2 | **pure sound-led opaque 路线降权**（personal/fantasy/consumer-app 风险），除非先有 Phonetic Character Brief。 | `generation-capability-recovery-contract.md` §6；`organization-naming-411-generation-regression-002.md` 结论 |
| S3 | transformation 默认 **strong prototype → bounded transformation**，不从弱 seed 做机械字母变体。 | `generation-capability-recovery-contract.md` §3.2；`SKILL.md` §7.4 |
| S4 | Owner preference 仅重复证据才成稳定 signal；early exploration 低影响、late convergence 可作 tie-break。 | `SKILL.md` §4.4；`adaptive-system-evolution-and-runtime.md` §6 |
| S5 | 现实筛查顺序 **先 identity 后 domain**；domain availability 不替代 identity/trademark 筛查，`unknown/error` 永不等于 `available`。 | `SKILL.md` §14；`reality-screening-contract.md` §5 |
| S6 | 现实撞名不把强原型价值归零，可开**有限 Transformation Rescue**（记录 seed/trigger/operators/预算/退出条件，每个变形重评）。 | `SKILL.md` §3-14/§12；`word-formation-strategies.md` §6 |
| S7 | **模块清单 ≠ 流程清单**：optional module 由 biggest unknown / trigger / expected decision value 激活，不做「完整性」机械全跑。 | `SKILL.md` §3-17/3-18/§6；`name-job-decision-and-research.md` §1 |
| S8 | 评价本身可被锚定；高价值决策用最小必要 blindness / independent first pass。 | `SKILL.md` §3-16/§13 |

### 加分

| # | 规则 | 来源 |
|---|---|---|
| B1 | **name-likeness / construction sophistication 是生成端问题**，不用「更严末端筛选」补救（反对 100→1 漏斗）。 | `generation-capability-recovery-contract.md` §5；`evals/generation-capability-recovery-regression.yaml` REG-GEN-006 |
| B2 | Owner-visible **形态多样性覆盖**（PREF-MORPHOTYPE-OPENNESS）→ 批次泛化/多样性审计（HYP-005，待 promotion）。 | `organization-naming-411-state.yaml` owner_preferences；`method-experience-registry.yaml` HYP-005 |
| B3 | 克制巧思 / 语义密度 / 成熟身份感（#411 任务内偏好，soft，非硬排序）。 | `organization-naming-411-owner-preferences.zh-CN.md` §1 |

---

## L2 · 源文件地图（路径 + 一句话 + 所属层）

### A. 稳定入口与 Skill 本体

| 路径 | 一句话 | 层 |
|---|---|---|
| `NAMING_RECOVERY.md` | 稳定恢复入口：接管规则、当前目标、生成端故障根因、v0.4.1、各交付/rescue 批次摘要。**注意：其 next_action 已落后于 09-13 Owner 指令**。 | L0 |
| `02_Runtime/02_Tools/adaptive_naming/SKILL.md` | Adaptive Naming Skill **v0.4.1 本体**：定位、三层自适应、23 条稳定不变量、最小核心状态、核心循环、控制缺陷清单、Owner Gate。 | L0+L1 |
| `03_Evolution/03_Decisions/project-generated-methods-standards.zh-CN.md` | 「项目自产方法/规范/标准/Skill」治理方向暂定记录（成熟度链 Experiment→Methodology→Specification→Standard；Skill 是方法论的可执行实现）。 | L1 治理背景 |

### B. references（按需加载的能力包）

| 路径 | 一句话 | 层 |
|---|---|---|
| `.../references/generation-capability-recovery-contract.md` | **v0.2** 生成能力恢复合同：Generation Contract 字段 + portfolio 默认规则 + Prototype→Transformation + mode-collapse 检查。 | L1 硬约束 |
| `.../references/word-formation-strategies.md` | **v0.3.1** 构词策略工具箱：direct/derived/coinage/transformation/territory 五族 + Rescue 合同。 | L1 |
| `.../references/adaptive-system-evolution-and-runtime.md` | **v0.4** 三层自适应 + Search Landscape + Runtime Adapter + Method Evolution Outer Loop 架构。 | L1 |
| `.../references/diagnosis-and-next-action.md` | **v0.3.1** 诊断层级（candidate/value/scheduler 等）+ if/then 决策规则 + 下一动作优先级。 | L1 |
| `.../references/mission-value-model-and-method-scheduler.md` | **v0.3.1** Mission/Value 解构 + Method Scheduler（strategy family / 状态 / exploration-exploitation / rescue）。 | L1 |
| `.../references/name-job-decision-and-research.md` | **v0.3.1** Name Job / Decision Criteria(4 角色) / Communication Load / Territory Research / Decision Hygiene / Validation / Naming Scope 等可选模块。 | L1 |
| `.../references/reality-screening-contract.md` | **v0.3.3** 现实身份初筛合同：Level-1/2、freshness recheck、false-negative 诊断、stop rule。 | L1 硬约束 |
| `.../references/prior-art-adoption-map.md` | **v0.4.0** G1–G8 → Adaptive Naming 采用图（直接采用/改造/IA 综合）+「IA 自己的 8 项综合」。 | L2（方法 genesis） |

### C. templates / evolution / evals

| 路径 | 一句话 | 层 |
|---|---|---|
| `.../templates/naming-state-template.yaml` | schema 0.4.0 完整状态模板（constraint/value/name-job/search/双调度/rescue/rounds 等全字段）。 | L1 |
| `.../evolution/method-experience-registry.yaml` | 跨任务经验登记：EXP-001~009 + HYP-001~005 + promotion policy（跨任务 vs 严重控制缺陷例外）。 | L1（方法演化） |
| `.../evolution/v0.3.3-to-v0.4.0-migration.md` | v0.3.3→v0.4.0 附加式迁移规则（不重初始化任务、不伪造历史字段）。 | L2 |
| `.../evals/README.md` + `regression-cases.yaml` | 行为回归套件 REG-001~021（控制行为，非命名质量 benchmark）。 | L1 |
| `.../evals/generation-capability-recovery-regression.yaml` | 聚焦回归 REG-GEN-001~006（Generation Contract/portfolio/prototype/sound-led/name-likeness）。 | L1 |
| `.../evals/regression-review-v0.3.3-2026-09-11.md` | v0.3.3 baseline 回归结论（13 pass / 0 fail），冻结 v0.3.3 作为 Fit-Test baseline。 | L3（历史） |

### D. #411 实测记录（`03_Evolution/01_Research/03_Tests/`）

| 路径 | 一句话 | 层 |
|---|---|---|
| `organization-naming-411-state.yaml` | 任务状态，snapshot 至 v99：主线约束/偏好/候选 + v85 状态恢复 + v86 证据对账 + v87 程序防线 + v88 真实试行 + v89-v99 model-aware 语义合同。 | L0（当前）+L2（版本链） |
| `organization-naming-411-process-review-v0.1.md` | 过程复盘：发生了什么（语义锚定/形态坍缩/商业门槛/Merosophy 过拟合）+ 改进建议 A–G + 证据等级修正 + 留痕试行。 | L2 |
| `organization-naming-411-owner-preferences.zh-CN.md` | 偏好证据摘要 + 使用边界（含 09-13 最新 Owner 指令与「禁止的过度推导」）。 | L0+L2 |
| `organization-naming-411-owner-review-batch-001.zh-CN.md` | **当前 16 个单词/连写候选批次**（Eachfold/Morrowrange/Elsehorizon…），等待 Owner 标签。 | L0 |
| `organization-naming-411-delivery-008-intrinsic-review.md` | v0.4.1 首批真实 production 本体审查（18 项 → 11 advance / 7 hold，0 reality 查询）。 | L2 |
| `organization-naming-411-generation-regression-001/002/003.md` | 三轮无现实成本生成回归：能力恢复 / prototype+phonetic brief / v0.4.1 入口 gate。 | L2 |
| `organization-naming-411-territory-reset-001.md` | territory 材料重置：ecotone / anabranch / commonplace-book / spolia 四块 concrete structural material。 | L2 |
| `organization-naming-411-delivery-{001..010}{,-screening}.json` | 各交付批次的 raw 候选 + screening 记录（001~007 为历史，008~010 为 v0.4.1）。 | L3 |
| `organization-naming-411-rescue-{001,002}{,-screening}.json` | Transformation Rescue 两支：001（Recenvia 存活）、002（0 survivor，诊断 rescue_low_yield）。 | L3 |

### E. prior art（`03_Evolution/01_Research/01_Prior_Art/Naming_Methods/`）

| 路径 | 一句话 | 层 |
|---|---|---|
| `naming-method-map-v0.1.zh-CN.md` | 第一层方法地图：G0–G8 路线分类 + 工作图 + 上下文隔离原则 + 证据边界。 | L2 |
| `naming-worker-conversation-plan-v0.1.zh-CN.md` | 方法→worker/conversation 拆分 + 共用评估 fan-out/denominator 规则（generation-quality vs feasible denominator）。 | L2/L3 |
| `adaptive-naming-goal-alignment-audit-v0.1.zh-CN.md` | **v0.3.3 vs 原目标对照**，找出 v0.4 缺口（P0-A 方法演化循环、P0-B Runtime Adapter、P1-A~E）。是 v0.4 设计的直接来源。 | L2（genesis 关键） |
| `method-g{0..8}-v0.1.zh-CN.md`（9 份） | 第二层 Method Profile（G0 IA baseline、G1 Lexicon、G2 Catchword、G3 Igor、G4 River+Wolf、G5 Siegel+Gale、G6 Tungsten、G7 NameStormers、G8 IA C1.0）。 | L3（已提炼进 Adaptive Naming） |
| `Task_Packets/**`（46 份 method-specific） | 第三层执行 Task Packet（可复用岗位说明书）。 | L3 |
| `Execution/**`（schema / vision / runtime-config / domain-availability + `Shared_Evaluation/e1-e5`） | 执行基础设施：Task Packet 统一字段、共用 Vision、领域可用性验证方法、5 个共用评估 Worker。 | L3 |

### F. 证据 pilot 与归档（本线后期支线）

| 路径 | 一句话 | 层 |
|---|---|---|
| `03_Evolution/01_Research/03_Tests/naming-evidence-pilot/**` | 留痕合同/校验器/程序防线/真实试行 + model-aware 实验（REAL-408、SELECT-408、SEM-408、selection-stability、semantic-validation-contract）。全部未晋升稳定 Skill。 | L3 |
| `03_Evolution/01_Research/03_Tests/archive/`（16 份 state-v*） | 历史 state 快照归档（含 v15~v32 等）。 | L3 |

### G. 边界 / 邻接（非本「IA 方法」线）

| 路径 | 说明 |
|---|---|
| `naming-blackboard/**` | 平行多智能体「黑板」协作（stage1/2/3 + decisions），是命名方法的另一条协作支线，非 Adaptive Naming Skill 记录；**属其他整理线负责**。 |

---

## L3 · 可遗忘 / 归档

> 原则：以下可淡忘具体内容，但保留路径与「已被提炼/已停用/未晋升」的结论；不删文件。

1. **G0–G8 benchmark 本体**：9 份 Method Profile + 46 份 Task Packets + 5 份共用评估 + Execution 基础设施。明确「不要恢复 G0–G8 benchmark」；只有 `prior-art-adoption-map.md` 记录的已提炼组件继续有效——故 benchmark 执行细节可遗忘，采用图不可忘。

2. **DELIVERY-001~007 的 300 项原始生成**：历史记录不改写，但具体候选与筛选可淡忘；只需记住其结论（Owner 反馈「不太行/小学生词汇」→ 生成方法优先于筛选）。

3. **archive/ 16 份历史 state 快照**（v15~v32 等）：历史版本链归档，仅在需要精确定位字段丢失点时按 SHA 回取。

4. **naming-evidence-pilot/model-aware 的 model-budget 实验**（REAL-408-001/003、SELECT-408-001/002、SEM-408-004/005/006、selection-stability、semantic-validation-contract）：全部 `winner: not_established`、`stable_skill_changed: false`、`stable_promotion: false`——是「方法重构支线」的探索证据，可归档为「已尝试、未晋升」，无需作为稳定规则。

5. **evals/regression-review-v0.3.3-2026-09-11.md**：v0.3.3 历史 baseline 回归记录，保留作历史证据，不再是当前通过证明。

6. **4 份历史 state YAML 解析错误**（v39/v43/v55/v58）：保留原文、不悄悄修复——它们是历史状态压缩丢字段的可复核证据。

7. **已降权/废弃路线**：① 纯 sound-led opaque（#411 当前降权）；② simple natural compound 承担主预算；③ classical/root-derived 单一路线接管整批；④ 从弱 seed 做低失真字母变体（「只为用过 operator」）。

---

## 关键缺口（未对账 / 未定位，非编造）

1. **恢复入口断层**：`NAMING_RECOVERY.md` 未收录 09-13 Owner 三条新指令（注意力第一 / 全部既定筛选前置 / 先达标再优化）与 16 候选批次，仍停在「等预算边界判断」。

2. **Owner 原始逐字发言大多未定位**：state 中 `owner_explicit` 多为 `reported_owner_direction` / `reconstructed`（见 `organization-naming-411-state.yaml` `state_recovery.known_gaps` 与 process-review §14/§16）；「语义密度 > 发音顺滑」仍标 `controller_inference_pending_validation`，原始理由未找到。

3. **历史运行证据链未恢复**：RND-130 的实际 Generator 输入、全量输出、逐阶段筛选、现实查询来源未定位（`capture_complete=false`，10 类缺口）；`generation_resume_readiness: false`。

4. **N143 记录矛盾未解决**：批次总结称七项 `.com`/`.org` 双可注册，而候选 N143 自标 `not_checked_in_this_snapshot`——不选边、不伪造。

5. **收购预算边界未定**：exact `.com` 二级市场预算区间（质量优先 vs 低购置成本优先）是 NAMING_RECOVERY 记录的唯一实质 Owner 待判项，与最新「先达标再优化」指令的关系未显式对账。
