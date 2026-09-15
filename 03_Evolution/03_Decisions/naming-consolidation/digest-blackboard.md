# 命名黑板整合摘要（digest-blackboard）

> Document Role: historical_generated_view | Current-State Authority: none | Superseded-By: `NAMING_STATUS.md` | Migration: mirrors_pointer；不再断言当下状态。

> 整理对象：`naming-blackboard/`（独立 git 仓库，多 Agent 协作命名，09-15~16）
> 整理性质：只读汇总，不修改任何原文件。找不到的标「缺口」，不编造。
> 分层记忆：L0 当下状态 → L1 抽象概念与规则 → L2 源文件地图 → L3 可遗忘/归档。
> 文件数：43 个（任务简报称 44，差 1，疑为口径差异，未发现第 44 个非 .git 文件）。

---

## L0 · 当下状态（当前结论，≤10 条）

1. **方案已定（三阶段 + 审判取代打分）**：不盲目生成，先审存量、不够再生成。三份 stage3 合成独立收敛到同一第一步「零生成存量审判（ZG-0）」，方法名分别为 codex「可决策身份培育法」、deepseek「假说实验室」、qoder「定标法 CWP」。审判（未来文件 + 故障注入 + 解释依赖 + 冷启动）取代加权打分，Owner gate 直觉拍板，禁止投票取平均。来源：`stage3/*`、`decisions.md`、`trial/README.md`。

2. **存量审判 5 全撞名（免费初查）**：Merosophy / Morrowrange / Elsehorizon / Coemera / Recenvia 5 个历史 Owner 正向候选，免费撞名初查全部命中同名/近似商标（Merosophy 直接同名 `moresophy GmbH` 最严重），判「废」。来源：`step0/trademark-free-check.md`。

3. **存量审判结论分裂（且执行了两遍）**：`step0/` 4 份 + `trial/` 3 份复审，对 5 存量候选给出互异结论。`trial/` 复审更严：qoder 判 Merosophy 存活、其余 4 致命；codex 判 Merosophy/Coemera 致命、Morrowrange/Elsehorizon 存活、Recenvia 可修复；deepseek 独立重审居中。关键横切发现 X3：Morrowrange 同时是 Owner「明确正向例外」与「小学生想出来的词汇」抱怨的最清晰实例 = 未解决溯源冲突。来源：`step0/*-trial.md`、`trial/agent-{codex,deepseek,qoder}-trial.md`。

4. **定向生成 35**：`gen/` 3 批异构 Agent 各一批——codex 13（制度型×词源构造 v2）、codebuddy 12（世界型×声音构造 v2）、qoder 10（循环型×隐喻构造）。v1 曾组内塌缩（codebuddy 14/14 同一 `x/z/q 中缀 + -ra/-la/-tor` 模板），Delta 005 后 v2 修复。来源：`gen/*`、`process-ledger-v2.md`。

5. **审判后存活 14**：35 候选经 2 方交叉审判（任一方判「致命」即出局，不取平均）。存活 14 = 5 强存活（至少一方判「存活」：Koinedra / Lokafide / Civamana / Velmunda / Remeatus）+ 9 弱存活（双方仅「可修复」：Pactelos / Amasodal / Coenomos / Nomacura / Lammasland / Lampadrome / Coppicewood / Catadrome / Seralhold）。出局 21。来源：`trial/synthesis-threeway.md`、`candidates.md`。

6. **候选池（已暂停，待 Owner）**：14 存活分两梯队（5 强 + 9 弱）写成直觉语言决策件，Owner 只标「OK / 喜欢 / 不要」。Owner 2026-09-16「这批还行」→ 存入候选池 → **暂停**。来源：`candidates.md`、`owner-decision.md`、`handoff.md`。

7. **两条硬边界（「存活」≠ 可用）**：① 商标注册库 HC-TM-REGISTRABILITY（US/EU/CN/WIPO）对全部候选「未评估」；② `.com` 仅有 RDAP 404「未被注册」证据，零售可下单 / Premium / 注册局保留的「可实际取得」未验证（C-COM `unknown`），任何「$0 可得」表述都是错的。来源：`candidates.md`、`trial/synthesis-threeway.md`、`trial/agent-qoder-judge.md`。

