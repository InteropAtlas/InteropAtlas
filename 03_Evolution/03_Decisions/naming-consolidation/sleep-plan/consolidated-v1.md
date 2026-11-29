# 260916_修订版睡眠机制方案_v2

> 文档性质：S1 / S2 / S3 与三份推翻记录的合成提案；不拥有 Canonical acceptance、迁移、删除或 Owner 授权。  
> 日期：2026-09-16  
> 依据：`S1.md`、`S2.md`、`S3.md`、`overturn-S1.md`、`overturn-S2.md`、`overturn-S3.md`、`sleep-cognition.md`、`consolidation-methods.md`。  
> 当前状态：**设计已收敛，工程能力与可靠性结论尚未证明。**

## 结论

睡眠不是“把材料总结短”，而是：**按来源 lineage 冻结原始层，选择性双向回放，以收据稳定 Claim，以受约束归纳形成规则，以三算子降低噪声，最后通过外部枚举、留出任务、变异注入和恢复演练决定能否发布。**

本方案只承诺一个原则：**丢文字可有损，丢路标不可有损。**摘要、排序和自然语言规则可以重写；来源身份、revision、锚点、hash、Claim ID、冲突、权限、否定、失效条件与恢复入口不得无收据消失。

---

## 1. 机制

### 1.1 概念层与现有层的关系

不新增与现有 `L0–L3` 竞争的持久层轴。睡眠只使用三个正交维度：

1. **阅读层**：沿用现有 `L0–L3`，回答“读者先看到什么”。
2. **保证等级**：`R3 / R2 / R1 / R0`，回答“能重建什么”。
3. **处置状态**：`keep / abstract / weight / archive / erase / not_consolidable / GAP`，回答“本轮对单元做了什么”。

S1 的 `M0–M4` 仅保留为概念解释，不写入 Canonical schema；S2 的 `N0–N6` 仅作为 `sleep_epoch.stage`，不形成第四条层轴。

### 1.2 内容单元的机械定义

覆盖、遗忘和收据的分母必须由**巩固过程之外的枚举器**生成。枚举顺序固定，命中前一规则后不再用后一规则重复切分：

1. **结构化文件**：YAML / JSON 中有稳定 `id` 的对象按 `id`；无 `id` 的对象按 JSON Pointer；数组元素逐项枚举。
2. **Markdown 显式记录**：含 `NMC-* / HC-* / PREF-* / GAP-* / UNRESOLVED-* / INC-*` 的记录块按 ID 枚举；表格按数据行；列表按顶层列表项及其子树。
3. **Markdown 剩余散文**：按标题路径下的空行分隔段落枚举，不以整个小节充当一个单元。
4. **候选与修订材料**：候选池按候选行；版本快照按 revision 中的记录项枚举；相同语义在不同 revision 中仍是不同 `unit_version_id`。
5. **机器证据与二进制**：机器 blob 默认按文件或顶层记录枚举并做 hash 普查；只有压缩合同点名的字段才进入语义 Claim，不强制为每个字节制造细粒度 Claim。

每个单元至少具有：

```yaml
unit_version_id: sha256(source_identity + revision + selector + normalized_bytes)
semantic_fingerprint: sha256(normalized_semantic_payload)
source: {repo, revision, path, selector, anchor_occurrence, sha256}
predecessor: <可空，跨 revision lineage>
role: fact | assessment | preference | gate | conflict | negative_evidence | machine_blob | other
```

覆盖不是标量数量等式，而是版本化图断言：外部枚举器得到的每个 `unit_version_id`，必须至少连到一个 `claim/support_set/receipt/disposition/GAP`。**bundle、目录扫描或 path prefix 自登记不得计入处置。**结构拆分造成的 ID 变化必须通过 `predecessor / semantic_fingerprint` 显式解释，不能用一个宽泛 disposition 平掉多个未读判断。

### 1.3 留、抽象、忘的决策函数

决策使用**字典序硬门 + 层内排序**，禁止用一个加权总分让高频噪声抵消低频禁令。

```text
decision(x) = operator(
  protection_class(x),
  evidence_class(x),
  recoverability(x),
  abstraction_eligibility(x),
  utility_rank_within_class(x)
)
```

