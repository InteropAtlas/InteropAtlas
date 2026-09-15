# NAMING_INDEX — 命名整理统一入口

> 作用：命名（InteropAtlas 上层 umbrella 组织定名 + 可复用命名方法）整理的**统一入口**。新 Agent 先读本文件定位当前状态，再按四块进入对应 digest，不必到处翻文件。
> 性质：**Generated view / 索引，不是第二事实源**（AGENTS.md §4）。本文件只引用三份 digest 路径、不复制全文；与 digest、原文件冲突时一律以原文件为准。
> 生成：2026-09-16 ｜ D4 合并 Agent ｜ 只读整理，未编造；找不到即标「缺口」。

三份 digest（相对仓库根）：

- `digest-owner-standard.md` = `03_Evolution/03_Decisions/naming-consolidation/digest-owner-standard.md`（Owner 审核标准线，D3）
- `digest-blackboard.md` = `03_Evolution/03_Decisions/naming-consolidation/digest-blackboard.md`（命名黑板线，D2）
- `digest-ia-method.md` = `03_Evolution/03_Decisions/naming-consolidation/digest-ia-method.md`（IA 方法线，D1）

---

## L0 · 一句话当下状态

> **命名尚未定案，当前已暂停。** 黑板线已产出候选池 **14 存活**（5 强 Koinedra / Lokafide / Civamana / Velmunda / Remeatus + 9 弱，见 `naming-blackboard/candidates.md`），Owner 2026-09-16「这批还行」→ 存入候选池 → **暂停**；IA 方法线另有 **16 个单词/连写候选批次**待 Owner 标记（`organization-naming-411-owner-review-batch-001.zh-CN.md`）。
> **下一步**：等 Owner 再启动 → 对候选池做撞名复核 + 商标可用性（免费路径优先）；并待 Owner 判断 exact `.com` 二级市场预算边界（质量优先 vs 低购置成本优先）。商标/域名付费检索、注册、对外发布、晋升稳定产物均须 Owner 单独授权。

---

## 分层入口总览（Owner 三分法 + 引导）

| 块 | 对应 Owner 三分法 | 主 digest | 关键入口文件 |
|---|---|---|---|
| ① 目标 | Logseq（目标、要求） | `digest-owner-standard.md` | `NAMING_RECOVERY.md` §1–2；SY / OP / RB1 |
| ② 运行时 | 运行时产生的即时文件 | `digest-blackboard.md` | `naming-blackboard/{handoff.md, candidates.md, decisions.md}` |
| ③ 成果 | 成果（InteropAtlas 仓库） | `digest-ia-method.md` | `NAMING_RECOVERY.md`；`02_Runtime/02_Tools/adaptive_naming/SKILL.md` |
| ④ 引导 | （仓库级启动引导，补充块） | 无专属 digest | `README.md` → `PROJECT_STATE.md` → `AGENTS.md` → `docs/01_Foundation/` |

---

## ① 目标（Goal）

> 为 InteropAtlas 上层长期 umbrella 组织定名 + 沉淀可复用命名方法。详见 `digest-owner-standard.md`。

### L0 · 当下状态

- 第一目标「减少 Owner 总注意力」；第二目标「提高真实命名产出效率」；主观质量由 Owner 决定（`喜欢 / OK / 不要` + 自然语言理由 = 训练标签，Controller 不另设「真正优秀」标准）。
- 当前形态规则：优先单词/连写专名；多词短语与短句不进入当前审阅批次（09-13 Owner 三条新指令：注意力第一 / 全部既定筛选前置 / 先达标再优化）。

### L1 · 概念规则（详见 digest-owner-standard.md L1）

- 现实/商业硬约束 5 条（`source_type: owner_explicit`）：HC-ORG-SCALE / HC-RECOVERABILITY / HC-COM-DOMAIN / HC-TM-REGISTRABILITY / HC-ORG-SECONDARY。
- 软偏好 9+2 条 PREF 轴 + 加分项；使用纪律 = 三档（硬拒绝/可权衡/加分）不得混用、三类记录（Owner 认可/名称优秀/现实筛选通过）不得互顶替。
- Owner 明确拒绝形态：多词短语/短句、小学生词汇感、矩阵拼接、过长、古典词根单一路线接管整批。