8. **下一步（已暂停）**：等 Owner 再启动 → 对候选池做撞名复核 + 商标可用性（免费路径优先）；注册域名 / 付费商标检索 / 对外发布均须 Owner 单独授权。来源：`handoff.md`、`candidates.md`。

9. **治理（decisions.md）**：Owner 只做三件事（开头定「目标+硬边界+预算边界」；最终结果拍板；高风险动作授权）；过程细节全部集群自治；禁止投票取平均（平均分是模板塌缩产物）；决策件必须翻译成直觉语言、禁塞专有名词。来源：`decisions.md`。

10. **元层（process-ledger-v2）**：协议 Delta 001–005 已修订落地（核心机制「运行结果反写规则」保留），砍掉强制提交等不可执行项；其中 Delta 003（空可行域带价目表升级 Owner）被判定为「唯一改变产出结果」的规则，但已实测本 run 自身就在违反它（C-COM/C-TM 全 `unknown` 未升级）。来源：`process-ledger-v2.md`、`meta-decision/agent-codebuddy-verdict.md`。

---

## L1 · 抽象概念与规则（每条带来源）

### 1. 治理协议（来源：`decisions.md`）
- Owner 只三件事：① 开头定「目标 + 硬边界 + 预算边界」；② 最终结果拍板（用直觉感受，不需懂专有名词）；③ 高风险动作授权。
- 过程细节全部集群自治；Owner 不参与过程决策。
- **禁止投票取平均**（平均分是模板塌缩产物）；评分标准与否决理由必须公共可审计。
- 决策件翻译成直觉语言：读作什么 / 像不像组织 / 主要顾虑；禁塞专有名词。
- 高风险动作清单（必须 Owner 授权）：购买/注册域名、付费商标检索或法律尽调、对外发布、合并分支/晋升稳定产物。
- 管理者默认委派执行类任务，上下文只留决策与状态（「亲自干活是忘事的原因」）。
- 交接协议：触发（轮数/文件数/时长超阈、重复问已定事、heartbeat 自检）→ 写 `handoff.md` 六项（目标/进度/关键决定/待办/黑板位置/注意事项）→ 新 Agent 首任务读 handoff 接续。

### 2. 协议 Delta 001–005（来源：`process-ledger-v2.md`，修订自 `process-ledger.md` v1 与 `meta-review/`+`meta-decision/`）
- **Delta 001 · 回合末反写**：观测到已实测缺陷（约束漂移/执行重复/证据基趋同/并集膨胀）后，每 Agent 可提交一条 bounded delta（触发证据/只改一条规则/证伪条件/层级）；下次 brief = 基础协议 + accepted delta。（v1 的「必须包含账本」「强制提交」被砍，因无人能执行/不可证伪。）
- **Delta 002 · 合成降级**：合成连续 2 轮未产出「单方独立没有的新结论」→ 降级为「分歧审计」；每轮合成须附「我删除了什么」（≥3 处实际删除才算做了决策）。
- **Delta 003 · 空可行域升级**（Owner-gated）：任何约束实测「可行域为空」→ 先做决定性补测（区分真空 vs 测量误差），仍空则一轮内带实测价目表升级 Owner，只含一个决策问题；未升级 = 协议违规。
- **Delta 004 · 阻塞先穷尽免费路径**：任何要花钱/要 Owner 授权的阻塞，先自动穷尽免费路径，走不通才升级（附「试过哪些、为何失败」）。
- **Delta 005 · 组内塌缩**：单个 Agent 一批候选须覆盖 ≥3 个可辨识构词子模式；结构骨架共享率 >50% 即判塌缩、退回补生成。
- 新增三条：减法纪律（≥3 处删除）/ 外部证据晋升闸（无 >1 个独立 job 外部证据不得晋升 stable）/ 独立与穷尽拆分。
- 砍掉两条：砍「Owner 只做三件事」（越权）/ 强制提交+空记录（合规空转不可见）。
- 三个结构性教训：规则不得要求无人能执行的动作 / 执行前须绑定「路径+权威性」防重复执行 / 多 Agent 一致意见须标证据基是否独立。

