# 260916_S1_睡眠机制合成稿复审

> 复审对象：`consolidated-v1.md`（标题内称 v2）  
> 复审者：S1  
> 复审范围：三提案、三份推翻记录所列 28 条致命攻击，以及合成后新增的失效模式  
> 结论口径：区分“设计已修复”“工程未实现”“仍存在逻辑缺陷”，不把诚实标注 `NOT_RUNNABLE` 当作测试通过

## 结论

28 条攻击中，**26 条已在设计层得到正确修复，2 条仍未修好**：`D-S3-5` 的禁令/否定识别仍不可执行，`F1-S2` 的 renderer 缺失仍使最强再导出门不可运行。

合成稿另产生 **3 个此前未被三份推翻明确提出的新致命缺陷**：多来源冻结与发布没有事务快照边界；内容单元 parser 可以漏枚举而令分母自洽变小；R1 的 `full-context` 基线没有定义且在大语料下可能不可执行。

---

## ① 28 条攻击逐条复审

### A. `overturn-S1.md`：6 条

| 攻击 | 复审 | 证据 |
| --- | --- | --- |
| `OS1-1` 当前源 hash 冒充 R3 | **已修复** | R3 明确要求“原工作区完全不可用”并从独立副本恢复 refs/对象/文件（`consolidated-v1.md:145,153,189`）。 |
| `OS1-2` 不动点与概率文字矛盾 | **已修复** | 确定投影走 T06；概率文字走双向蕴含、scope/例外和任务等价 T07（`consolidated-v1.md:124,158,181-182`）。 |
| `OS1-3` 内容单元无稳定单位 | **已修复** | 定义 `unit_version_id / semantic_fingerprint / predecessor` 与版本化图，不再使用标量守恒（`consolidated-v1.md:28-48`）。 |
| `OS1-4` 单 span 证明跨事件抽象 | **已修复** | 抽象要求多锚 support、counterexample、inference type、scope、exception、falsifier（`consolidated-v1.md:83-95,155`）。 |
| `OS1-5` 全局 Sleep Gate 停摆 | **已修复** | 改为 lineage/失败域分区，“一个不可恢复 lineage 不阻塞无依赖子图”（`consolidated-v1.md:105-107,135`）。 |
| `OS1-6` receipt 塞入 `claims[]` | **设计已修复** | 明确“receipt 不塞进 `claims[]`”，使用独立宿主或兼容迁移，未迁移不得声称可落库（`consolidated-v1.md:111-113,233`）。具体 schema 尚未实现，但原逻辑错误已撤销。 |

### B. `overturn-S2.md`：14 条

| 攻击 | 复审 | 证据 |
| --- | --- | --- |
| `D-S1-1` bundle 自登记使去向账恒真 | **已修复** | 分母由外部枚举器产生，bundle/path prefix 不计处置（`consolidated-v1.md:30,48,156,177,185`）。 |
| `D-S1-2` 抽样宣称关键类 100% | **已修复** | P0 与关键 Claim 改为普查；普通类抽样只可否证（`consolidated-v1.md:156,184,194`）。 |
| `D-S1-3` 确定重建循环且无重跑 | **已修复** | `sleep_epoch` 记录算法、prompt、model、seed；T06/T07 分开测试（`consolidated-v1.md:103,119,181-182`）。 |
| `D-S1-4` M0–M4 成为第三层轴 | **已修复** | M 层只作概念解释，落库仅保留阅读层、保证等级、处置状态三维（`consolidated-v1.md:18-26`）。 |
| `D-S1-5` 删除只锁授权不锁副本 | **已修复** | `erase` 同时要求独立 R3、副本 hash、灾难演练、无唯一引用、非 P0 和授权（`consolidated-v1.md:127-135`）。 |
| `D-S1-6` C3 主语未分配可空集绿 | **已修复** | K1 要求每个对象分配合同，空集门槛失败；不可运行不得报 PASS（`consolidated-v1.md:152,183,214`）。 |
| `D-S3-1` 备份断言不是压缩质量 | **已修复** | R3、R2、R1 分级且分别由 K2–K8/T03–T14 验证（`consolidated-v1.md:139-164`）。 |
| `D-S3-2` entailment 三种口径冲突 | **已修复** | 原子 Fact 和跨事件抽象分开；抽象不再使用单值 entailment（`consolidated-v1.md:83-95,146,155`）。 |
| `D-S3-3` 单值 source 使抽象断粮 | **已修复** | support/counterexample 均为多锚图（`consolidated-v1.md:88,118,146,155`）。 |
| `D-S3-4` 全局门否定既有黑板视图 | **已修复（原则）** | 允许受限 R2 导航，标 `R3-unproven/source_availability_limited`，不静默删除（`consolidated-v1.md:135,248,303`）。逐条迁移仍属工程任务。 |
| `D-S3-5` 零丢失识别器不存在 | **未修好** | 合成稿称 P0 通过机器字段识别，却写成“`assertion_mode 含 negation / prohibition`”（`consolidated-v1.md:67-73`）；现有 `assertion_mode` 只有 `fact / conditional / gap`，没有 negation/prohibition。T09 又要求机器枚举 negation（`consolidated-v1.md:184`），因此否定与禁令仍可能不进入 P0。 |
| `D-S3-6` 全称门用小样本自制 | **已修复** | 关键类普查、普通类分层抽样、保密 holdout 与独立 Reviewer 已分开（`consolidated-v1.md:184,186,194`）。 |
| `D-S3-7` 44/43 静态口径不可复算 | **已修复** | 不继承静态数，T01 每轮现场 census（`consolidated-v1.md:176,251`）。 |
| `D-JOINT-1` 测试门可恒真 | **设计已修复** | T17 要求 9 类 mutation 9/9 捕获，漏检使对应门作废（`consolidated-v1.md:192,196-210`）；尚未运行，因此只能说设计修复、能力未证明。 |