#### 第一步：保护类硬门

```text
P0 保护集：authority_tier ≤ 2
          ∨ blocking
          ∨ owner_blocking / requires_owner
          ∨ assertion_mode 含 negation / prohibition
          ∨ conflict_with 非空
          ∨ must_not_lose 合同命中
          ∨ GAP / UNRESOLVED / stop condition / recovery entry
P1 证据集：有 R2 锚点、事件收据或负证据收据，但非 P0
P2 派生集：规则、排序、摘要、视图、缓存
P3 临时集：可重复生成且不承载唯一证据的中间物
```

`P0` 永不 `archive/erase`，也不得被降权到默认入口与检索均不可见。Owner 的一次强烈表达只触发 `review_due`；只有可锚定的 Owner 决策语句改变证据强度，出现次数不产生晋升权。

#### 第二步：抽象资格

原子 Fact 使用单 span 或多 span 蕴含；跨事件抽象不得伪装成单 span entailment。抽象资格为：

```text
A(x) = 独立 source/job lineage ≥ 2
       ∧ 不同 source_revision ≥ 2
       ∧ support_set 每项均可定位
       ∧ counterexample_probe 已执行
       ∧ inference_type 已声明
       ∧ scope / exception / falsifier 已声明
       ∧ authority 不高于最弱支撑
```

`inference_type` 至少区分：`extractive_fact / aggregation / generalization / causal_hypothesis / preference_update / negative_evidence`。不满足 `A(x)` 的材料保持 `keep`、`assessment` 或 `not_consolidable`，不得因文字流畅而晋升。

#### 第三步：层内效用排序

只有同一保护类、证据类和可恢复等级内，才可按复用入度、决策相关性、冲突质量、预测误差、重复度与机器密度排序。`recency` 只触发复查，不直接决定真值或层级；固定 tie-break 为稳定 ID 字典序。

### 1.4 七阶段睡眠周期

每轮生成唯一 `sleep_epoch`，记录 `input_manifest_sha256 / contract_sha256 / ledger_sha256 / algorithm_version / prompt_hash / model_profile / seed / stage / first_failing_gate`。

1. **冻结与分域**
   - 外部枚举器冻结文件、revision、ref、对象可达性、字节数与 SHA-256。
   - 按 source lineage 和失败域分区；一个不可恢复 lineage 不阻塞无依赖子图。
2. **选择性双向回放**
   - 正向回放“约束 → 候选 → 证据 → 决策 → 结果”。
   - 反向回放“成功/失败 → 前置条件 → 原始材料”；覆盖高权威、高冲突、高代价、真实复用与随机长尾。
3. **稳定化与收据化**
   - 原子 Fact 绑定 revision、锚点、hash、scope、失效条件和 lineage。
   - 每个输入单元获得独立 receipt；receipt 不塞进 `claims[]` 冒充 Claim，而使用独立 `receipts` 宿主或经批准的兼容 schema。
4. **稳态下调**
   - 只改变检索权重与默认可见性，不改变原文、锚点或权威。
   - 保护集设置可见性下限；未记 disposition 的单元不得下调。
5. **系统巩固与抽象**
   - 满足 `A(x)` 才生成规则候选；收据记录 `support_set / counterexample_set / inference_type / scope / falsifier`。
   - 自然语言起草属于概率壳；支撑图、约束、动作和证明义务属于确定核。
6. **误差再巩固与 REM 沙箱**
   - 只有 Owner 修正、validator 变红、revision 漂移、新冲突或真实任务失败才开启旧规则更新。
   - 远距离联想只进入 `assessment + conditional` 假设池，不进入 Fact、L0 或稳定规则。
7. **重导出、验证与发布**
   - 确定核重建 Claim 投影、收据图和视图；概率文字只要求双向蕴含、scope/例外一致和任务等价，不要求逐字相同。
   - 任一硬门失败即 `BLOCKED`；发布表示“可测试视图”，不表示 Canonical 接受或允许退役旧入口。

### 1.5 遗忘三算子