### 3. 审判框架（来源：`trial/README.md`、`step0/agent-qoder-trial.md`、`trial/agent-*-judge.md`、`stage3/agent-qoder-synthesis.md`）
- **致命只来自公开硬约束**；审美分歧 / 偏好 / 关联感不判致命。硬约束 = 4 道 gate（`C-SCALE` 长期母组织尺度、`C-RECOVERY-MIN` 避免明显高误读/听写分叉、`C-COM` .com 可实际取得、`C-TM` 商标注册前景 US/EU/CN/WIPO）+ 三禁止承诺（不锁死单一项目/地图/标准/软件；不暗示单一权威垄断；不像临时社区/单一产品/咨询公司）+ Owner 两条明示禁令（N1「小学生词汇」、N2「词根+固定后缀」机械拼贴）。
- **三档结论**：存活 / 可修复 / 致命 + 缺陷类型（永久 vs 时间性，域名占用=时间性，范围锁死/发音分叉=永久）。
- **未来文件审判（六份）**：创立宣言 / 项目归属句 `InteropAtlas is a project of <Name>.` / 十周年报道 / 治理争议声明 / 旗舰项目退出公告 / 普通人口述；判据是「名字在句子中是否自然」，输出证据非分数。
- **故障注入链**：语义攻击 / 语言攻击 / 制度攻击 / 资产验证 / 叙事修复 / 20 年存活性（是否披着 org 外衣的项目名）。
- **解释依赖测试**：裸名靠长篇哲学说明才显得高级 = 「文案对名字的补贴」，淘汰。
- **冷启动测试**：未参与生成的响应者做首次听写/复述，隔离创作者偏见。
- **帕累托保留**：存活者须至少一轴极端（场所感/记忆度/辨识度），拒绝「全活下来但全平庸」。
- **置换测试**：候选间语义注解互换、形式无反证 → 意义不在形式里；区分「不透明但有据」vs「不透明且无据」。
- **骨架距离**：算任意两候选的辅音骨架距离（Karimosa/Koramisa 骨架 KRMS 完全相同）。
- **中文音节增差**：用生成方自己的音译字数 − 英文音节数（+0 合格 / +1 登记 / +2 实质缺陷）。
- **族分辨率披露**：可用性信息只以「结构族 + Owner 负面标签」分辨率流向创意层，永不泄露具体字符串。
- **三 Gate 时序**：`.com` 初筛 / Owner 曝光前复核 / 购买前终检是三次不同动作，读数不得跨时刻复用；RDAP 404 只记「未被注册」，不冒充「$0 可取得」。
- **role ⊥ timing**：门槛「何时决定性」（gate/optimize/prefer）与「何时评估」（按成本）正交。
- **双轨隔离 + 参照类禁作种子**：历史候选只进「存量轨」，永不作为「生成轨」种子/模板；参照类（30 家真实母组织）只可定标、禁入 Generator Brief。
- **否决记忆双层**：族级标签永久、字符串级状态时间性；全量只给 Controller，族分辨率投影才可进未来 Brief。

### 4. 9 + 2 条 PREF 轴（来源：`preference-baseline.md`）
**5 条硬约束（HC-*，`source_type: owner_explicit`，SY:19-31）**：
- HC-ORG-SCALE（长期母组织尺度）、HC-RECOVERABILITY（避免明显高误读/听写分叉）、HC-COM-DOMAIN（exact .com 可实际取得；优先直接注册，现实可行时接受二级市场购买）、HC-TM-REGISTRABILITY（finalist 良好商标注册前景，优先 US/EU/CN/WIPO_Madrid）、HC-ORG-SECONDARY（.org 次要，主面向开源/公益）。

**9 条已登记 owner_preferences（SY:33-42）**：
- PREF-MEANING-FIRST（意义>短小，值得时较长可接受）、PREF-EXPRESSION-STABLE-MODERN（稳定和谐可靠+年轻感）、PREF-COMPACT-SPOKEN-RHYTHM（紧凑不能替代意义）、PREF-UNDERSTATED-CLEVERNESS（克制、再看才发现意味）、PREF-MORPHOTYPE-OPENNESS（无偏好证据时任何单一架构不得主导）、PREF-NONPERSONAL-BRAND-IDENTITY（人名式读感 soft negative）、PREF-CROSS-LANGUAGE-PRONOUNCEABILITY（中文可发音且能听写恢复）、PREF-BATCHED-OWNER-REVIEW（每轮 5–8 个）、PREF-SEMANTIC-DENSITY-OVER-PHONETIC-SMOOTHNESS（已降级为 `controller_inference_pending_validation`，不可当硬门）。