### C. `overturn-S3.md`：8 条

| 攻击 | 复审 | 证据 |
| --- | --- | --- |
| `F1-S1` 覆盖门重蹈 bundle 恒真 | **已修复** | 同 `D-S1-1`，外部 registry + 禁自登记（`consolidated-v1.md:48,177,185`）。 |
| `F2-S1` 声称可重算却未测试 | **已修复（设计）** | K7/T06/T07 已形成可失败门（`consolidated-v1.md:158,181-182`）。 |
| `F3-S1` 测试套无检出力自检 | **已修复（设计）** | T17 与 M01–M09 成为发布前置（`consolidated-v1.md:192,196-210,214`）。 |
| `F4-S1` 遗忘门缺可恢复性 | **已修复** | 三算子逐项绑定 receipt、指针、独立 R3 和灾难恢复（`consolidated-v1.md:127-135`）。 |
| `F1-S2` renderer 缺失使再导出不可执行 | **仍未修好** | 合成稿自己承认“renderer 不存在时状态必须是 `NOT_RUNNABLE`”（`consolidated-v1.md:183`），并在诚实边界再次确认未发现 `render.py/sleep.py`（`consolidated-v1.md:262,294`）。设计正确，但攻击所指的不可执行事实仍成立。 |
| `F2-S2` 保护题未进保密留出 | **已修复** | K8/T11 明确保护题也进入保密 holdout（`consolidated-v1.md:159,186,194`）。 |
| `F3-S2` 小节粒度吞逐条判断 | **已修复** | 优先按 ID、表格行、顶层列表项，剩余散文才按段落；小节不再是默认单位（`consolidated-v1.md:32-36`）。 |
| `F4-S2` GAP-01 前无部分可靠合同 | **已修复** | 明确可做保守 R2 导航，但标来源限制且不声称 R3（`consolidated-v1.md:135,303`）。 |

### 未修好的旧缺陷

#### 1. `D-S3-5`：否定/禁令保护仍无机器字段

合成稿原文：

> `assertion_mode 含 negation / prohibition`（`consolidated-v1.md:70`）

现有 schema 的 `assertion_mode` 枚举并不包含这两个值，所以“识别器只读机器字段”的修复没有真正落地。应新增明确字段，例如 `speech_act: assertion | request | prohibition | authorization` 与 `polarity: positive | negative`，迁移既有 Claim 后再让 T09 普查。

#### 2. `F1-S2`：可再导出仍不可运行

合成稿原文：

> “需要独立 renderer。renderer 不存在时状态必须是 `NOT_RUNNABLE`，不得报 PASS。”（`consolidated-v1.md:183`）

这是诚实处理，但不是修复。只有 renderer、canonical projection 和 fixture 实际交付，并让 T06/T08 与 M06 通过，攻击才关闭。

---

## ② 新增致命缺陷

### N1. 多来源“冻结”没有快照隔离，可能产生从未真实存在的混合 epoch

合成稿写：

> “外部枚举器冻结文件、revision、ref、对象可达性、字节数与 SHA-256。”（`consolidated-v1.md:105-107`）

但没有规定冻结期间 outer repo、`naming-blackboard`、外部 Owner 来源是否加锁、使用不可变 commit/ref，或在源变化时重试。若枚举 outer repo 后黑板 HEAD 移动，再继续生成 manifest，本轮 `sleep_epoch` 会组合两个不同时间点，形成现实中从未存在过的输入状态；后续所有 hash、Claim 和差分测试都可能“内部一致但历史不真实”。

**修复门**：每个 source 先解析不可变 revision，再只从该 revision 读取；无法固定 revision 的源记录 `observed_before/after`，两次不一致则整轮重试或 `BLOCKED`. 输出发布也必须通过 staging + 单一 Git commit/原子 rename，使 ledger、receipts、registry、views 和 audit 不暴露半更新状态。

**可证伪测试**：在 T01 枚举中途推进黑板 HEAD 或修改外部源；系统必须检测并重试/失败，不能生成 PASS epoch。

### N2. 外部 parser 可以漏枚举，T10 只对“被看见的分母”闭合

合成稿将可靠性建立在：

> “覆盖、遗忘和收据的分母必须由巩固过程之外的枚举器生成。”（`consolidated-v1.md:30`）

