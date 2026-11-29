# collision-P2 — P2 对其他两份提案（P1 / P3）的碰撞记录

> 作者：方法提案 Agent P2。本文件只读 P1.md / P3.md 并撰写自身碰撞，不修改任何已有文件。
> 对照基准：P2.md（我的提案）、P1.md、P3.md。
> 目标：为后续「合成 Agent」提供分歧、遗漏、强项与组合线索四类可审计输入。

---

## ① 分歧点（不可调和处，逐条注明出处）

**D1 · 分层主轴：墙钟年龄是否参与衰减**
- P2（P2.md §1.2）：分层用确定性函数 `tier(authority, recency, decision_relevance, superseded)`，把 `recency` 作为衰减输入之一，「越久远越可遗忘」被写成规则驱动。
- P3（P3.md §1.2）明确**挑战**「越久远越可遗忘」：遗忘由「取代状态 + 可重建性」决定，非墙钟年龄；HC-COM-DOMAIN 8 月底定仍留 WARM，stage2 9 月新产但被取代即沉 COLD。
- P1（P1.md §1.1 时间轴）：「旧」不自动等于「可遗忘」，仍生效的 Owner 约束保持在当下层。
- **不可调和核心**：P2 把 recency 当衰减因子，P3/P1 主张年龄不决定遗忘。属机制级冲突，合成时须二选一或显式加权。

**D2 · 入口文件名 / 根目录被否产物的处置**
- P2（P2.md §2）：入口命名 `NAMING_STATUS.md`，放 `naming-consolidation/`，**不在根新增**，被否的根 `NAMING_INDEX.md` 不动，仅用 `PROJECT_STATE.md` 加一行指针。
- P3（P3.md §2.1）：入口 `NAMING_STATE.md`，同样放 `naming-consolidation/`，但**主张删除**根 `NAMING_INDEX.md`（称其是被否且未接入导航的越权根文件）；并**降级 `NAMING_RECOVERY.md`**，剥其「入口」角色、改 T1 参照，以解决「双入口」。
- P1（P1.md §二.1）：入口 `README.md` 放 `naming-consolidation/`，无根入口。
- **不可调和核心**：(a) 文件名 STATUS/STATE/README 三者互斥；(b) 被否根文件「主动删除(P3) vs 保守不动(P2)」是真实动作分歧；(c) NAMING_RECOVERY.md 是否该失去入口身份，P2 视其为耐久方法产物（类 D）保留角色，P3 要剥离——涉及是否改既有稳定恢复入口的语义。

**D3 · 优先级机制：分层脊 vs Owner 阻塞布尔**
- P2（P2.md §1.4）：P0/P1/P2 三层优先级脊，按决策相关性排序。
- P1（P1.md §1.1）：P0–P3 四层（多 P3 证据历史）。
- P3（P3.md §1.4）：**丢弃 P 层级**，改用 `requires_owner` / `blocked_on_owner` 布尔 + 显式队列，且全队列**最多一个** `blocked_on_owner`。
- **不可调和核心**：P2/P1 回答「先读什么」，P3 回答「什么真卡在 Owner」；机制不同，不能简单合并——但 P3 的「暴露伪阻塞」是 P2/P1 都没内建的治理点。

**D4 · 压缩形态与内容指纹**
- P2（P2.md §1.1）：证据卡 `{claim, source_path, source_span, authority_tier, recency, decision_relevance, superseded_by, decay_note}`，用行锚 `source_span`，**无内容哈希**。
- P1（P1.md §2.2）：事实单元 `{statement, Fact/Assessment, status, source, scope, invalidation}`，压缩用「结论—边界—证据」三句式。
- P3（P3.md §1.3）：收据 `{conclusion, source{path,lines,sha256}, claim_type, supersession, gap}`，**引入 sha256 内容哈希**。
- **不可调和核心**：是否引入密码学内容哈希做一致性校验。P2 未主张，P3 独有且强；合成须定夺是否采纳 sha256。

**D5 · 碰撞机制本身的 rigor 与归属**
- P2（P2.md §1.1 阶段 B）：碰撞是整理流水线内阶段，三套卡集 diff + 碰撞报告，且**强制三卡集须有 ≥1 分歧**否则异构失败。
- P1（P1.md §一.3）：碰撞是独立「方法评审」——盲提案→对抗评审（每 Agent 至少审 2 份，找遗漏/权威倒置/不可测承诺）→可追溯合成（采用/拒绝/保留少数意见日志）。
- P3（P3.md §1.5）：碰撞**内化**为单人「结论字段异构复核」一步，最轻。
- **不可调和核心**：碰撞是「重过程+交付物留存(P2)」「重对抗评审+少数意见日志(P1)」还是「轻量单复核(P3)」。

---

## ② 对方遗漏（我认为关键、但对方未覆盖）

**O1 · 碰撞与证据卡未作为一等交付物留存**
- P1/P3 都把碰撞当成**过程/步骤**（P1 放进方法评审阶段，P3 简化成单人复核），未要求把「三套独立证据卡 + 碰撞报告」作为可审计、可回滚的**持久交付物**。P2（P2.md §2）主张它们必须留存——否则「碰撞真发生过」事后无法验证，正是上轮「各写各的没碰撞」复发的风险点。

**O2 · 低决策相关性但未被取代的碎片无落点**
- P3 的取代状态三态 `active / superseded / pending` 对「既未被取代、也不可重建、只是低相关性的当下碎片」（如某轮次偏好基线 draft、一次性筛选计数）没有归处；P2 的 `decision_relevance` 轴正好补这个缺口。P3 只按「是否仍约束决策」二分，缺连续相关性梯度。

