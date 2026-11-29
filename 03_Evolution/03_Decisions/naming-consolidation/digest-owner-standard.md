# Owner 命名审核标准 · 分层速查（digest-owner-standard）

> Document Role: historical_generated_view | Current-State Authority: none | Superseded-By: `NAMING_STATUS.md` | Migration: mirrors_pointer；不再断言当下状态。

> 用途：把 Owner（一风）在 #411 反复「翻车 / 推翻」过程中积累的命名审核意见，收敛为一份带优先级、可快速查阅的固定标准。
> 汇总日期：2026-09-16 ｜ 执行：Agent（D3 · Owner 审核标准整理）｜ 性质：只读汇总，未生成名字、未替 Owner 发明任何偏好。
> 唯一依据：`naming-blackboard/preference-baseline.md`（360 行半成品汇总，2026-09-15）+ `OP / RB1 / process-review / SY` + Logseq 四页（只读参考）。
> ⚠️ 本文件是**汇总视图，不是第二事实源**。与 SY / NR / OP / Logseq 原文件冲突时，一律以原文件为准（AGENTS.md §4「Generated views 不是第二事实源」）。

## 来源代码表

| 代码 | 位置 |
|---|---|
| **L-偏好 / L-模型 / L-命名 / L-经验** | Logseq `pages/偏好.md` / `用户模型.md` / `命名协作.md` / `经验.md`（iCloud，只读） |
| **OP** | `03_Evolution/01_Research/03_Tests/organization-naming-411-owner-preferences.zh-CN.md` |
| **RB1** | `03_Evolution/01_Research/03_Tests/organization-naming-411-owner-review-batch-001.zh-CN.md` |
| **PR** | `03_Evolution/01_Research/03_Tests/organization-naming-411-process-review-v0.1.md` |
| **SY** | `03_Evolution/01_Research/03_Tests/organization-naming-411-state.yaml` |
| **NR** | `NAMING_RECOVERY.md` |
| **GC** | `02_Runtime/02_Tools/adaptive_naming/references/generation-capability-recovery-contract.md` |
| **SK** | `02_Runtime/02_Tools/adaptive_naming/SKILL.md` |
| **BB** | `naming-blackboard/`（README.md / decisions.md / step0/trademark-free-check.md） |

---

## L0 · 一句话

> **Owner 是唯一的主观质量裁判，Controller 只按已定位来源执行「硬拒绝 / 可权衡 / 加分」三档偏好——不另设标准、不泛化否定、不替 Owner 发明偏好，一切服务于「尽量减少对 Owner 注意力的占用」这一第一目标。**

### 读法（先读，否则下面所有条目会被误用）

1. **两个维度分开**：证据是否直接 ≠ 要求是否严格。Owner 亲口说的也可以是软偏好；旧 state 里 `confidence: high` 的 Agent 总结不自动成为权威原话（OP:9）。
2. **三档，不得混用**（OP:11–13）：硬拒绝只在已确认对象/情境/范围内执行；软偏好影响方向与同批比较、**不单独成为及格淘汰门槛**；加分项在可用基础上比惊喜/巧思/成熟感、**不得把 80/90 分追求偷换成及格要求**。档位不确定时保留原场景，不硬归类、不伪造权重。
3. **三类记录不得互相顶替**（OP:15）：Owner 认可 / 名称优秀 / 现实筛选通过 **分开记录**；旧认可不归零也不顶替未完成的现实筛选；一般评价、生成者意图、模型推测都不冒充 Owner 认可。
4. **主观质量由 Owner 决定**：`喜欢 / OK / 不要` + 自然语言理由就是训练标签，Controller 不另设「真正优秀」标准（NR:9、RB1:7）。
5. **禁止投票取平均**；评分标准与否决理由必须公共可审计（BB/decisions.md:12）。

---

## L1 · 硬边界（必须避免）

### A. 现实 / 商业硬约束（全部 `source_type: owner_explicit`）