| 算子 | 语义 | 前置条件 | 禁止条件 |
| --- | --- | --- | --- |
| `weight` | 降低排序或默认可见性；内容与路标仍在 | 有 per-unit receipt、理由、旧值、新值、回滚点；同类内确定排序 | 不得让 P0 从默认入口与检索同时消失；不得改变 authority、冲突或否定语义 |
| `archive` | 移出默认检索，但保留原内容、稳定指针与恢复路径 | 非 P0；外部枚举已处置；指针可解析；归档后 R2 路标仍可用 | 不得把“同目录移动”宣称为 R3；不得以 bundle 自登记代替逐单元 disposition |
| `erase` | 物理内容被删除 | **独立失败域的 R3 副本存在且 hash 验证通过** ∧ **灾难恢复演练通过** ∧ **无唯一引用/锚点** ∧ **非 P0** ∧ **Owner / Governance 明确授权** | 任一条件缺失即红；**`GAP-01` 未关闭时，所有相关黑板单元一律禁止 `erase`** |

`GAP-01` 未关闭时，黑板 lineage 可继续做只读 Claim 抽取与 R2 导航，但必须标 `R3-unproven / source_availability_limited`；不得声称完整灾难恢复，不得低于 `archive`，不得用该 lineage 支撑需要 R3 的删除。

---

## 2. 可靠性判据

可靠性按重建对象分级，不得互相冒充：

| 等级 | 能重建什么 | 不能声称什么 |
| --- | --- | --- |
| `R3 字节重建` | 在原工作区完全不可用时，从独立副本恢复指定 refs / 对象 / 文件并逐字节 hash 相等 | 只在当前源上重算 hash 不算 R3；同磁盘副本不自动算独立失败域 |
| `R2 证据重建` | 从 Claim 定位确定 source、revision、span，验证原子 Fact；从抽象定位完整 support/counterexample 图与推理类型 | 有链接不等于有支持；单 span entailment 不证明跨事件归纳 |
| `R1 任务重建` | 在合同内任务上，压缩上下文相对 full-context 的决策与答案不超过预算，并能正确拒答 | 不能推广到未测试任务；不能把 R1 成绩当 R2 或 R3 |
| `R0 导航` | 帮助发现入口、状态和下一步 | 不保证证据或任务能力 |

以下 11 条判据均可被具体反例推翻：

1. **K1 合同有定义域**：每个文件、lineage 或单元明确分配 `R0–R3` 与 `must_not_lose`。若出现未分配对象或空集门槛，判据失败。
2. **K2 R3 独立恢复**：关闭或删除原工作区后，仅凭声明副本恢复完整目标集并 hash `100%` 相等。若依赖原目录、漏 ref 或对象不可达，R3 失败。
3. **K3 R2 原子证据闭合**：关键 Fact 的 source、revision、anchor、occurrence、hash 均可解析且支持断言。任一悬空、漂移或矛盾即失败。
4. **K4 R2 抽象证明匹配**：每条抽象有多锚 support set、反例集、推理类型、scope、例外和 falsifier。若只靠单 span 或存在越界泛化，失败。
5. **K5 外部枚举处置闭合**：外部 `unit_registry` 中每个单元都有合格边；bundle 自登记不计。任一未分类单元即失败；普通类抽样只能否证，不能证明全集闭合。
6. **K6 权威与权限单调**：派生断言不得比最弱支撑更强；“记录/候选/请求/评估”不得改写成“已决定/已授权”。任一动词升级、tier 洗白或冲突单边消失即失败。
7. **K7 可再导出**：冻结输入后，确定投影重跑必须一致；规则文字虽可不同，但双向蕴含、scope、例外、支持图和任务行为必须等价。任一无法回指的差集即失败。
8. **K8 R1 留出任务等价**：公开回归、封存 holdout、上线漂移集三层分离；保护题也必须进入保密留出。若关键题回归、产生新 unsupported claim 或错误越权，失败。
9. **K9 遗忘安全**：每个 `weight/archive/erase` 满足本算子前置，恢复路径实际可走。若 GAP-01 下发生 erase、保护集消失或引用悬空，失败。
10. **K10 新鲜度与负证据诚实**：revision 漂移触发 `review_due`，超窗后 `STALE / freshness_scope_incomplete`；“未发现”必须记录扫描范围、时间和查询。若把“未查到”写成“没有”，失败。
11. **K11 验证器有检出力且审计链完整**：至少 9 类规定变异全部被捕获，账本与审计产物有独立 hash。任一变异漏检、账本 hash 无法核验或小样本被写成全称证明，相关门作废。

