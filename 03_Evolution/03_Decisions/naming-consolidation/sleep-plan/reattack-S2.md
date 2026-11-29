# 复审（reattack）：`consolidated-v1.md`

> 复审者：S2 · 日期：2026-09-16
> 对象：`sleep-plan/consolidated-v1.md`（308 行，下称 `C:`），核对 `S1.md / S2.md / S3.md` 与三份 `overturn-*.md` 共 **28 条致命缺陷**的决议，并攻击其**新引入**的缺陷。
> 判定纪律：只认「机制文本 + 可跑的仓库事实」。凡决议栏写"已修复"而其验证门按本文档自己的定义仍是 `NOT_RUNNABLE` 的，一律降级为"未证明"。

---

## 0. 本轮新增实测（`C:` 未引用，但决定多条判定）

| # | 事实 | 复算 |
| --- | --- | --- |
| F1 | `assertion_mode` 全库仅 `{conditional: 10, fact: 15}`；`claim_type` 25/25 为 `fact`。**不存在** `negation / prohibition / stop / gate` 取值 | 解析 `naming-claims.yaml` |
| F2 | `verify.py:96-97` **闭合枚举** `assertion_mode ∈ {fact, conditional, gap}`、`claim_type ∈ {fact, assessment}`；`verify.py:75-83` 的 `required` 只查**缺失**字段，**多余字段被静默忽略**（加字段合法，但无人校验） | 读码 |
| F3 | `verify.py:91` 强制 `layer == expected_layer(claim)`；`verify.py:236-239` 强制入口中每条被引用的 claim 出现在 `expected_layer` 对应小节，否则 `view_mismatch` | 读码 |
| F4 | 按 `C:70` 的机器字段算 P0（tier≤2 ∨ blocking ∨ owner_blocking ∨ requires_owner ∨ conflict_with 非空）= **16/25**；与 `layer == L0` 的 16 条**不重合**：`NMC-0015` 在 L0（`decision_relevance: current`、黑板来源）却**不在 P0**；`NMC-0024` 在 P0 却是 L2 | 解析比对 |
| F5 | `naming-claims.yaml` 头部已自带授权边界：`migration.protected_existing_files: [NAMING_INDEX.md, NAMING_RECOVERY.md]`、`permitted_existing_edits: [digest-ia-method.md, digest-blackboard.md, digest-owner-standard.md]`、`schema_version: 0.2`、`canonical_state: false`。**`verify.py` 不在任何许可编辑清单里** | 读文件 |
| F6 | 131 个枚举文件按 `C:` §1.2 规则展开的单元量级：Markdown 块 **5,924** + 顶层列表项 **4,438** + 表格数据行 **2,055** ⇒ 散文层 ≈ **1.1 万**单元；JSON 25 文件浅层记录 **1,506** | 现场枚举脚本 |
| F7 | 目标目录仅有 `verify.py`；`render.py / sleep.py / unit_registry.py` 均不存在；`NAMING_STATUS.md` 48 行 / 3,785 B | `ls` |
| F8 | `python3 verify.py`：7 个结构计数器全 0，但 `verdict = FAIL`，`unclassified: 2`（两个受保护根文件无 Document Role） | 运行 |

---

## 1. ① 28 条攻击的修复核对

### 1.1 判定总览

**28 条中：17 条我认可其修复；4 条形式成立但留下新洞或执行未证明（`OS1-3 / D-S3-2 / D-S3-4 / F2-S1`）；6 条未修好（`OS1-2 / OS1-6 / D-S1-2 / D-S1-3 / D-S3-5 / D-JOINT-1`）；1 条仍标未决（`F1-S2`，可解性被错标，见 §3-1）。** 其中 4 条未修好属"同一攻击换了位置"，2 条属"标了'已修复'但按本文档自身规则仍是未证明"。