| ID | 内容 | 来源 |
|---|---|---|
| HC-ORG-SCALE | 长期母组织（umbrella organization）尺度 | SY:19–31 |
| HC-RECOVERABILITY | 避免明显的高误读 / 听写分叉 | SY:19–31 |
| HC-COM-DOMAIN | exact `.com` 必须**可实际取得**；优先直接注册，现实可行时接受二级市场购买 | SY:19–31 |
| HC-TM-REGISTRABILITY | finalist 须对长期商业组织使用有良好商标注册前景；优先辖区 `[US, EU, CN, WIPO_Madrid]` | SY:19–31 |
| HC-ORG-SECONDARY | `.org` 是次要的，主要面向开源 / 公共利益项目 | SY:19–31 |

> 黑板转述版（「`.com` 必须可注册」）**较宽松，与上表冲突时以 SY 为准**（BB/README.md:10；见冲突 5）。

### B. Owner 明确拒绝的形态 / 模式

1. **多词短语 / 短句形态**：当前母组织 Owner-visible 候选**优先单词 / 连写专名**；关系短语、宣言式短句、双词组合、三词结构**不进入当前审阅批次**（RB1:3、RB1:32–34、NR:11）。此规则来自 Owner 直接指令，优先于先前 Controller 为形态多样性主动加入短语路线的决策；是**形态级筛选**，不把每个被移出名称记为审美拒绝，也不扩大为其他任务永久规则（RB1:3、RB1:34）。
2. **「词太简单、组合太简单、有『小学生想出来的词汇』感」**：旧单词/连写审阅批次整体「不太行」「不太像名称」（NR:17、GC:111–115）。
3. **矩阵拼接**：`Each / Common / Else / Many + trace / grain / arc / relay / …` 的机械拼接，是 DELIVERY-411-005 `construction_mode_collapse` 的直接证据（NR:29）。
4. **过长**：Transindividuality 明确过长（OP §2 H80）。
5. **古典词根单一路线接管整批**：`mero- / noe- / poie-` + 抽象后缀 + `X + learned-ending`，即 INC-MORPHOTYPE-OVERFIT-003（SY:47–55）。

### C. 撞名 / 商标否决记忆（免费初查，2026-09-15）

- 5 个存量候选**全部有撞名 / 近似商标，没有一个干净**（BB/step0/trademark-free-check.md）：Merosophy（moresophy GmbH 直接同名）、Recenvia（RECENIA / RECOVAIN）、Morrowrange（MOUNTAIN RANGE / ROWERANGE / MOLDRANGE）、Elsehorizon（EHORIZON / Horizon Robotics / 海尔 Horizon）、Coemera（COOMERA / Coomera Holiday Village）。
- 复用价值：这份表是「否决记忆」第一批条目——**下次生成时这些名字及其近似形式不再重复出现**（BB/step0/trademark-free-check.md:24）。
- **未做**：正式付费商标检索、精确「近似度」法律判断（留到候选收敛到 1–2 个时）（:19–20）。

### D. 生成端禁令

1. **Owner-positive 名称只允许抽象潜在品质，不得作为 Generator 的词根 / 后缀 / 音节 / 拼写 / 表面模板**（NR:21；SY:89–91 三条正向候选均标 `generation_use: prohibited_as_template_or_seed`）。
2. **禁止「先继续生成大量简单复合词 → 再新增一个更严格筛选器」**；name-likeness / construction sophistication 属于生成端问题，不是末端筛选补丁（GC:117、GC:121）。
3. **生成前必须先恢复生成能力包并创建 Generation Contract**；缺 workflow patterns 或 construction portfolio 时**不得生成**（NR:38）。生成前必读 5 项（NR:165–173），生成后现实查询前必须做 mode-collapse 8 项检查（GC:153–164）。
4. **高风险动作 = 付费商标检索 / 法律尽调、购买或注册域名、对外发布、合并分支或晋升稳定产物，必须 Owner 单独授权**（BB/decisions.md:26–31）。

### E. 使用纪律硬规则

1. **明确拒绝项不反复展示**；对某个名字的否定**不擅自扩大为整类语源、后缀或全部形态禁令**（OP:11）。
2. **三类记录不得互相顶替**（Owner 认可 / 名称优秀 / 现实筛选通过分开记录）（OP:15）。
3. **禁止投票取平均**；评分标准与否决理由公共可审计、不得私藏（BB/decisions.md:12）。

---