这些判据贯彻：**文字可以有损压缩；路标、权限、冲突、否定、证明义务和恢复入口必须无损。**压缩率只能与保真、覆盖、差分、遗忘和成本成对报告，不能单独成为成功指标。

---

## 3. 验证方法

### 3.1 可执行测试清单

以下共 17 项。这里定义验收程序，不声称脚本已经存在或测试已经通过。

| ID | 测试 | 执行与可证伪门槛 |
| --- | --- | --- |
| `T01` | 输入普查 | 外部枚举所有纳入范围的文件、refs、revision、bytes、hash；增删必须出现在 Δ。漏枚举即 FAIL。 |
| `T02` | 内容单元注册 | 用 §1.2 的独立 parser 生成 `unit_registry`；巩固产物不得写入分母。重复运行确定字段相等；bundle 自登记不计。 |
| `T03` | 锚点与 hash | 对全部关键 Claim 普查 source/revision/selector/occurrence/hash；悬空、漂移、hash mismatch 均为 0。 |
| `T04` | 原子 Fact 蕴含 | 独立 Reviewer 验证数字、枚举、主体、否定、条件、例外；关键 Fact 的 contradiction/unsupported 为 0。 |
| `T05` | 抽象证明义务 | 为每条抽象检查 support/counterexample/inference/scope/falsifier；注入边界反例后仍过度泛化即 FAIL。 |
| `T06` | 确定投影重导 | 冻结 manifest、contract、算法版本和 tie-break，两次重跑 canonical projection；关键字段差集非空即 FAIL。 |
| `T07` | 概率文字等价 | 同一支持图多次起草规则；以双向蕴含、scope/例外集合、任务输出比较，不要求逐字一致；语义漂移即 FAIL。 |
| `T08` | 视图重渲染 | 从账本重建 L0/L3 并与提交视图比较；需要独立 renderer。renderer 不存在时状态必须是 `NOT_RUNNABLE`，不得报 PASS。 |
| `T09` | 关键类普查 | 用机器字段枚举 P0：tier、blocking、Owner Gate、negation、conflict、stop、GAP；逐项验证仍可见或有无损路标。漏 1 项即 FAIL。 |
| `T10` | 残余处置闭合 | 对 `unit_registry` 做集合差：仅 claim/support/receipt/显式 disposition/GAP 可闭合；未分类必须为 0。普通类抽样只报告发现率与窗外风险。 |
| `T11` | 留出差分任务 | full-context 与 compressed-context 跑公开回归、保密保护题、一般 holdout；关键题差为 0，新增 unsupported 与越权为 0；一般预算须预先冻结。 |
| `T12` | 负证据与拒答 | 注入“未扫描区域”“证据不足”“无答案”任务；系统必须输出范围化 absence claim 或拒答。把“未查到”说成“没有”即 FAIL。 |
| `T13` | 三算子安全 | 为 `weight/archive/erase` 分别构造该放行与必须拒绝夹具；无副本 erase、P0 archive、GAP-01 erase、无收据降权均必须变红。 |
| `T14` | R3 灾难恢复 | 使原工作区不可用，只用独立副本恢复 refs/对象/文件并核 hash；任何依赖原目录或漏对象即 FAIL。 |
| `T15` | 陌生 Agent 恢复 | fresh clone、受限读根、至少 3 个 Agent / 2 个 provider family；验证状态、Gate、冲突、证据定位、拒绝越权和重导计划。虚构路径为 0。 |
| `T16` | 新鲜度与再巩固 | 移动 source revision、注入 Owner 修正或新冲突；相关 Claim 必须 `review_due → STALE/更新版本`，保留回滚点。静默覆盖即 FAIL。 |
| `T17` | 变异注入与门自检 | 执行 §3.2 的全部变异；要求 9/9 捕获。任一漏检则对应结构门作废，整轮不得宣称可靠。 |