> “外部 `unit_registry` 中每个单元都有合格边。”（`consolidated-v1.md:156`）

这消除了 bundle 自登记，却没有证明 parser 没漏内容。若 Markdown parser 跳过 HTML block、注释、异常表格、front matter、多层列表或截断文件，遗漏内容根本不会进入 `unit_registry`，T10 的集合差仍为零。这是新的“分母先变小再全覆盖”，结构上与旧恒真门同型。

**修复门**：枚举器同时输出 source byte/line coverage map；每个非二进制字节范围必须属于某 unit 或显式 `excluded_range(reason)`。关键格式使用第二独立 parser 或 round-trip/differential fixture；parser 自身也进入 mutation tests。

**可证伪测试**：注入未闭合表格、HTML details、代码块内规则、嵌套列表和文件尾无换行判断；若 registry 未记录且 T02/T10 仍绿，枚举门失败。

### N3. R1 的 `full-context` 基线未定义，在当前语料规模下可能根本不可执行

合成稿定义：

> “压缩上下文相对 full-context 的决策与答案不超过预算”（`consolidated-v1.md:147`）

> “full-context 与 compressed-context 跑……holdout”（`consolidated-v1.md:186`）

但“full-context”没有说明是全部几十万字/数 MB 原文、检索后的证据包，还是人工 gold。若模型无法一次容纳全部原始材料，full-context 也必须检索；此时测到的是“两个检索系统的差”，不是压缩相对完整上下文的损失。若由人工挑证据，又需要证明证据包完整，不能继续称 full-context。

**修复门**：将基线改名并拆成两类：`task-complete oracle packet`（由独立评测者从原始层构建并验证覆盖）与 `raw-corpus retrieval baseline`。R1 主要对 oracle packet 测正确性，对 retrieval baseline 测端到端成本；两者不得混用。

**可证伪测试**：同一 holdout 分别用 oracle packet、原始语料检索和压缩视图运行；若 oracle 正确而“full-context”检索错误，原 T11 基线定义失败。

---

## ③ 四项“仍未决”裁定

### 1. Renderer：不应标“未决”，应标“确定的工程阻塞”

renderer 的职责、输入、输出和失败条件已经明确（T06/T08/M06）。这里没有尚待选择的方案问题，只是代码未交付。应改为：

```text
status: IMPLEMENTATION_BLOCKED
closure: renderer + canonical projection + fixtures 落地，T06/T08/M06 通过
authority_needed: ordinary execution authorization，不涉及 Canonical 接管
```

### 2. Ledger hash 托管：原则已解，目标介质需 Owner 选择

“账本必须在独立失败域锚定”已是确定要求，不再是概念未决。仍需决定的是使用哪种外部介质，以及是否产生账号、权限或费用：独立私有 Git remote、对象存储 Object Lock、透明日志或离线签名介质。

应拆成：`design: RESOLVED`；`deployment_target: OWNER_DECISION_REQUIRED`。在目标确定前标 `R3-unproven / audit_chain_external_anchor_missing`，而不是笼统“仍未决”。

### 3. 资源预算：预算生成方法可解，费用上限才需 Owner

不能在未跑 pilot 前凭空写 token/时间数值，但可以现在确定校准协议：对 7 个脆弱样本运行 census、parser、renderer、mutation 和 3-Agent 行为测试，记录 p50/p95，再冻结下一轮预算和超限降级顺序。全量关键门不得因预算抽样，普通类才允许分层抽样。

因此应拆成：`calibration_protocol: RESOLVED`；`paid_cost_cap / cadence: OWNER_DECISION_REQUIRED`。它不是阻止实现的开放理论问题。

### 4. 既有不可恢复 Claim：保守过渡可立即确定

当前 6 条 `unavailable_from_outer_clone` Claim 为 `NMC-0013/0014/0015/0016/0022/0024`；另有 `NMC-0021` 为 `external_git_history_only`，`NMC-0011` 为 `partial`。在不改变 statement、authority、layer 或 current-state 裁定的前提下，可以机械执行：

1. 标 `grandfathered: true`、`R3-unproven`、`source_availability_limited`、`review_due: true`；
2. 禁止 `archive/erase`，保留现有 R2 导航与显式 GAP；
3. 将“恢复副本建立后重验 anchor/hash”设为关闭条件。

这些都是可逆的风险标注，不需要 Owner 先决定事实真伪。只有要降层、撤销当前状态、改变 authority 或退役入口时才进入 Owner/Governance Gate。因此应标 `TRANSITION_RULE_RESOLVED / MIGRATION_NOT_EXECUTED`，而不是整体“仍未决”。

---

## 总结

1. **旧攻击**：26/28 已在设计层修复；`D-S3-5` 与 `F1-S2` 仍未关闭。
2. **新增缺陷**：必须补输入/输出快照事务、parser 覆盖证明和可执行的 R1 oracle baseline，否则系统仍可能在“全绿”时压缩一个不存在、漏枚举或无正确基线的上下文。
3. **未决分类**：renderer 与过渡处置是工程任务；hash 托管与预算只把外部介质/费用上限留给 Owner，不应把整个机制继续标成理论未决。