## L1 · 软偏好（可权衡，不一票否决）

| ID | 内容 | 来源 | 证据 |
|---|---|---|---|
| PREF-MEANING-FIRST | 意义与整体身份质量**高于**短小；值得时较长名称可接受 | SY:33–42 | high |
| PREF-EXPRESSION-STABLE-MODERN | 稳定、和谐、可靠；**可靠前提下的年轻感欢迎** | SY:33–42 | high |
| PREF-COMPACT-SPOKEN-RHYTHM | 过重视觉/口头负担是**真实负面**，但紧凑**不能替代意义** | SY:33–42 | high |
| PREF-MORPHOTYPE-OPENNESS | 保持广泛形态多样性；**无偏好证据时，任何单一命名架构不得主导 Owner-visible 探索** | SY:33–42 | high |
| PREF-NONPERSONAL-BRAND-IDENTITY | **个人名字式读感是 soft negative** | SY:33–42 | medium_high |
| PREF-CROSS-LANGUAGE-PRONOUNCEABILITY | 中文使用者应能合理发音，且**能从听写恢复** | SY:33–42 | high |
| PREF-MEMORY-SPOKEN | 尽可能好记；**短只是好记的一种手段**，音节希望稍短；**非权威硬标准** | OP §1（本轮直接） | 本轮 |
| PREF-VISUAL-CONTOUR | 字母高低轮廓整体有节奏，**少一些频繁上下交替**（暂称「字形轮廓节奏」） | OP §1（本轮直接） | 本轮 |

**已降级、按软偏好 / 待验证处理（不得当作硬排序或数值门槛）**：

- **PREF-SEMANTIC-DENSITY-OVER-PHONETIC-SMOOTHNESS**：语义结构与成熟品牌性格高于泛化自造词顺滑——`confidence: high` 但原始理由未定位，已降为 `controller_inference_pending_validation`，**不作硬排序、不为更密词源主动牺牲最低读写恢复性**（SY:42、SY:164–169、OP §2；见冲突 1）。
- **音节「2–3」**：历史 RND-024 后「2–3 音节」+ snapshot29 列为硬过滤 = 旧 Agent 方法安排；本轮 Owner 明确的非硬性说明优先，**不再直接继承该数值规则**（OP §2 末 :55；见冲突 4）。
- **展示数量**：最新指令 = 几十个全筛完成后**集中交付**，旧「5–8 个小批节奏」不得恢复（OP §2；见冲突 2）。

---

## L1 · 加分项（惊喜 / 巧思 / 成熟感）

**方向（只在可用基础上比较，不设及格门槛）**：

1. **克制巧思**：克制的、再看才发现意味的表达有吸引力；炫技式噱头没有（PREF-UNDERSTATED-CLEVERNESS，SY:33–42，high）。
2. **优秀三要素**：惊喜、巧思、成熟感（OP:13）。
3. **语义密度与成熟可品牌性**：作为「优秀」的加分方向，不作为及格条件（SY:42 已降级 + PR §1.6）。

**正向样例（全部 `generation_use: prohibited_as_template_or_seed`，只记抽象品质、不作模板）**：

| 名称 | Owner 反馈（记录字段原文） | 来源 |
|---|---|---|
| Merosophy（N130） | `strongest_current_coined_candidate_usable_but_chinese_pronunciation_is_difficult`；唯一 `owner_positive_commercial_candidates` | SY:84–89、SY:94 |
| Multifinality（N127） | `interesting_looks_good_feels_like_brand`（可接受；已有概念仍有完整品牌观感） | SY:91、OP §2 |
| Coemera（N135） | `slightly_better_than_average_but_worse_than_Merosophy`（弱正向） | SY:90、SY:95 |
| Morrowrange | NR:17 记为「明确正向例外」（顾虑：`morrow` 文学语体、`range` 较泛） | NR:17、RB1:24 |
| Elsehorizon | NR:17 记为「看起来也还行」（顾虑：诗意较强、可能像旅行/生活方式品牌） | NR:17、RB1:25 |

> ⚠️ **Recenvia 不是 Owner 正向样例**：它是 RESCUE-001 的「当前唯一 internal survivor」，原文明写「仍不是 Owner-ready 或法律 clearance」（NR:101）；现实筛选结论不得冒充 Owner 认可。