**+2 条本轮 Owner 直接表述（OP §1）**：
- PREF-MEMORY-SPOKEN（好记；短只是手段，非权威硬标准）、PREF-VISUAL-CONTOUR（字形轮廓少而有序起伏；Agent 暂名，非外部标准）。

**使用纪律（§1，先读否则误用）**：三档不得混用（明确拒绝/可权衡偏好/优秀加分）；禁止泛化（对某名的否定不扩大为整类禁令）；三类记录不得互相顶替（Owner 认可/名称优秀/现实筛选通过分开）；最新 Owner 明确指令优先（OP:5）。

**已登记冲突（§5，不得静默化解）**：① PREF-SEMANTIC-DENSITY 证据等级争议；② 展示数量 5–8 vs 最新「几十个全筛后集中交付」；③ Morrowrange 双重身份；④ 2–3 音节旧规则 vs 本轮非硬性；⑤ 黑板 brief vs 权威 SY 的 .com 转述漂移；⑥ 自造词策略归因。

---

## L2 · 源文件地图（43 文件：路径 + 一句话 + 属于哪层）

### 根目录（8）
| 文件 | 一句话 | 层 |
|---|---|---|
| `README.md` | 黑板任务定义（目标/硬约束/三阶段流程/目录/当前阶段）；其 `.com 必须可注册` 转述已被实测为约束漂移 | L3（初始简报） |
| `decisions.md` | 治理协议 v1（Owner 三件事/集群自治/禁投票/直觉语言/高风险清单） | L1 |
| `handoff.md` | 总管交接文件六项（目标/进度/关键决定/待办/位置/注意事项），当前状态快照 | L0 + L1 |
| `owner-decision.md` | 给 Owner 的决策件（14 存活分两梯队，直觉语言，标 OK/喜欢/不要） | L0 |
| `process-ledger.md` | 协议遗传账本 v1（Delta 001-003 初版） | L3（被 v2 取代） |
| `process-ledger-v2.md` | 协议遗传账本 v2（Delta 001-005 修订版 + 砍掉项 + 三教训） | L1 |
| `preference-baseline.md` | 偏好基线（9+2 PREF 轴 + 5 硬约束 + 使用纪律 + 6 冲突 + 缺口清单），生成唯一偏好依据 | L1 |
| `candidates.md` | 命名候选池（35 原始 + 14 存活 + 出局 21 + 边界），状态已暂停 | L0 |

### stage1/ 阶段 1 独立探索（3）
| 文件 | 一句话 | 层 |
|---|---|---|
| `stage1/agent-codex.md` | codex 独立方案「宪章校验和」（身份宪章 3 条 + 反宪章 3 条 + 未来文件 6 份） | L3（被取代） |
| `stage1/agent-deepseek.md` | deepseek 独立方案「约束雕塑法」（逆序/多目标帕累托/语义井） | L3 |
| `stage1/agent-qoder.md` | qoder 独立方案「先量后造·空间生成」（关键实测附录 A：参照类 .com 0/30、密度跨结构族相差数量级） | L3（实测数据仍被引用） |

### stage2/ 阶段 2 交叉碰撞（3）
| 文件 | 一句话 | 层 |
|---|---|---|
| `stage2/agent-codex-collision.md` | codex 碰撞（合成「双地图存活法」，隔离执行时机与信息可见性） | L3 |
| `stage2/agent-deepseek-collision.md` | deepseek 碰撞（合成「宪法锚定空间法」，宪章编译为可枚举坐标） | L3 |
| `stage2/agent-qoder-collision.md` | qoder 碰撞（合成「MSA 测域-雕形-审判」，族分辨率披露 + 审判取代打分） | L3 |

### stage3/ 阶段 3 最终合成（3）
| 文件 | 一句话 | 层 |
|---|---|---|
| `stage3/agent-codex-synthesis.md` | codex 合成「可决策身份培育法」（8 阶段 + 直觉卡片模板 + 7 件可复用工件） | L1（方法概念来源） |
| `stage3/agent-deepseek-synthesis.md` | deepseek 合成「假说实验室」（名字=可证伪身份假说，三类稀缺统一预算） | L1 |
| `stage3/agent-qoder-synthesis.md` | qoder 合成「定标法 CWP」（四台仪器 + 唯一目标函数「每单位 Owner 注意力换不可逆决策进展」；未读同伴 stage3 保持独立） | L1 |