| 攻击 | 决议栏 | 我的判定 |
| --- | --- | --- |
| OS1-1 R3 误当源内重算 hash | 已修复 | ✅ 成立（K2/T14 + `C:145`"只在当前源上重算 hash 不算 R3；同磁盘副本不自动算独立失败域"） |
| OS1-2 不动点/概率文字自相矛盾 | 已修复 | ❌ **未修好**（见 1.2-A） |
| OS1-3 内容单元守恒无稳定单位 | 已修复 | ⚠️ 形式成立（`C:48` 图断言替掉标量等式），但引入 N1/N2 两个新洞 |
| OS1-4 单 span 证跨事件抽象 | 已修复 | ✅ 成立（`A(x)` + 六类 `inference_type` + T05；`C:83`"跨事件抽象不得伪装成单 span entailment"） |
| OS1-5 全局 Gate 停摆 | 已修复 | ✅ 成立（`C:107` 分域 + `C:135` 黑板可继续 R2 导航） |
| OS1-6 receipt 写进 claims 违 schema | 已修复（设计） | ❌ **未修好**（见 1.2-B） |
| D-S1-1 去向账可被 bundle 自登记恒真 | 已修复 | ✅ 机制层成立（`C:48`/T02/T10 禁自登记），但见 N1（换形式复活） |
| D-S1-2 抽样不能证关键类全称 | 已修复 | ❌ **未修好**（见 1.2-C） |
| D-S1-3 "确定性重建"循环定义 | 已修复 | ❌ **半修**（`C:103` 记 `prompt_hash/model_profile/seed/tie-break` ✅；但判等对象仍未定义，即 A 项） |
| D-S1-4 M0–M4 不可校验第三轴 | 已修复 | ✅ 成立（`C:26`"仅保留为概念解释，不写入 Canonical schema"） |
| D-S1-5 删除只锁授权不锁副本 | 已修复 | ✅ 成立（`C:133` 五前置含副本 + 演练） |
| D-S1-6 门槛主语未分配可能空集绿 | 已修复 | ✅ 成立（K1 + `NOT_RUNNABLE`/`BLOCKED`） |
| D-S3-1 判据退化为备份断言 | 已修复 | ✅ 成立（R3/R2/R1 分验，只备份过不了 K3–K11） |
| D-S3-2 entailment 三口径冲突 | 已修复 | ✅ 基本成立；残留小项：`C:83`"原子 Fact 使用单 span 或**多 span** 蕴含"，但 T04 只写"独立 Reviewer 验证数字、枚举、主体、否定、条件、例外"，**多 span 合取的判据没定义**（合并蕴含？逐 span 蕴含？） |
| D-S3-3 单值 source 让抽象断粮 | 已修复 | ✅ 成立（support_set 多锚 + `A(x)` lineage≥2 ∧ revision≥2） |
| D-S3-4 全局门 + 追溯否定既有视图 | 已修复 | ⚠️ 半修：分域 ✅；但既有 3 条黑板 claim 已在 L0（F4），`C:248` 只给"grandfathered + R3-unproven，须复核"，未回答"能否继续留在 L0 / 能否进规则 support_set"→ 归到 ③-4 |
| D-S3-5 零丢失识别器不存在 | 已修复 | ❌ **未修好**（见 1.2-C，与 D-S1-2 同因） |
| D-S3-6 全称门配小样本且样本自制 | 已修复 | ✅ 成立（`C:194`"小样本 `100%` 只表示本样本未发现反例"；Reviewer/holdout 与巩固 Agent 隔离） |
| D-S3-7 规模数字不可复算 | 已修复（规则） | ✅ 成立（`C:251`"本方案不继承静态规模数字，所有规模由带版本的 T01 census 现场产生"）。反讽：本复审仍须自带实测，正因为 T01 还不存在 |
| D-JOINT-1 验证门自身恒真 | 已修复（设计） | ❌ **未修好**（见 1.2-D） |
| F1-S1 覆盖门重蹈 bundle 恒真 | 已修复 | ✅ 同 D-S1-1 |
| F2-S1 声称可重算却不测 | 已修复 | ⚠️ 设计层成立、执行层未证明（依赖不存在的 renderer，见 ③-1） |
| F3-S1 测试套无检出力自检 | 已修复 | ✅ 成立（T17 进结构门，`C:192`） |
| F4-S1 遗忘门缺可恢复性 | 已修复 | ✅ 成立（三算子逐 lineage 绑定；GAP-01 禁 erase） |
| F1-S2 可再导出判据不可执行 | 仍未决 | ✅ 标注诚实，但严重性/可解性错标（见 ③-1） |
| F2-S2 保护题豁免留出 | 已修复（设计） | ✅ 成立（K8/T11"保护题也必须进入保密留出"） |
| F3-S2 小节粒度吞掉逐条判断 | 已修复 | ✅ 成立（§1.2 规则 2/3 优先级）；代价是 N4 |
| F4-S2 高风险语料无部分可靠契约 | 已修复 | ✅ 成立（`C:135` `R3-unproven / source_availability_limited` 且"不得低于 archive"） |