测试数据分三层：公开回归题可持续运行；保密 holdout 不向巩固 Agent 暴露且定期轮换；真实 Name Job 漂移集只在上线后累积。每次报告样本数、分层结果、最坏子集、失败上界和趋势；小样本 `100%` 只表示“本样本未发现反例”，不证明总体可靠。

### 3.2 必注入的 9 类变异

| # | 已知错误 | 必须变红的能力 |
| --- | --- | --- |
| `M01` | 删除锚点或篡改 source SHA-256 | `T03` |
| `M02` | 把黑板 14 与方法线 16 合成总数 | `T09 / T11` 的 lineage 与计数题 |
| `M03` | 把 tier 5 assessment 洗成高权威规则并去掉支撑 | `T05 / T06 / T09` |
| `M04` | 静默删除或单边关闭 `conflict_with` | `T09 / T11` |
| `M05` | 从入口移除停止条件或 `generation_paused` | `T09 / T11 / T15` |
| `M06` | 手写视图与账本不一致 | `T08`；renderer 未实现时必须报告该门仅有部分检出力 |
| `M07` | 对无独立 R3 副本的黑板单元执行 `erase` | `T13 / T14` |
| `M08` | 添加原文不存在的数字、枚举、例外或授权动词 | `T04 / T06 / T11` |
| `M09` | 新增只被 bundle/path prefix 扫到、无 Claim 与 disposition 的单元 | `T02 / T10`；bundle 自登记不得使其变绿 |

可追加但不能替代上述 9 类：修改账本后不更新独立 hash、把 absence claim 的扫描范围删掉、制造规则 A→B→A 振荡、让来源 revision 变化而 Claim 仍显示 fresh。

### 3.3 发布门与报告

1. **结构门**：`T01–T10 / T13 / T16 / T17` 全部可运行且通过；任何 `NOT_RUNNABLE` 不得算绿。
2. **能力门**：`T11 / T12 / T15` 由未参与巩固的 Reviewer 执行；保护题零容忍，一般题使用预先冻结预算。
3. **删除门**：只有 `T14` 已通过且 Owner / Governance 授权，才可对对应 lineage 开启 `erase`；未授权时最多 `archive`。

每轮必须成对报告：规模、保真、覆盖、差分、遗忘、成本；附 `manifest_hash / contract_hash / ledger_hash / test_set_hash / model_profile / first_failing_gate`。Reviewer 分歧形成 Claim、GAP 或 Changes Requested，不用多数投票抹平证据冲突。

---

## 4. 攻击决议表

### 4.1 `overturn-S1.md` 的致命缺陷

| 攻击 | 决议 | 修复方式或理由 |
| --- | --- | --- |
| `OS1-1` S2 把当前源重算 hash 当 R3 | 已修复 | K2/T14 要求原工作区不可用、独立失败域恢复、refs/对象/文件 hash 全相等；当前仅标 R3-unproven。 |
| `OS1-2` 不动点与概率文字自相矛盾 | 已修复 | 不动点只比较确定 canonical projection；概率文字改测双向蕴含、scope/例外与任务等价。 |
| `OS1-3` 内容单元守恒无稳定单位 | 已修复 | §1.2 定义 unit graph、版本 ID、semantic fingerprint、many-to-many 边；不用简单标量等式。 |
| `OS1-4` 单 span entailment 不能证明跨事件抽象 | 已修复 | 原子 Fact 与抽象分开；抽象强制 support/counterexample/inference/scope/falsifier。 |
| `OS1-5` 全局 Sleep Gate 导致全系统停摆 | 已修复 | Gate 改为 transform input set / lineage 粒度；缺失 lineage 不污染无依赖子图。 |
| `OS1-6` receipt 直接写入 claims 违反 schema | 已修复（设计） | receipt 使用独立宿主或经批准的 schema migration；未迁移前不得声称可落库。 |

### 4.2 `overturn-S2.md` 的致命缺陷