### step0/ 存量审判第一轮（5）
| 文件 | 一句话 | 层 |
|---|---|---|
| `step0/trademark-free-check.md` | 免费撞名初查：5 存量候选全撞名，无一个干净（否决记忆第一批） | L0 + L1 |
| `step0/agent-codex-trial.md` | codex 存量审判第一轮（Morrowrange/Elsehorizon 存活、Merosophy 可修复、Coemera/Recenvia 致命） | L3（被 trial/ 复审取代） |
| `step0/agent-deepseek-trial.md` | deepseek 存量审判第一轮（全可修复/存活，无一致命） | L3 |
| `step0/agent-qoder-trial.md` | qoder 存量审判第一轮（4 gate 框架 + 横切发现 X1-X7：本轮无「存活」、说/写反相关、Morrowrange 溯源冲突） | L3（gate 框架进 L1） |
| `step0/agent-codebuddy-trial.md` | codebuddy 存量审判（元规则：致命只来自 gate 级，「关联产品感」不升格为致命） | L3 |

### trial/ 存量审判复审 + 交叉审判（8）
| 文件 | 一句话 | 层 |
|---|---|---|
| `trial/README.md` | 存量审判 brief（对象 5 存量、方法证据不分数、铁律不生成新名字） | L1 |
| `trial/agent-codex-trial.md` | codex 存量复审（Merosophy 致命、Morrowrange/Elsehorizon 存活、Coemera 致命、Recenvia 可修复） | L0（存量最终结论） |
| `trial/agent-deepseek-trial.md` | deepseek 存量复审（独立重审，不沿用 step0 判定） | L0 |
| `trial/agent-qoder-trial.md` | qoder 存量复审（Merosophy 存活、其余 4 致命；发现简报事实漂移：Recenvia 无 Owner 标签） | L0 |
| `trial/agent-codex-judge.md` | codex 交叉审判他组 22 候选（codebuddy 11 致命 + qoder 5 可修复/2 致命） | L0（判决输入） |
| `trial/agent-qoder-judge.md` | qoder 交叉审判他组 25 候选（复测域门 25/25、撞名推翻 codebuddy 1 例 pyrila、置换测试/骨架距离/中文音节） | L0 |
| `trial/agent-codebuddy-judge.md` | codebuddy 交叉审判他组 23 候选（仅 Foldcourse 致命，其余 0 致命） | L0 |
| `trial/synthesis-threeway.md` | 三方判决矩阵汇总 → 存活短名单 14（5 强 + 9 弱）+ 可复用方法 3 条 + 边界 | L0（核心） |

### gen/ 定向生成（5）
| 文件 | 一句话 | 层 |
|---|---|---|
| `gen/agent-codex-blend.md` | codex 生成 v1（15 候选，制度型×词源） | L3（被 v2 取代） |
| `gen/agent-codex-blend-v2.md` | codex 生成 v2（13 候选，Delta 005 后 4 子模式，骨架共享率 46.2%） | L0（候选来源） |
| `gen/agent-codebuddy-transform.md` | codebuddy 生成 v1（14 候选，世界型×声音，组内塌缩 14/14 同模板） | L3（被 v2 取代） |
| `gen/agent-codebuddy-transform-v2.md` | codebuddy 生成 v2（12 候选，弃 x/z/q 模板改 4 子模式；自剔除 Srora） | L0 |
| `gen/agent-qoder-metaphor.md` | qoder 生成（10 候选，循环型×隐喻，生态水文+制度受托语域；密度实测 212 名、.com 组 3 构造形 81%） | L0 |

### meta-review/ 元反思（4）
| 文件 | 一句话 | 层 |
|---|---|---|
| `meta-review/README.md` | 元反思 brief（协作系统缺什么，三问题 + 隔离规则） | L3 |
| `meta-review/stage1/agent-codex-independent.md` | codex 元反思（缺协议选择压力；提「单变量协议实验账本」） | L3 |
| `meta-review/stage1/agent-deepseek-independent.md` | deepseek 元反思（缺遗传；提「协议遗传账本 + 回合末强制修正」） | L3 |
| `meta-review/stage1/agent-qoder-independent.md` | qoder 元反思（缺「能输的方式」；提「协议试纸 Replay」+ 减法纪律；计数测量 6 方法 0 退休） | L3 |