### 1.2 未修好的四条（引原文）

**A · OS1-2 / D-S1-3：不动点的判等对象仍然没有定义——原攻击的正是这句话。**
`C:181` T06：「冻结 manifest、contract、算法版本和 tie-break，两次重跑 canonical projection；**关键字段差集非空即 FAIL**」。全文没有一处定义 `canonical projection` 含哪些字段（`C:41-46` 定义的是**单元**的 `unit_version_id / semantic_fingerprint / source / predecessor / role`，不是 Claim 投影；`C:158` K7 也只说"确定投影重跑必须一致"）。而 S1 攻击的原文正是：「方案没有定义'语义一致'的**可计算规范形**，也没有说明哪些字段被排除后仍足以证明同一抽象」（`overturn-S1.md:30`）。决议栏 `C:229` 记为"已修复"，但**攻击语句可以原样再打一遍**。后果不是文字问题：T06 是 K7 的唯一验证，而 K7 是"凭空断言"的唯一去路（`C:158`"任一无法回指的差集即失败"）——判等对象由实现方自选，等于让被验方决定"什么算没变"。
最小修法：在文档里钉死 `canonical_projection(claim) := {claim_id, statement_sha256, claim_type, assertion_mode, authority_tier, layer, blocking, requires_owner, evidence_state, sorted(conflict_with), source[revision,path,selector,anchor_occurrence,sha256], sorted(support_set), sorted(counterexample_set), inference_type, disposition}` 为唯一比对对象；未列字段的变化必须显式记为"允许差异"并逐条列出。

**B · OS1-6：schema 落地路径仍是空的，且方向比 S3 更糟——需要的不是"不塞进 claims[]"，而是一次闭合枚举扩值 + 多张新表。**
`C:113`：「receipt 不塞进 `claims[]` 冒充 Claim，而使用**独立 `receipts` 宿主或经批准的兼容 schema**」。这条躲开了 S3 被攻击的具体动作（把 receipt 写进 claims），但没有补上攻击要求的其余部分——S1 原句：「S3 没有给 **schema version、迁移规则、旧 renderer/verify 兼容方式和原子升级测试**」（`overturn-S1.md:75`）。实测说明缺口比"宿主"更大：
- `C:70` 的 P0 依赖「`assertion_mode` 含 **negation / prohibition**」，而 `verify.py:96` 把该字段**闭合枚举**为 `{fact, conditional, gap}`（F1）——**这两支在现 schema 下不可表示**，必须扩值；扩值即 `0.2 → 0.3` 迁移。
- `C:24/95/103/135/145/152` 新增 `disposition / inference_type / support_set / falsifier / sleep_epoch 字段组 / R3-unproven / durability_receipt / must_not_lose / unit graph`——**≥ 10 类新对象，文档只给了 1 句"独立宿主或经批准的兼容 schema"**（F2 还表明：加了也不会被检查，因为 `verify.py` 只查缺字段、忽略多字段）。
- 该迁移是 **Governance Gate 事项**：账本自身声明 `schema_version: 0.2`、`canonical_state: false`，且 `permitted_existing_edits` 不含 `verify.py`（F5）。`C:` 通篇没有提出这一次授权请求——它把"需要批准"写在了 erase 与根入口上，却没写在**让自己无法落库的 schema** 上。
判定：OS1-6 应从"已修复（设计）"降为"未修复——依赖未申请的 0.3 迁移"。