### L2 · 文件地图（详见 digest-owner-standard.md L2）

- 原始出处：Logseq `[[命名协作]]`、`[[260830_InteropAtlasOrganization]]`（iCloud 只读，绝对不改）；GitHub Issue #411 各条 Owner 原话 comment 链接见 digest-owner-standard.md L2。
- 仓库内承载：`SY`（state.yaml）→ 5 硬约束 + 9 偏好；`OP`（owner-preferences.zh-CN.md）→ 三档纪律 + 本轮 2 条直接偏好；`RB1`（batch-001）→ 16 候选；`NR`（NAMING_RECOVERY.md）→ 生成端调度规则。

### L3 · 可遗忘

- 具体 Owner 原话评论可淡忘，只需记住「三档纪律 + 最新指令优先」；归档/缺口见 digest-owner-standard.md L3。

---

## ② 运行时（Runtime）

> 多 Agent 协作命名黑板的实时状态与规则。详见 `digest-blackboard.md`。

### L0 · 当下状态

- 方案已定（三阶段：独立→碰撞→合成；审判取代打分，不盲目生成、先审存量、不够再生成）。存量审判 5 全撞名 → 定向生成 35 → 交叉审判存活 **14**（5 强 + 9 弱）→ Owner「这批还行」→ 存候选池（`naming-blackboard/candidates.md`）→ **已暂停**。

### L1 · 概念规则（详见 digest-blackboard.md L1）

- 治理协议（`decisions.md`）：Owner 只三件事 / 集群自治 / 禁投票取平均 / 决策件翻译成直觉语言 / 高风险动作清单。
- 协议 Delta 001–005（`process-ledger-v2.md`）：回合末反写 / 合成降级 / 空可行域升级 / 阻塞先穷尽免费路径 / 组内塌缩。
- 审判框架（`trial/README.md`）：4 gate（C-SCALE / C-RECOVERY-MIN / C-COM / C-TM）+ 三禁止承诺 + 2 条 Owner 禁令；三档结论（存活/可修复/致命）；未来文件 / 故障注入 / 解释依赖 / 冷启动测试。

### L2 · 文件地图（详见 digest-blackboard.md L2，43 文件每文件一句话+层）

- 关键入口：`naming-blackboard/{README.md, decisions.md, handoff.md, owner-decision.md, candidates.md, preference-baseline.md, process-ledger-v2.md}` + `trial/synthesis-threeway.md`。

### L3 · 可遗忘（详见 digest-blackboard.md L3）

- stage1 / stage2 / meta-review / meta-decision / process-ledger-v1 / gen-v1 / step0 第一轮 均被后续取代，可归档不回删。

> 边界：Owner 三分法的「运行时」还包括 Paseo 运行时态（自检 heartbeat / Agent / workspace），属平台侧、非仓库文件；本仓库内运行时 = `naming-blackboard/`（独立 git 仓库）。

---

## ③ 成果（Outputs）

> InteropAtlas 仓库内的持久化成果：恢复入口 + 方法 Skill + 议题结果。详见 `digest-ia-method.md`。

### L0 · 当下状态

- 稳定恢复入口 `NAMING_RECOVERY.md`（⚠️ 其 next_action 已落后于 09-13 指令，见缺口 4）。
- Adaptive Naming Skill **v0.4.1**（`02_Runtime/02_Tools/adaptive_naming/SKILL.md`）：唯一控制硬化 = Generation Capability Recovery Gate（generate 前必须恢复生成能力包 + 留 Generation Contract）。
- 方法线交付：16 个单词/连写候选批次待 Owner 标记；Recenvia 为唯一 preliminary internal survivor（不升级、不展示）。

### L1 · 概念规则（详见 digest-ia-method.md L1）

- 硬约束 H1–H11（含 State Recovery ≠ Generation Capability Recovery、Workflow Pattern ≠ Construction Operator、Owner-positive 只抽象品质禁作种子）、软偏好 S1–S8、加分 B1–B3。

### L2 · 文件地图（详见 digest-ia-method.md L2）

- SKILL 本体 / references（8 份能力包）/ templates / evolution / evals / #411 实测记录 / prior-art / 证据 pilot。

### L3 · 可遗忘（详见 digest-ia-method.md L3）