### meta-decision/ 元层判定（4）
| 文件 | 一句话 | 层 |
|---|---|---|
| `meta-decision/agent-codex-verdict.md` | codex 元层裁决（保留+改写；三层：原始工件/实验账本/current-protocol） | L3 |
| `meta-decision/agent-deepseek-verdict.md` | deepseek 元层裁决（采纳 Delta 001-003 + 减法纪律 + 外部证据晋升闸） | L3 |
| `meta-decision/agent-codebuddy-verdict.md` | codebuddy 元层裁决（独有 U1-U5：共识剧场反射、本 run 已违反 Delta 003、Replay 标签不纯等） | L3 |
| `meta-decision/agent-qoder-verdict.md` | qoder 元层裁决（发现 A 账本 4 分钟失效 / 发现 B 同任务执行两遍 115KB 重复 / 发现 C 证据基非独立；22 项提案） | L3 |

---

## L3 · 可遗忘 / 归档

以下文件已被后续文件取代或属于中间态，新 Agent 可只在需要溯源时翻阅，不必进入启动上下文：

1. **stage1/ 3 份**：阶段 1 旧探索，被 stage2 碰撞与 stage3 合成取代。例外：`stage1/agent-qoder.md` 附录 A 的实测数据（参照类 0/30、密度跨族差异）是全流程的经验地基，仍被各处引用。
2. **stage2/ 3 份**：阶段 2 旧碰撞，三个合成（双地图存活法 / 宪法锚定空间法 / MSA）被 stage3 三份独立合成取代。
3. **meta-review/ 4 份**：元反思中间态，被 meta-decision 判定与 process-ledger-v2 取代。
4. **meta-decision/ 4 份**：元层判定中间态，被 process-ledger-v2 综合取代。
5. **`process-ledger.md`（v1）**：被 v2 取代（v1 保留于 git 历史）。
6. **`gen/agent-codex-blend.md`（v1）**：被 v2 取代。
7. **`gen/agent-codebuddy-transform.md`（v1）**：组内塌缩样本，被 v2 取代（仍是 Delta 005 的反面证据）。
8. **`step0/agent-{codex,deepseek,qoder,codebuddy}-trial.md`（4 份）**：存量审判第一轮，被 `trial/agent-*-trial.md` 复审取代（同一任务执行两遍，约 115KB 重复支出——这正是 meta-decision 发现 B 的实据）。

> 归档原则（源自黑板自身规则）：被否决/取代的条目「保留并记否决原因，不回删」——所以这些文件应**归档**而非删除，git 历史是最终回滚依据。

---

## 缺口（明确标注，不编造）

1. **商标注册库 HC-TM-REGISTRABILITY 对全部候选「未评估」**（US/EU/CN/WIPO）——最大未闭合缺口，且非集群能自行闭合（付费检索需 Owner 授权）。
2. **`.com`「可实际取得」未验证**：只有 RDAP 404「未被注册」，零售可下单 / Premium 定价 / 注册局保留的三分核验能力未建成、端点未验证（C-COM 全 `unknown`）。
3. **语素锚定族密度未测**：A7 密度图只测了无语义随机音位串；`DELIVERY-010` 4/4 已注册提示语义锚定族密度可能远低，不补会系统性高估可行域。
4. **Morrowrange 溯源冲突（X3）未解决**：`NAMING_RECOVERY.md` 记「明确正向例外」与 Owner「小学生想出来的词汇」抱怨最清晰实例自相矛盾，未溯源。
5. **PREF-SEMANTIC-DENSITY-OVER-PHONETIC-SMOOTHNESS 仍是未溯源推断**（`controller_inference_pending_validation`、`original_user_reason: not_located`），只能当可逆假设，不能当硬门。
6. **Replay Harness（slice-010）未运行**：qoder 注册的预测（P-A≤1/5、P-B≥4/5）未执行，仅是一次性 $0 实验提案。
7. **Owner 对 exact `.com` 二级市场预算边界未判断**：质量优先（接受透明售后）vs 低购置成本优先，仍待 Owner 选择。
8. **`[[一风的AGENTS]]` 条款内容未读到**（L-偏好 只有链接）。
9. **Owner 对新增 Agent（codebuddy 等）的任何偏好未记录**。
10. **多数旧偏好对应的 Owner 原话与完整情境未补齐**（OP §2「未补齐的证据」）。