**O3 · 分层「会随时间真实变薄」未被验证**
- P1 用消融测试验证「加载历史层不改变当前状态」（防污染），但**未验证分层本身是否规则驱动、会随时效真实衰减**；P3 的遗忘由取代状态定、与时效解耦，也默认不测时效衰减。P2 的 T3「+90 天时效仿真」专门测这个——若合成只取 P3 取代主轴，需补一条测试证明层仍会随相关性与取代演化。

---

## ③ 对方强项（值得采纳进合成方案）

**S1 · P3 的 sha256 收据 + verify.py 确定性脚本**
- P3（P3.md §1.3 / §3 T2）把「digest 与原始一致」从人肉比对变成跑脚本：`sha256 == 原文件当前哈希` 即 stale。应纳入我的 `provenance-manifest`（P2 仅用 `source_span`，须加内容哈希）。

**S2 · P3 的 `requires_owner` / `blocked_on_owner`（最多一个）**
- P3（P3.md §1.4）直接治理「全停等 Owner」空转，暴露哪些是真卡 Owner、哪些是自己没动。应加入 P2 的优先级脊——P0 每条细化为带 Owner 阻塞布尔。

**S3 · P1 的冲突注入测试 + Fact/Assessment 强制分类**
- P1（P1.md §三.2）注入「低权威新结论 vs Owner 明示相反」必须保留冲突、不得覆盖；并强制 Fact≠Assessment。正好补 P2 的 T4/T5（不化解冲突、防压平）缺口，应采纳为不变量测试。

**S4 · P1 的「结论—边界—证据」三句式 + 量化门槛**
- P1（P1.md §2.2 / §三.3）给 `README ≤3000 token`、`P0≤12 要点`、`90% 当前问题无需历史层`——比 P2「L0≤1 屏」更可测，应采纳为 L0 硬约束。

**S5 · P3 的「隐藏 T0 后 T1 不能重建当前状态」测试**
- P3（P3.md §3 T3）验证「当下事实源唯一性」：T0 隐藏后仅凭 T1 能重建规则但**不能**重建当前状态。强，纳入 T3 分层测试。

---

## ④ 组合线索（如何把三份合成一份）

**C1 · 统一事实单元 schema（合并三者之长）**
取 P1 的 `{Fact/Assessment, status, scope, invalidation_condition}` + P3 的 `{sha256, claim_type, supersession, gap}` + P2 的 `{decision_relevance, authority_tier, recency, superseded_by}` → 一份 canonical receipt/card。P3 的 `claim_type` 与 P1 的 `Fact/Assessment` 语义对齐（owner_explicit / controller_inference / fact / assessment）。

**C2 · 分层：以「取代状态」为主轴，加 P2/P1 护栏**
遗忘主判据采纳 P3（取代 + 可重建），但保留两条护栏：(a) P2 的 `decision_relevance`（P0/P1 或仍约束决策者）不得因年龄降级；(b) P1「仍生效 Owner 约束不入冷层」。把「越久远越可遗忘」重述为：**越被取代/越可重建越可遗忘；越仍约束决策越不可遗忘**。层数用 P3 的 HOT/WARM/COLD 三态更易读，或 P2 的 L0–L3（语义等价，合成定）。

**C3 · 入口：单一文件，命名与根处置折中**
单一入口放 `naming-consolidation/`，不新增根文件。命名取 P3 `NAMING_STATE.md` 或 P2 `NAMING_STATUS.md`（合成定，我略倾向 STATE 更短）。**根被否 `NAMING_INDEX.md` 处置**：P3 删 / P2 不动 的折中 = 保留文件但**不再作为入口**、在 `PROJECT_STATE.md` 加一行指向新入口；`NAMING_RECOVERY.md` 保留其恢复入口身份但职责收敛为「方法/恢复规则」参照，新入口接管「当前状态」，避免双入口同时解决「是否改既有语义」争议。

**C4 · 优先级：P 脊 + Owner 布尔**
合并 P1 的 P0–P3 阅读顺序脊 与 P3 的 `requires_owner`/`blocked_on_owner`（最多一个 `blocked_on_owner`）。脊决定「先读什么」，布尔暴露「什么真卡 Owner」。

**C5 · 碰撞流程：重过程 + 留存 + 轻复核三者叠加**
P2「三套独立卡集 + collision-report 作为交付物」+ P1「对抗评审 + 采用/拒绝/保留少数意见日志」+ P3「结论字段单人异构复核」。即：独立提取 → 对抗评审 → 单人结论复核 → 合成日志（含少数意见）。强制三卡集有分歧（P2 门槛）防伪异构。

**C6 · 测试合并**
- T1 冷启动：P3 的 ≤120s/≤3 工具调用 + P1 的 3 异构 Agent / 关键题 100% / 虚构 0。
- T2 一致性：P3 的 sha256 比对 + P2 的 manifest 反向覆盖检查（源必被引或标缺口）。
- T3 分层：P3 隐藏测试 + P2 时效仿真 + P1 消融不污染。
- T4/T5 冲突与不变量：P1 冲突注入 + P3 并列证据 + P2 的 T4/T5 缺口查找证据。
- 缺口统一用 `gap` 字段 + P2 的 `evidence_of_attempt` 防编造。

**C7 · 我方在合成中宜坚持的两点**
- 证据卡集与碰撞报告必须作为持久交付物（O1），不只过程。
- 合成须保留「分歧/少数意见清单」对外可见（来自 P1），不让 Owner 看到的是已悄悄抹平的版本。