---

## L1 · 未解决冲突（原样列出，不得化解）

| # | 冲突 | 两侧证据 | 处理 |
|---|---|---|---|
| **1** | PREF-SEMANTIC-DENSITY-OVER-PHONETIC-SMOOTHNESS 的证据等级 | SY:42 标 `confidence: high`；**但** SY:164–169 `preference_correction` 标 `evidence_type: controller_inference_pending_validation`、`original_user_reason: not_located`、`historical_statement_preserved: true`、`allowed_use: reversible_hypothesis_not_hard_gate`；SY:505 重申「remains controller_inference_pending_validation」；OP §2 同 | 不作为硬排序；不为更密词源主动牺牲最低读写恢复性；当前无需让 Owner 重新答已可继续执行的问题（OP §2） |
| **2** | 展示数量 | SY:41 `PREF-BATCHED-OWNER-REVIEW` = 5–8；**但** OP §2 = 「历史为 5–8 个；最新已改为几十个全筛完成后集中交付」，且「旧小批节奏不得恢复」 | 最新 Owner 指令优先（OP:5）→ 用最新批量要求 |
| **3** | Morrowrange 的双重身份 | (a) NR:17 记为 Owner「明确正向例外」；(b) 它同时是 Owner 抱怨「词太简单、组合太简单、小学生想出来的词汇」所指的最清晰实例（两个高频英语词直接拼接） | 登记为未解决冲突；集群不得静默化解；无规则允许任何 Agent 在一条已记录的 Owner 反应之上做覆盖判断 |
| **4** | 音节数 | 历史 RND-024 后「2–3 音节」+ snapshot29 列为硬过滤；本轮 Owner 明确为非硬性（PREF-MEMORY-SPOKEN） | 不继承数值规则；保留为软偏好（OP §2 末） |
| **5** | 黑板 brief 与权威注册表不一致 | BB/README.md:10 转述为「`.com` 必须可注册」；SY:24 原文为「必须可实际取得；优先直接注册，现实可行时接受二级市场购买」 | 以 SY 为准；这是已实测的约束漂移（另见 `meta-decision/agent-qoder-verdict.md` 修正 5） |
| **6** | 自造词策略的归因 | 复盘记录商业可拥有性影响了自造/半自造路线预算 | 保留策略上下文，不推为「Owner 审美禁止全部现成词」；现实淘汰 ≠ 审美拒绝（OP §2） |

---

## L2 · 原文位置（Owner 原话在哪）

### GitHub Issue #411（`github.com/InteropAtlas/InteropAtlas/issues/411`）