**C · D-S1-2 / D-S3-5：识别器没有消失，只是从"被否决的 NLP 全仓扫描"搬成了"被验方自标的 `role`"。**
决议栏 `C:249`：「识别器只读机器字段与外部 registry，不做被否决的全仓 NLP 猜测」；`C:184` T09：「用机器字段枚举 P0：tier、blocking、Owner Gate、**negation**、conflict、**stop**、GAP」。但 F1/F2 显示：`Owner Gate / negation / stop / recovery entry` 四类**都没有可判字段**（`assertion_mode` 只有 `{conditional, fact}`；没有 `is_stop_condition`；GAP/UNRESOLVED 住在 `gaps:` 区不是 claim，共 5 项含 `GAP-LIVE-FRESHNESS`）。于是这四支只能靠 `C:45` 的单元级 `role: ... | gate | conflict | negative_evidence | ...` 标注——**由巩固方自己填**。这正是 D-S3-5 的原始机制："零丢失可以靠缩小清单达成"，只是清单从"扫描器认识的句子"变成"标注者愿意写的 role"。
附带硬证据（F4）：按现字段能枚举的 P0 只有 **16/25**，且与入口 L0 的 16 条**不重合**——`NMC-0015`（黑板来源、`current`、已在 `NAMING_STATUS.md` L0）**不在 P0 内**。所以 T09 今天跑起来会给出"P0 全绿 + 一条 L0 断言不受保护"的结果。
判定：未修好。修法：①给 P0 的 7 个来源各配一个**可判字段**（`assertion_mode` 扩 `negation/prohibition`；新增 `is_stop_condition`、`recovery_entry`；GAP/UNRESOLVED 作为可枚举来源集合）；②显式声明 `P0 ⊇ {claim | expected_layer(claim) == L0}`（把 F4 的反例封住），并要求任何 `role` 标注变更走 Reviewer 抽查而非单方写入。

**D · D-JOINT-1：9 类变异没有覆盖本方案自己新造的两条逃逸路径。**
`C:192` T17 要求 `M01–M09` 9/9 捕获，`C:252` 记 D-JOINT-1 为"已修复（设计）"。但变异表 `C:198-208` 全部攻击**产物内容**，无一攻击**记账装置本身**：
- `M09`（`C:208`）注入的是「只被 bundle/path prefix 扫到、**无 Claim 与 disposition** 的单元」。可新机制里"有 disposition"就能闭合（K5/T10），于是写一行 `disposition: not_consolidable` 就永久逃逸——**M09 恰好绕开了 N1**。
- 没有一条变异测试"枚举器/parser 版本变化导致分母缩小或单元合并"（N2）。
判定：机制修复成立、验收修复未成立。且按 `C:214`「任何 `NOT_RUNNABLE` 不得算绿」+ `C:295`「尤其 bundle 自登记恒真门尚无已运行独立夹具证明修复」，本轮**任何**标"已修复"的门都还不构成验收证据——这不是新缺陷，但说明 `C:285`「本轮没有'不采纳'的致命攻击；所有攻击要么进入机制修复……」在措辞上把"机制改写"与"修复证明"合并了。建议全表统一为三态：`已修复（可验证）/ 已修复（设计，未验证）/ 未修复`。

---

## 2. ② 新增致命缺陷（三份提案 + 三份推翻 + 一复审都没提过）