- G0–G8 benchmark 本体、DELIVERY-001~007 300 项原始生成、archive/ 16 份 state 快照、naming-evidence-pilot、已降权路线（sound-led opaque / simple compound 主预算 / 古典单一路线 / 弱 seed 字母变体）。

---

## ④ 引导（Guidance）

> 仓库级启动与项目背景，命名工作的外层语境。无专属 digest。

### L0 · 当下状态

- 最小启动路径：`README.md` → `PROJECT_STATE.md` → `AGENTS.md` →（本索引 `NAMING_INDEX.md`）→ 四块 digest。
- 命名 umbrella 组织的内核 = Commons→Perspective→Creation→Commons，对应 `docs/01_Foundation/02_Principles/knowledge-philosophy-and-principles.zh-CN.md` 产品哲学「知识属于公共共同体，视角属于个人」。

### L1 · 概念规则

- 项目不变量（AGENTS.md §5）同样约束命名工作：Adopt→Profile→Extend→Invent、Evidence Before Assertion、Fact≠Assessment、Canonical State≠generated view。
- Source of Truth 层级（AGENTS.md §4）：Generated views（本索引与三份 digest）不是第二事实源；冲突以原文件为准。

### L2 · 文件地图

- `docs/01_Foundation/01_Definition/`（定义范围、Master Design）、`02_Principles/`（知识哲学）、`03_Direction/`（架构、长期路线）——`.zh-CN.md` 优先。

### L3 · 可遗忘

- 引导层是长期项目背景，非命名任务前置必读；命名任务只需按需进入本块文件。

---

## 关键缺口与下一步

> 汇总三份 digest 的缺口（去重、标来源），不编造。

### 关键缺口（未闭合，按影响排序）

1. **HC-TM 商标注册库未评估**（US/EU/CN/WIPO）——最大未闭合缺口；14 存活候选「存活 ≠ 商标可用」，付费检索需 Owner 授权（digest-blackboard #1；digest-owner-standard L3 #10）。
2. **`.com`「可实际取得」未验证**：只有 RDAP 404「未被注册」，零售可下单 / Premium / 注册局保留三分核验未建成（digest-blackboard #2）。
3. **收购预算边界未定**：exact `.com` 二级市场预算（质量优先 vs 低购置成本优先）是唯一实质 Owner 待判项，与「先达标再优化」关系未显式对账（digest-ia-method #5；digest-blackboard #7；digest-owner-standard L3 #6）。
4. **NAMING_RECOVERY 断层**：未收录 09-13 三条新指令与 16 候选批次，仍停在「等预算边界判断」（digest-ia-method #1）。
5. **Owner 原话未补齐**：多数旧偏好对应原话/情境未定位；`[[一风的AGENTS]]`、`[[生命力的定义]]` 内容未读到；「用规模换质量」出处未定位（digest-blackboard #8/#10；digest-owner-standard L3 #1/#2/#7/#8）。
6. **Morrowrange 溯源冲突（X3）未解决**：「明确正向例外」vs「小学生词汇」抱怨最清晰实例（digest-blackboard #4；digest-owner-standard 冲突 3）。
7. **PREF-SEMANTIC-DENSITY 仍是未溯源推断**（`controller_inference_pending_validation`），只能当可逆假设，不能当硬门（digest-blackboard #5；digest-owner-standard 冲突 1）。
8. **RND-130 / N143 历史证据链未恢复**：原始输入/输出/筛选/查询来源未定位；N143 记录矛盾未解决（digest-ia-method #3/#4；digest-owner-standard L3 #11）。
9. 其余次要缺口：语素锚定族密度未测、Replay Harness 未运行、PREF-VISUAL-CONTOUR 未渲染、拒绝候选全量清单不完整、「及格 vs 优秀」逐项界定缺失（见各 digest 缺口节）。

### 下一步（合并三条线）

1. **等 Owner 再启动**（当前已暂停）→ 对候选池 14 存活做撞名复核 + 商标可用性（免费路径优先）。
2. **待 Owner 判断** exact `.com` 二级市场预算边界（质量优先 vs 低购置成本优先）。
3. **对账 `NAMING_RECOVERY.md`**：收录 09-13 三条新指令 + 16 候选批次，消除恢复入口断层。
4. 商标/域名付费检索、注册、对外发布、合并分支/晋升稳定产物，均须 **Owner 单独授权**。