| 内容 | 评论链接（issuecomment） |
|---|---|
| 本轮 Owner 原话及协作授权（OP §1） | [#5652364077](https://github.com/InteropAtlas/InteropAtlas/issues/411#issuecomment-5652364077) |
| 主线「注意力第一」 | [#5652314999](https://github.com/InteropAtlas/InteropAtlas/issues/411#issuecomment-5652314999) |
| 主线「全部既定筛选前置」 | [#5652287651](https://github.com/InteropAtlas/InteropAtlas/issues/411#issuecomment-5652287651) |
| 主线「先达标再优化」 | [#5652226777](https://github.com/InteropAtlas/InteropAtlas/issues/411#issuecomment-5652226777) |
| 暂停生成 + EXP-009/HYP-005 | [#5635800432](https://github.com/InteropAtlas/InteropAtlas/issues/411#issuecomment-5635800432) |
| v85 状态恢复授权 | [#5641934180](https://github.com/InteropAtlas/InteropAtlas/issues/411#issuecomment-5641934180) |
| v87「一次性完成修复与验证」授权 | [#5643048373](https://github.com/InteropAtlas/InteropAtlas/issues/411#issuecomment-5643048373) |

### Logseq 页（iCloud，只读参考，绝对不改）

| 页 | 贡献了哪些标准 |
|---|---|
| `偏好.md` | 信息偏好（单视角、全中文、总分总+树状、每层≤3、要点≤255字符/85中文）、格式偏好（markdown、`YYMMDD`、下划线）、流程偏好（三问定级、量化目标、先查轮子、验证执行）、协作偏好（→ `[[一风的AGENTS]]`） |
| `用户模型.md` | 价值观（时间/注意力/适应性/传播价值，其中**注意力**是唯一被逐字引用的 Owner 原话）；策略（Owner 只拍板、整批交付、可进化方法、可公共化）；当前状态（预算低成本优先、`.com` 主 `.org` 次、质量及格 B 优秀 A、用规模换质量） |
| `命名协作.md` | 治理协议（Owner 只对最终结果拍板、决策件翻译成直觉语言、高风险动作单独授权、禁止投票平均）；Step 0 审判结论（5 个存量 `.com`/`.org` 均未注册、三份审判分歧、「说≠写」教训）；结构性阻塞 C-TM / C-COM |
| `经验.md` | 智能体评估方式（压缩供养精力占比、最大化可达状态空间规模/多样性/可切换性）；`[[生命力的定义]]` 仅链接 |

### IA 文件（仓库内）

| 文件 | 承载的标准层 |
|---|---|
| `SY` state.yaml | 5 条硬约束（:19–31）、9 条 owner_preferences（:33–42）、INC-MORPHOTYPE-OVERFIT-003（:47–55）、候选 N130/N135/N127（:84–96）、preference_correction（:164–169、:505） |
| `OP` owner-preferences.zh-CN.md | 三档使用纪律（§1）、本轮 2 条直接偏好 + 精简正向提示（§1）、10 个历史主题证据分级 + 音节修正（§2） |
| `RB1` owner-review-batch-001.zh-CN.md | 16 个单词/连写候选、多词形态移出（:3、:32–34）、主观质量标签定义（:7） |
| `PR` process-review-v0.1.md | 失败机制复盘（§1）、证据等级修正（§14–18） |
| `NR` NAMING_RECOVERY.md | 生成端调度规则、禁止恢复清单、整体否定与例外 |
| `GC` generation-capability-recovery-contract.md | 生成契约 8 项检查、sound-led 先决条件 |
| `BB` naming-blackboard/ | 治理协议（decisions.md）、撞名否决记忆（step0/trademark-free-check.md）、宽松转述（README.md:10） |

---

## L3 · 缺口（明确标注，不编造）

1. **`[[一风的AGENTS]]` 具体条款**：L-偏好 只有链接（:70–71），内容未在本次来源中读到（preference-baseline §6）。
2. **多数旧偏好对应的 Owner 原话和完整情境未补齐**（OP §2「未补齐的证据」）。
3. **所有明确拒绝候选的完整清单不完整**（OP §2 同上）；当前只有整体否定 + 14 个成员 + 单项（Transindividuality 过长）等零散条目，并非「全量拒绝清单」。
4. **「及格 vs 优秀」的逐项界定缺失**：这些意见究竟面向及格还是优秀的逐项界定未找到（OP §2 同上）。
5. **PREF-VISUAL-CONTOUR 的具体候选视觉检查**：本轮只记录描述，未渲染任何具体候选（OP:24）。
6. **Owner 对 exact `.com` 二级市场预算边界的判断**：两个选项（质量优先/接受透明售后 vs 低购置成本优先）仍待 Owner 选择（NR:154–161）。
7. **L-模型「协作偏好：用规模换质量」的 Owner 原话出处未定位**（L-模型:26）。
8. **`[[生命力的定义]]` 内容未读到**（L-经验:74）。
9. **Owner 对 `agent-codebuddy` 等新增 Agent 的偏好**：全部来源未记录（preference-baseline §6）。
10. **撞名表是免费初查**：未做正式付费商标检索、未做精确「近似度」法律判断（BB/step0/trademark-free-check.md:19–20）。
11. **RND-130 证据链不完整**：原始输入、全量输出、逐阶段筛选、展示原文、查询来源均未定位（PR §14.1、§14.5、§17），结论是 partial_reconstruction，非完整重放。

> OP §2 原文限定：「当前不假定已完成『所有测试』的全量总结。继续处理具体候选时，只按可定位来源增补；没有新具体来源时不重复扫描全部历史。已确认拒绝与仅模型/现实筛选淘汰必须分开，避免误学偏好。」