**N1（致命）· `not_consolidable` 自登记 = bundle 自登记的逐单元复活，K5/T10 可被平凡满足。**
`C:24` 把 `not_consolidable` 列为合法处置；`C:156` K5 与 `C:185` T10 的闭合边集是「claim / support_set / receipt / **disposition** / GAP」。攻击 `C:48` 明确禁的是「bundle、目录扫描或 path prefix 自登记**不得计入处置**」——理由是"这类登记不需要读过内容"。但对任意单元写 `disposition: not_consolidable` **同样不需要读过内容**。给定 F6 的 ~1.1 万散文单元，一个实现只要对每个单元吐一行 `not_consolidable`，就能让「未分类必须为 0」恒真，同时一个 claim 都不产。这是"恒真门"在设计升级后被**重新引入**，且比原 bug 更隐蔽：它不是代码不可达分支，而是**语义上合法但空洞的取值**。文档自己在 `S2` 时代写过"它使'没处理'和'忘了'在账上可区分"——区分是对的，但没规定它**不能用来交卷**。
修法（四条同时上）：① `not_consolidable` **不得**闭合 P0 / P1 单元；② 必须带 `reason_code ∈ {density, permission, semantics_too_rich, tooling_missing, cost}` + 一句可核对理由；③ 占比设硬顶（模板：全库 ≤ 5%，普通类内 ≤ 20%），超限即 K5 FAIL；④ 每个 `reason_code` 至少一条 Reviewer 抽查（可否证："这个单元里有一条判断没进任何收据"）。

**N2（致命）· 分母的生成器仍握在巩固方手里：只禁了"改产物"，没禁"改代码"。**
`C:30`「分母必须由**巩固过程之外的枚举器**生成」、`C:177` T02「巩固产物不得写入分母」——但枚举器是**一段住在同一仓库、由同一批 Agent 编写和修改的 parser**。`C:103` 只记录 `algorithm_version`，没有任何门问："这一轮 `algorithm_version` 变了，哪些 `unit_version_id` 消失了、被合并了、或从未被产出？" 分母缩小一次，K5 的"未分类 = 0"就自动满足一次。`C:48` 要求「结构拆分造成的 ID 变化必须通过 `predecessor / semantic_fingerprint` 显式解释」，但这是**同一轮内**的解释义务，跨轮的枚举器变更没有对账对象。
修法：新增 `M10` 变异 + `T18`：取上一轮 `unit_registry` 快照，本轮枚举器版本变更后必须产出**双射审计**——每个消失/合并的 `unit_version_id` 要有 `predecessor` 链与理由；未解释消失 ≥ 1 即 FAIL。并把"枚举器变更"本身列为 Governance 可见事件（写入 cycle receipt 顶部，与 `first_failing_gate` 同级）。

**N3（致命）· 三算子在当前 validator 下只有 `archive` 勉强可表示，`weight` 无处可写；且 P0 与 L0 互不识别，现网已有反例。**
- `weight`：`C:131` 定义它"只改变检索权重与默认可见性，**不改变** authority、锚点或权威"。但 F2/F3 给出三难：改 `layer` → `verify.py:91` 报 `schema_error`；只改入口呈现 → `verify.py:236-239` 报 `view_mismatch`（`expected_layer` 只认字段，不认权重）；都不改 → T13 的「**无收据降权**必须变红」（`C:188`）没有可判对象。而 `required` 字段集里没有权重字段，F2 又表明**加了也没人检查**。所以 `weight` 目前是**语义无宿主算子**，K9/T13/M05 的可检出性全部悬空。
- P0 ↔ L0 脱钩（F4）：`NMC-0015` 在 L0 却不在 P0 ⇒ 按 `C:132`（`archive` 前置"非 P0"）它**可被合法归档**，而归档后入口缺它 ⇒ `view_mismatch`。也就是说，`C:` 的遗忘门与仓库现有的视图门**在同一份现网数据上互相矛盾**，不是假想夹具。
修法：①把 `retrieval_weight` 提为 0.3 schema 的必填字段并让 `verify.py` 检查"P0 的权重下限"；②定义 `P0 ⊇ {expected_layer == L0}` 并加一条结构门做闭包检查；③在文档里承认三算子的可执行性依赖 0.3 迁移（与 N2/B 项同一次授权请求）。