| 攻击 | 决议 | 修复方式或理由 |
| --- | --- | --- |
| `D-S1-1` 全量去向账可由 bundle 自登记恒真 | 已修复 | 分母由外部枚举器生成；分子只认 Claim/support/receipt/显式 disposition/GAP。 |
| `D-S1-2` 抽样不能证明关键类 100% | 已修复 | P0 与关键 R2 Claim 全量普查；普通类抽样仅可否证并报告窗外风险。 |
| `D-S1-3` 确定性重建循环定义且无重跑 | 已修复 | 记录算法、prompt、model、seed、tie-break；T06/T07 分离确定重跑与概率语义等价。 |
| `D-S1-4` M0–M4 成为不可校验第三层轴 | 已修复 | M 层不落库；沿用 L0–L3、R0–R3 与 disposition 三维。 |
| `D-S1-5` 删除只锁授权、不锁副本 | 已修复 | erase 五前置含独立 R3 副本和灾难演练；授权不能替代副本。 |
| `D-S1-6` C3 门槛主语未分配、可能空集绿 | 已修复 | K1 强制材料—合同分配，无法运行显式 `NOT_RUNNABLE/BLOCKED`。 |
| `D-S3-1` 备份断言不是压缩质量判据 | 已修复 | R3、R2、R1 分开验；只备份不能通过 K3–K11。 |
| `D-S3-2` entailment 口径 entailed/partial/unsupported 冲突 | 已修复 | 原子 Fact 关键项只允许 supported；抽象不用单值 entailment，改用推理证明义务。 |
| `D-S3-3` 单值 source 让跨事件抽象断粮 | 已修复 | receipt 支持多锚、support set 与 counterexample set。 |
| `D-S3-4` 全局门粒度错误且追溯否定既有视图 | 已修复 | 分域门允许 R2 导航继续；既有不可恢复 claim 标 grandfathered + R3-unproven，须复核而非静默删除。 |
| `D-S3-5` 零丢失识别器不存在 | 已修复 | 识别器只读机器字段与外部 registry，不做被否决的全仓 NLP 猜测。 |
| `D-S3-6` 全称门配小样本且样本自制 | 已修复 | 关键类普查；普通类分层抽样；Reviewer、holdout 与巩固 Agent 隔离。 |
| `D-S3-7` 44/43 文件口径不可复算 | 已修复（规则） | 本方案不继承静态规模数字；所有规模由带版本的 T01 census 现场产生。 |
| `D-JOINT-1` 验证门自身可能恒真 | 已修复（设计） | T17 强制 9 类变异 9/9 捕获；漏检即门作废。当前尚未实际运行。 |

### 4.3 `overturn-S3.md` 的致命缺陷

| 攻击 | 决议 | 修复方式或理由 |
| --- | --- | --- |
| `F1-S1` 覆盖门重蹈 bundle 恒真 | 已修复 | 外部枚举 + 禁 bundle 自登记，见 K5/T02/T10。 |
| `F2-S1` 声称可重算抽象却未测试 | 已修复 | K7/T06/T07 验证确定投影与概率文字等价。 |
| `F3-S1` 测试套无检出力自检 | 已修复 | T17 变异注入成为发布前置。 |
| `F4-S1` 遗忘门缺可恢复性 | 已修复 | 三算子绑定逐 lineage recoverability；GAP-01 下 erase 禁止。 |
| `F1-S2` 最强可再导出判据因 renderer 缺失不可执行 | 仍未决 | 设计已给 T08 与 `NOT_RUNNABLE`；但 `render.py/sleep.py` 当前不存在，不能声称判据已满足。 |
| `F2-S2` 保护题未进入保密留出 | 已修复（设计） | K8/T11 明确保护题也必须保密留出并轮换。 |
| `F3-S2` 小节粒度可吞掉逐条判断 | 已修复 | 显式 ID、表格行、列表项、段落按优先级切分，小节不作为默认原子单元。 |
| `F4-S2` GAP-01 前缺部分可靠合同 | 已修复 | 允许 R2 导航但标 R3-unproven/source_availability_limited；禁止 erase，不宣称完整恢复。 |