**N4（致命，且把"预算未决"从行政项升级为阻塞项）· 逐单元图闭合的成本没有上界，实测已在"账本 ≈ 语料"量级。**
按 `C:` §1.2 自己的规则展开 F6：131 个枚举文件 → 散文 ≈ **1.1 万**单元，JSON 浅层记录 ≈ 1.5 千，再加 `C:35` 规则 4「版本快照按 revision 中的记录项枚举」把 411 的 100 个修订展开，量级继续上升。每个单元至少落 `unit_version_id`(64) + `semantic_fingerprint`(64) + `source{6 字段含 sha256}` + `predecessor` + `role` + 一条边 ⇒ YAML 里保守 **200–400 B/单元**，registry ≈ **2.5–4.5 MB**，而整个命名材料实测 ≈ 5.28 MB（`S2 §0` 口径，含 3.14 MB JSON）。即：**为回答"能否从压缩重建上下文"而造的收据图，规模与被巩固对象同量级，且每个 `sleep_epoch` 重复产出**。`C:36` 只豁免了机器 blob（"不强制为每个字节制造细粒度 Claim"），散文与版本快照没有豁免；`C:218` 要求"规模、保真、覆盖、差分、遗忘、成本"成对报告，但成本**没有门**——因为预算被记成"仍未决"（`C:282`）。缺预算不是"少写一个数"：K5/T10 在没有分轮配额与"历史快照只算 hash 不逐单元发收据"这类规则时**实践上不可满足**，于是必然滑向 N1（用 `not_consolidable` 交卷）。**两个缺陷同源，合成稿把它们分别放在了"缺陷已修复"和"待决事项"两栏。**
修法：给"处置密度"设规则而非口号——历史 revision 默认按 **hash 普查 + 结论收据**（文件/修订级一条，不逐记录），只有 `must_not_lose` 命中或语义变化（`semantic_fingerprint` 漂移）时才下推到单元级；模板值：单元级收据总量 ≤ 语料字节的 30%。

---

## 3. ③ 四项"仍未决"该不该标未决

结论：**只有第 2 项的一半是真未决；另外三项是"没做"被标成"不能定"。**

**1）renderer / 可再导出（`C:262` "F1-S2 仍未决"）→ 应拆两半，可解的那半现在就能做。**
未决栏理由：「`render.py/sleep.py` 当前不存在，不能声称判据已满足」——作为"证据未得"是对的，作为"待决"是错的。仓库里**机器可检查的视图契约已经存在**：`verify.py:59-68` 的 `expected_layer`（字段 → 层）、`verify.py:220-223` 的能力包 `render_path` 比对、`verify.py:240-241` 的"L0/L1 必须带来源角色短标"。把这三段反过来用就是渲染器：从账本生成 (placement, order, capability list, 短标格式)，与已提交视图做**只读差分**。这不需要写任何受保护文件（`NAMING_STATUS.md` 不在 `permitted_existing_edits` 里，F5），因此**不属于 Gate 事项**，是纯新增脚本。
→ 应改为：`T08a 结构差分（可立即交付，Phase A 合法）` + `T08b 视图接管/写入正式入口（真未决，走 UNRESOLVED-3）`。

**2）账本 hash 独立托管（`C:281`）→ 一半可解，一半真未决，应拆行。**
可解：把 `ledger_sha256` 写进每轮 cycle receipt 与提交信息（git 对象内已存在内容寻址），解决的是**"账本被改而无人知"的可检出性**——这是 `overturn-S3.md:110` C9-S3 原本关心的东西。真未决：**异失败域托管/灾难恢复**，`C:145` 自己规定"同磁盘副本不自动算独立失败域"，而仓库无 remote（GAP-01），必须 Owner 授权 push/远端方案。现在一行里混着两件事，导致可解的那件被未决的那件冻结。

**3）每轮资源预算（`C:282`）→ 不该标未决。**
理由栏：「应由执行 Issue 冻结每轮时间、token、Agent 与全量/抽样测试预算；本提案不擅自设值」。但预算是**工程参数**，不触碰权威、Owner 决定或 Canonical 晋升；本文档对**质量**阈值拒绝给数（正确，交 Owner）却对**成本**连模板都不给，与它自己引用的纪律（`C:164`"压缩率只能与…成对报告"、`C:276`"模板阈值不冒充普遍安全线"）不对称——给模板值并标"待冻结"完全合规。更实际的是：见 N4，缺预算会让 K5/T10 实践上不可满足并直接诱发 N1。**该项严重性被错标为"待决"，实为"未做"。**

**4）既有不可恢复 Claim 的过渡处置（`C:283`）→ 不该标未决，该交决策表。**
理由栏：「具体 6 条 Claim 的逐条迁移需 Owner/Governance 决定」。6 条可枚举（实测 `reconstructability: unavailable_from_outer_clone`：`NMC-0013, 0014, 0015, 0016, 0022, 0024`，见 `overturn-S2.md` E6），每条要 Owner 拍的其实是一列布尔：**是否继续留在 L0 / 是否允许进规则 support_set / 是否随 GAP-01 解除自动转正 / 复核触发事件**。把这张表填成草案交给 Owner，是 `GOAL.md` 与 AGENTS.md §3（"不要让影响后续工作的 Owner 意图只存在于私人聊天"、"平台能力暂时无法写入某表面时，选最接近且公开可恢复的位置记录"）要求做完的动作；不写草案而标"未决"，等于把可做的事挂在一个不可控的等待上。注意 `NMC-0015` 同时触发 N3（在 L0、非 P0）——它不是抽象的"6 条之一"，是**今天就会与遗忘门相撞**的具体一条。

---

## 4. 判定与建议动作

1. **总判定**：`C:` 的机制层是三方里唯一同时具备"分母外部化 + 抽象证明义务 + 三算子绑可恢复性 + 变异注入"的版本，其中 **17 条修复我认可**（OS1-1/4/5、D-S1-1/4/5/6、D-S3-1/3/6/7、F1-S1、F3-S1、F4-S1、F2-S2、F3-S2、F4-S2）；但**验收层仍不成立**——`C:285` 把"进入机制修复"与"修复已证明"合并陈述，而按 `C:214` 自身的 `NOT_RUNNABLE` 规则，本轮没有一条门可算绿。
2. **必须改文本的 6 处**：OS1-2/D-S1-3（定义 canonical projection 字段集）、OS1-6/D-S1-2/D-S3-5（把 P0 七个来源各配可判字段 + 申请 0.3 迁移）、D-JOINT-1（补 M10/M11 变异：`not_consolidable` 交卷、枚举器缩分母）、`C:285` 与决议表改三态标签、`C:262/281/282/283` 四项按 §3 拆分降级、`C:131-133` 承认可执行性依赖 0.3 schema。
3. **必须做的工程动作（顺序即优先级）**：(a) 只读夹具证明现覆盖门恒真（不改 `verify.py`）；(b) `render.py --check` 只读差分（T08a）；(c) `unit_registry` 外部枚举器 + 跨版本双射审计（T02/T18）；(d) 一份**合并的** 0.3 schema + 修门 + 视图接管授权请求（把散在 §1.2/§1.3/§1.5 里的隐式需求变成一张 Gate 单）。前两项是纯新增文件，Phase A 合法，不该被后两项的授权等待冻结。
4. **我不再争的**：`C:26` 取消第四条层轴、`C:251` 不继承静态规模数字、`C:194` 小样本只否证——这三条比我原稿更严格，接受，并撤回 `overturn-S2.md` 中与之冲突的表述（我在 `S2 §0` 里自报的密度表口径缺陷由 `C:251` 的 census 规则解决）。