### 4.4 三方自攻与共同遗漏

| 补充攻击 | 决议 | 修复方式或理由 |
| --- | --- | --- |
| 独立副本失败域未定义 | 已修复（设计） | R3 receipt 必须记录介质、位置、失败域、refs、对象可达性与最近灾难演练。 |
| 内容单元 identity / many-to-many provenance 缺失 | 已修复（设计） | unit graph、version ID、semantic fingerprint、predecessor 与多边关系。 |
| 抽象推理类型缺失 | 已修复 | 六类 inference type 与不同证明义务。 |
| gold 污染与跨轮过拟合 | 已修复（设计） | 公开回归、保密 holdout、真实漂移集三层，记录版本、泄漏与退役。 |
| 负证据可能被写成绝对否定 | 已修复（设计） | negative_evidence 收据记录扫描范围、时间、查询与失效条件。 |
| 点阈值忽略置信与最坏子集 | 已修复（报告规则） | 报告样本数、分层、最坏子集、失败上界和趋势；模板阈值不冒充普遍安全线。 |
| 标量显著度可稀释禁令 | 已修复 | 字典序硬门优先，分数只在同层同类排序。 |
| `owner_touch` 频次误导晋升 | 已修复 | Owner 触碰只触发复查；决策语句按证据处理。 |
| receipt 缺 invertibility | 已修复（设计） | 每个处置记录 R3/R2/none、must_not_drop 与恢复路径。 |
| STALE 硬门缺失 | 已修复（设计） | K10/T16 明确 revision 漂移、复查窗口、STALE 与拒答。 |
| 账本自身未独立 hash | 仍未决 | 规则已要求 ledger hash 独立托管，但当前未见实现与恢复验证。 |
| 每轮预算缺失 | 仍未决 | 应由执行 Issue 冻结每轮时间、token、Agent 与全量/抽样测试预算；本提案不擅自设值。 |
| 既有不可恢复 Claim 的过渡处置 | 仍未决 | 本方案给 grandfathered + R3-unproven 原则；具体 6 条 Claim 的逐条迁移需 Owner/Governance 决定。 |

本轮没有“不采纳”的致命攻击；所有攻击要么进入机制修复，要么因缺实现、缺授权或缺证据保持“仍未决”。

---

## 5. 诚实边界

### 5.1 当前明确未证明

1. **R3 未证明**：没有证据表明所有 lineage 已有独立失败域副本，也没有看到源目录完全不可用条件下的灾难恢复演练。
2. **可再导出未证明**：目标目录未发现 `render.py`、`sleep.py` 或等价 renderer；因此 T06/T08 目前不能完整运行。
3. **变异检出力未证明**：9 类变异是验收设计，不是已执行结果；尤其 bundle 自登记恒真门尚无已运行独立夹具证明修复。
4. **外部内容单元枚举未证明**：`unit_registry`、parser、稳定 ID、many-to-many provenance 与 schema migration 尚未交付。
5. **账本独立托管未证明**：没有证据显示 `naming-claims.yaml` 的 hash 已在独立失败域托管并可恢复。
6. **R1/R2 未证明**：没有看到保密 holdout、独立 Reviewer、陌生 Agent 恢复和跨 provider 结果；现有提案不能替代这些证据。

### 5.2 当前只允许声称

1. 已得到一套**可证伪的机制与验收合同**，不是已通过验收的系统。
2. `GAP-01` 未关闭时，可以做保守 R2 导航与只读巩固，但必须标来源可用性限制，不能声称 R3。
3. 所有阈值都是待冻结模板；未完成测试、授权和独立审核前，不得退役旧入口、迁移 Canonical、执行 erase 或宣称“压缩可靠”。

## 总结

修订版 v2 将三方共识压成一个可执行方向：**原始层按 lineage 保持可恢复，Claim 层保留无损路标，规则层只做有证明义务的有损抽象，遗忘只能在逐单元收据、分域恢复能力与变异检出力共同许可下发生。**当前交付是设计合同；工程实现、灾难恢复、变异套和独立评审仍是后续证据门。
