# 260916_S2_睡眠机制最终确认（第七轮复攻 / reattack6）

> 复审对象：`03_Evolution/03_Decisions/naming-consolidation/sleep-plan/consolidated-v6.md`（v7，1032 行）
> 引用约定：`cv:NNN` = 该文件第 NNN 行；`nc:NNN` = `../naming-claims.yaml`；`411:` = `03_Evolution/01_Research/03_Tests/organization-naming-411-state.yaml`；`MER:` = `02_Runtime/02_Tools/adaptive_naming/evolution/method-experience-registry.yaml`；`NR:` = 仓库根 `NAMING_RECOVERY.md`；`BB:` = `naming-blackboard/`
> 判定范围：只判断机制方向。预算、部署、实现待办、Owner/Governance 授权与下位格式参数化不计入缺陷。

## 判定

**尚未机制级收敛。** 2 条机制级新缺陷：

- **M-1（主）**：v7 把污点闭包定义为 **artifact 结构边的闭包**，但巩固循环影响世界的主通道是**它发布的材料诱发了新的外部观察事件**。人读了循环产物之后的反应，按 v7 的字段模型必须登记为 `observation_origin` + `external_to_consolidation` + 全新 `observed_event_id`，四轴与二阶禁令全部通过。归纳可以完全建立在循环自己诱发的证据上。
- **M-2（次）**：v7 新写的闭包规则**没有定义边方向**，`祖先` 口径（`cv:108`）与 `均不可达` 口径（`cv:13/109/414/426/485`）给出相反结论；按字面不可达口径，**任何被往轮引用过的来源永久作废**，`abstraction_floor` 对本仓库不可满足（机制自噬输入）。且 `consolidation_derived`/`derivation_closure_hash` 是 T06 关键字段，但其依赖的 published-artifact registry 不在 K1/§6.2 声明的重导输入集内（`cv:127`、`cv:758`）。

---

## 0. 先核实 v7 确已修复的部分（不重复攻击）

| 我/S1 第六轮要求 | v7 落点 | 核实 |
| --- | --- | --- |
| 永久不可随 epoch 改写的因果标记 | `cv:107`（「永久因果属性，不随 epoch、path、principal、job/event、revision 或人工转录改变」）、`cv:93` | 已入合同 |
| external 改为图谓词，轮次不等式永不充分 | `cv:109`（「仅有 `created_by_epoch_id != current_consolidation_epoch_id` 永远不充分」） | 我 R7 攻击的原文判据已删除 |
| 沿祖先闭包传播、缺失不得默认 false | `cv:108`、`cv:112` | 已入（方向问题见 M-2） |
| 禁止二阶归纳 | `cv:384`、`cv:427`（`anchor.inference_type != generalization`） | 已入 |
| 三处既有闭包统一接线 | `cv:552`（erase 不得删污点 witness/祖先边）、`cv:674`（arm-U 排除 `consolidation_derived` 闭包）、`cv:980`（自产项及其派生物不进 support set） | 已入 |
| 新增跨轮自证变异 | `cv:936` `M26`，且 `cv:938` 明记「M26 当前只完成夹具合同，runner 与结果均未证明」 | 已入，未冒充 PASS |
| 台账 16/17 降级（我的 C-3） | `cv:961`、`cv:962` 状态改为「**待第 19 条关闭**」 | 已按复攻要求降级 |
| `statement_nl` 类型/字段名统一（我的残留） | `cv:741-745` 改为对象 `text/text_sha256/proposal_id` | §6.1 已修；§1.3 仍为旧串形式（见 §4 残留 R-1） |

pair witness 我按 S3 的命题复核为真（`reattack5-S3.md:38`）：取一点 `(J1,E1)`，若不存在两坐标均不同的点对，则其余点必全部落在 `J=J1` 或 `E=E1` 上；若两侧都有点，则这两点自身即构成反证。故 `cv:434-435` 是条件 1+2 的冗余而非漏网，我不攻击它。

---

## 1. M-1：污点闭包只覆盖 artifact 因果边，不覆盖「循环产物诱发的外部观察」

### 1.1 合同原文给出的谓词

`cv:108` 是污点传播的全部边词汇表：

> `consolidation_derived` 沿 `derived_from / predecessor / successor / rerun_of / replay_of / snapshot_of / mirrors_of / projection_of / summarized_from / copied_from / source_set / support_set` 的全图传递闭包传播

`cv:13` 与 `cv:109` 把它抬升为独立性的充分判据：

> `evidence_origin=external_to_consolidation` 改为 closed-world 图判据：只有在全图 predecessor/successor、派生、引用与发布 provenance 闭包中均不可达任何 `consolidation_derived` 节点时才成立（`cv:13`）

而 `cv:105` 同时禁止用唯一可能发现缺边的手段：

> 没有时，只能由版本化 job/event registry 以 `source_id + immutable revision + selector` 精确映射，禁止从文件名、revision 号、principal、时间接近或自然语言猜测

这 12 条边**全部是「存储产物之间」的结构派生关系**：一个节点在写下它的那一刻就能枚举它的父边。而「A 读了 P 之后改变主意并写下回复」不是其中的任何一种边——A 的父边指向产生 A 的那次会话/job，不指向 P。于是：

**`cv:13/109` 证明的是「registry 里没有从该节点到已发布睡眠产物的登记边」，被 v7 当作「该观察不是巩固循环造出来的」的证据。** 这是把「无登记」当「无因果」。循环恰恰是唯一能**制造**新外部观察的行动者：它决定发布什么、给谁看、以什么次序看；每一次成功改变人（或改变外部系统的行为，如 CI 因此重跑、Owner 因此改指令）就产出 `cv:411-413` 要求的 job / event / series / revision 配额。

### 1.2 为什么这是机制级，而不是实现待办 / Owner 授权 / 参数化

1. **不是 runner 缺失**：合同逐字实现（registry 齐备、签名齐备、K15 全过）后，1.3 的反例仍然绿色通过。缺陷在谓词定义本身，不在执行。
2. **不是 Owner 授权问题**：Owner 的偏好本来就是设计想要的合法外部输入。要问的不是「谁有权裁定」，而是「合同有没有一条可机检规则能把『循环自己诱发的那次偏好表达』和『独立发生的偏好表达』区分开」——现在没有。
3. **不是下位格式参数化**：`cv:92` 的 `job_role ∈ {observation_origin | mirror | summary | projection}` 与 `cv:96` 的 `evidence_origin` 三值里，没有任何值能表达「由循环外主体亲手产生、但由循环产物诱发」。**类型系统无法表达该缺陷，就表示它没有被防住**：唯一忠实的登记方式就是 `observation_origin + external_to_consolidation`。补它要新增一条轴（改模型），不是改序列化格式。
4. **代价是方向性的**：`cv:996` 已宣布「没有已识别的机制级设计分叉」，`cv:1000` 把映射轴固定为 job/event/`consolidation_derived`。照此实现的人会建成三套 registry 并宣称独立性已解决——正是 `cv:1032` 现在的口径。

### 1.3 可证伪反例（构造夹具，逐步过门）

1. 睡眠 epoch E1 巩固命名材料，原子发布 `consolidated-v6.md`、账本 view 与一份面向 Owner 的决策件；实物同构体就是 `BB:owner-decision.md`：`BB:3`「请只用直觉做标记：每行右边标「OK / 喜欢 / 不要」即可」、`BB:4`「35 个候选名字，三方独立审判后，14 个没有致命问题，其中 5 个最干净」——展示集合由循环选定。按 `cv:107`，这些发布物全部 `consolidation_derived=true`。
2. E2 起，Owner 在三次不同评审会话（不同 `origin_job_id`）对三个不同批次（不同 `observed_event_id`、`411` 状态与黑板两个不同 `source_series_id`、两个不可变 revision）给出正向标记。每条标记都是人写的，registry 中它到 E1 发布物**没有任何 `cv:108` 列出的边**；若实现者凭「会话里刚展示过该批次」补边，就违反 `cv:105` 禁止时间接近/自然语言推断的规定。
3. E3 提交 `assessment × conditional × generalization`：「在已观察样本中，Owner 对含古典语素复合形态的正向标记率高于平均」，anchors = 上述三条标记。
4. 过门逐条：K14（`cv:442`）组合合法；K16（`cv:444`）job≥2、event≥2、series≥2、revision≥2、`consolidation_derivation_roots` 为空（`cv:414`）、`derivation_closure(anchor) ∩ published_sleep_artifacts == ∅`（`cv:426`）、anchor 非 generalization 派生物（`cv:427`）、provenance hash 一致；K17（`cv:446`）不适用——operator 是 `OBSERVED_PATTERN_CONDITIONAL`，四类 P0 之外的形态不在反向扫描域内；零命中 `zero_hit_receipt` 可取得（`cv:417`）；T07 双向蕴含可过（`cv:788`、`cv:792-793`）。
5. 结论：该归纳的证据基础 100% 由循环自己的展示选择制造，v7 的每一道机械门都是绿的，而 `cv:6`、`cv:12-13`、`cv:1032` 声称已「跳出整个睡眠/巩固循环」。**若 v7 拒绝它，则实现必须使用 v7 未定义的诱发关系**——两难同 my R7 报告，但这次是 v7 新定义的闭包造成的。

### 1.4 实盘证据：这条通道就是本仓库已经真实塌过的通道

不是抽象风险。语料自己记录的失败全部落在「暴露 → 诱发反馈 → 把反馈当独立证据」这条边上，而不是 artifact 复制边上：

- `NR:15` 章节标题即「直接 Owner 反馈与生成端故障」；`NR:17` 记录的对象是**循环自己产出的审阅批次**：「Owner 对旧单词/连写审阅批次的直接反馈：整体『不太行』；Morrowrange 为明确正向例外」；`NR:21` 的既有纪律只堵形态复用：「Owner-positive 名称只允许抽象潜在品质，不得作为 Generator 的词根、后缀、音节、拼写或表面模板」。**没有任何规则把『被我们展示的偏好表达』标为循环依赖证据。**
- `411:47-55` `INC-MORPHOTYPE-OVERFIT-003`，`classification: controller_overfit_to_positive_reference`（`411:49`），mechanism `411:52-53`「Controller treated Merosophy's positive signal as evidence for a classical-root-derived morphology…」，method_review_implication `411:54-55`「suggest missing **pre-exposure** batch-level enforcement and positive-reference generalization controls」——现场给出的药方是控制**暴露前**的展示集合。v7 全文没有任何 exposure / elicitation 概念（`grep -c "elicitation\|exposure\|诱发\|曝光\|展示\|呈现" consolidated-v6.md` = 0）。
- `MER:150-161` EXP-009：observation「Repeated positive Owner feedback can cause the Controller to reproduce the surface morphology of the liked candidate, **even when the stable Skill already prohibits direct finalist-template use**」；supporting evidence `MER:161`「a second collapse after Merosophy became the reference leader」；而 reference leader 是循环自封的展示位（`411:86` `role: owner_positive_reference_leader`）。这句话本身就是「封了复制边、没封诱发边」的现场证词。
- `BB:59` 黑板自己写下的第三条结构性教训：「多 Agent『一致意见』要标注证据基是否独立（3 票一致可能只是同一测量的 3 次转述）」。v7 实现了「转述」这一半（`cv:412` 事件去重），**「同一测量」这一半——测量布置由被检验者决定——至今没有对应轴**。
- `BB:47` 的既有权威规则「外部证据晋升闸：无 >1 个独立 job 的外部证据，不得晋升 stable 规则」，v7 `cv:470` 声称恢复并加强了它。按 M-1，一轮被诱发的 Owner 反馈就能凑出 >1 个独立 job 的「外部证据」：**v7 满足该规则的条文，同时使该规则的目的失效。** 这是合同与其自称继承的既有规则之间的实质冲突，不是措辞问题。

### 1.5 v7 现有五道防线为何都不拦（逐条对照，避免"笼统说没覆盖"）

| 防线 | 为什么不生效 |
| --- | --- |
| `cv:384/427` 二阶归纳禁令 | 只禁「归纳结论再喂归纳器」。诱发反馈不是 generalization 的派生物，是新的人为事件。 |
| `cv:412` 事件去重 | 只折叠**同一事件**的多次转述；被诱发的反应按定义是新事件。 |
| `cv:107-112` 污点闭包 | 边词汇表为 artifact 结构边；且 `cv:105` 禁止用文本/时间线索发现真正缺失的那条边。 |
| `cv:552/674/980` erase / arm-U / support 接线 | 三处都以同一闭包为判据，同一个盲区复制到三处。 |
| `cv:936` M26 | 夹具是「两个历史巩固产物伪装 external」，走的正是可登记的 artifact 边；不覆盖无人可登记的诱发边。 |

### 1.6 最低修正（单一规则 + 可机检门）

1. **event 级诱发登记**：在 `observation_provenance`（`cv:89-99`）同级增加 `elicitation` 块，由 **intake 时的 source contract 产出**，禁止事后从文本推断：

   ```yaml
   elicitation:
     event_mode: spontaneous | loop_prompted_response | unknown
     prompted_by_publication_ids: [<consolidation_derived artifact ids>]
     displayed_set_hash: <sha256 of what the producer was shown, or null>
     intake_issued_by: <principal ≠ consolidator>
   ```

   规则：事件发生前其 producer 被展示过任一 `consolidation_derived` artifact（或由其选定的展示集合）即为 `loop_prompted_response`；`unknown` 不得默认成 `spontaneous`；自证 `spontaneous` 视为 `unknown`（对齐 `cv:105`「不得自我声明后立即生效」与 K15）。
2. **`abstraction_floor` 增加第 8 个合取（接 `cv:409-417`）与 `countable_job` 相应谓词（`cv:423-429`）**：`|{anchors: event_mode == spontaneous, job/event 均不同}| >= 2`。即合取门的下限只能由未被诱发的锚满足；`loop_prompted_response` 锚只能做旁证，且使用该锚的 Claim 必须在 `statement_canonical.observed_scope`（`cv:739`）显式 materialize `exposure_dependency: [<publication ids>]`，使 T06/K13 与 T07 能看见暴露依赖。缺 `elicitation` 记录 → `BLOCKED_UNPROVEN_ELICITATION`（新增状态，不得降为 external，也不得按 0 冲突放行，与 `cv:112` 同构）。
3. **测试与变异**：新增 `T27`（事件级诱发闭包与 exposure_dependency 投影）；`M27` 一条锚为对 `consolidation_derived` 展示件的回标、另一条为无关真实事件，K16 必须要么拒绝（诱发锚不足以凑 2）要么强制 `exposure_dependency`；`M27b` registry 无 intake witness 就填 `spontaneous` → `BLOCKED_UNPROVEN_ELICITATION`。
4. **台账与口径**：`cv:964` 第 19 条降为「待第 20 条关闭」，新增第 20 条＝本节缺陷；`cv:13` 的「跳出整个循环」限定为「跳出循环的 artifact 闭包」，`cv:1032` 的收敛判定相应撤回。
5. **实盘代入（可重跑）**：修正在即，`NR:17`（Owner 对审阅批次的直接反馈）、`BB:owner-decision.md` 的回标记录、`411:86` 的 reference leader 正信号，三处当前均无 intake 登记，必须返回 `BLOCKED_UNPROVEN_ELICITATION`。这与 `cv:467`、`cv:471` 现有的 `BLOCKED_*` / `NOT_RUNNABLE_*` 姿态一致：**新增该门不会夺走任何现存能力，只是不再允许把诱发反馈当作已证明的外部证据。**

```bash
# 复核 M-1 实盘锚点（本工作树可直接执行）
cd $(git rev-parse --show-toplevel)
sed -n '17,21p' NAMING_RECOVERY.md
sed -n '3,4p' naming-blackboard/owner-decision.md
sed -n '47p;59p' naming-blackboard/process-ledger-v2.md
sed -n '47,55p;84,90p' 03_Evolution/01_Research/03_Tests/organization-naming-411-state.yaml
sed -n '150,161p' 02_Runtime/02_Tools/adaptive_naming/evolution/method-experience-registry.yaml
grep -n "elicitation\|exposure\|诱发\|曝光\|展示" 03_Evolution/03_Decisions/naming-consolidation/sleep-plan/consolidated-v6.md   # 期望：无匹配
```

---

## 2. M-2：闭包未定义边方向 ⇒ 同一输入两种相反结论 + 来源逐轮永久作废

### 2.1 两套口径并存

- 传播口径按**祖先**：`cv:108`「任一祖先为 `true`，当前节点即为 `true`」。
- 门控口径按**无方向可达**：`cv:13`「全图 predecessor/successor…均不可达」；`cv:109`「完整传递闭包不命中任何已发布睡眠/巩固 artifact」；`cv:414`「任一 anchor **可达**已发布睡眠产物即拒绝晋升」；`cv:426` `derivation_closure(anchor) ∩ published_sleep_artifacts == ∅`；`cv:485`「anchor、producer job 及其全图**祖先/后继**均不可达 `published_sleep_artifacts`」。

`cv:108` 的边表里含 `source_set` 与 `support_set`，方向恰好是**从已发布 Claim 指向它的来源**；合同从未声明任何一条边的方向。于是：

- **读法 A（无方向可达，`cv:414/426/485` 的字面）**：任何被往轮 Claim 引用过的来源，都有一条边连到已发布睡眠产物 ⇒ 永远 `countable_job == false`。每跑一轮巩固，被消费过的材料即永久除名，可用外部证据池单调收缩到 0——**机制吃掉自己的输入**，`abstraction_floor` 退化为「禁止抽象」，与 `cv:366-374` 自己声明「允许」跨事件归纳、以及 `cv:1026`「两轴都只能在循环外部 anchor 上计数」直接冲突。
- **读法 B（仅祖先，`cv:108`）**：来源不被后继污染，读法 A 的自噬消失，且 M26 仍可关闭（历史自产文档的**祖先**里就有那个 epoch），所以正确的规则本来就是 B。但 `cv:414/426/485` 的措辞是错的，实现者按它们写就会做出 A。

同一份输入、两种相反裁定、合同内无 tie-breaker——这是机制级不一致（v7 新引入的），不是格式选型。

### 2.2 实盘代入：本仓库当前 25 条 Claim 的全部来源在读法 A 下即时作废

```bash
cd $(git rev-parse --show-toplevel)
grep -c "path:" 03_Evolution/03_Decisions/naming-consolidation/naming-claims.yaml   # 25
grep -o "path: [^,}]*" 03_Evolution/03_Decisions/naming-consolidation/naming-claims.yaml | sort -u | wc -l   # 10；这 10 个文件全部被 nc 账本（睡眠产物）引用
```

`../naming-claims.yaml` 本身就是睡眠/巩固 epoch 的发布账本；其 25 条 Claim 的 `source.path` 覆盖 10 个不同来源文件（`NR`、`BB:*`、`411` 状态与恢复合同等）。读法 A 下，这些来源与已发布睡眠产物之间的 `support_set/source_set` 边对每一条形成立 ⇒ 独立 job 上限为 0 ⇒ `cv:366-374` 允许、`cv:1026` 宣称可计数的跨事件归纳对本语料**不可满足**。

### 2.3 T06 输入集缺 registry（同族缺陷，一起收）

`consolidation_derived` 与 `derivation_closure_hash` 位于 `canonical_projection.source_set[].observation_provenance`（`cv:835-837`），是 K13 的关键字段（`cv:878` 明文含 `observation_provenance`）。但：

- `cv:127` K1 把可重导性钉在「相同 source snapshot、enumerator artifact 与 fact extract spec」；
- `cv:758` §6.2 第 1 步的解析输入只有「source contract / enumerator / job-event registry」；
- 两者都不含 `cv:444` 要求的**已发布 epoch artifact registry**，而该 registry 在快照冻结之后仍单调增长。

后果：对同一冻结 epoch 重跑 T06，`derivation_closure_hash` 会随后续发布而变 ⇒ 要么 K1/T06 出现与实现无关的假红（关键字节差集非空），要么实现自行把 registry 版本冻在输入里，而 `cv:860-866` 的 `epoch_projection` 只记录**本轮自己**的 `published_artifact_ids`（`cv:864`），没有钉住**消费**的 registry 版本。

### 2.4 最低修正（三句可机检）

1. 唯一化方向：污点**只沿正向派生边传播**（`ancestors(x) ∩ published_sleep_artifacts == ∅`）；显式声明 `source_set / support_set` 中「Claim → 其来源」的边**不是**污点边；`cv:108` 里的 `successor` 定义为「派生方向上的后继」，并删除 `cv:414/426/485` 的「均不可达祖先/后继」措辞。可证伪判据：一条被往轮 Claim 引用过的外部来源仍须计为 1 个可数 job；M26 夹具仍须变红。
2. 把 `published_artifact_registry_hash` 与 `event_intake_registry_hash` 加入 `epoch_projection`（`cv:860-866`）、K1 的输入三元组（`cv:127`）与 §6.2 第 1 步（`cv:758`），并规定外部性单调：external 只能变 derived，反向变化即 `BLOCKED_PROVENANCE_REGRESSION`。
3. 新增 `M28`：不钉版本而在发布新一轮后重跑上一 epoch 的 T06，必须 `BLOCKED_PROVENANCE_REGRESSION`，不得由实现方自选"看起来稳定"的冻结点。

---

## 3. 我主动搜寻但未找到的机制级问题

- **registry 记错但自洽导致的 event 过分割**（我 R6/R7 曾考虑升级）：`cv:112` 的 fail-closed 触发项是「映射缺失、多根、成环、hash 不一致或 contract/registry 冲突」，确实不含"登记存在但登记错误"。**本轮仍不列为机制级**：修法是「registry 由谁审、错登如何追偿」，属 `cv:972-978` Owner/Governance 信任根；与 M-1 的区别是 M-1 需要模型里多一条轴，而它不需要。
- **闭包成环时 `cv:108` 已禁止默认 false**，与 `cv:112` 一致，无空操作。
- **`cv:417` 零命中 receipt 必须独立签名**，M23 的第二变异仍在（`cv:931`）。
- **K17 四类 operator 的扫描域覆盖 anchor 之后直到 snapshot 终点**（`cv:446`），我上轮的 `MUST_NOT` 后继撤销要求已落实；诱发反馈不属该扫描域，这是我把它留在 M-1 而不是塞进 K17 的原因。

---

## 4. 残留（不计入本轮判定）

- **R-1 一致性**：`cv:140-141`（§1.3 概率壳提交面）仍写 `statement_nl: <natural-language proposal>` 字符串 + `statement_nl_sha256`，而 `cv:741-745`、`cv:576` 已是对象 `statement_nl.text_sha256` + `proposal_id`。两处同名不同类型，且旧写法不含 `proposal_id`，可被实现为「文本一致即通过」而丢掉 T07 的 proposal 绑定。需机械统一。
- **R-2**：`cv:350` `inference_type: <closed enum>` 仍未列出取值，而 `cv:427` 的二阶禁令直接对该字段求值。
- **R-3**：`MER:13-20` `severe_control_defect_exception.allowed: true` 的晋升要求清单里**没有** `minimum_independent_jobs`（`MER:10`），即既有权威规则允许单 job 晋升「严重控制缺陷」类经验。v7 对 generalization 未开此例外（`cv:411` 无条件合取），因此两者是**覆盖范围冲突**而非矛盾：要么 Owner 明确该例外类及其独立门，要么 v7 声明它只能在 v7 门下停留 `hypothesis`。属既有规则接管裁定，归 `cv:972-978`。
- **R-4**：job/event/published-artifact/event-intake 四套 registry 的物理格式、T07 Reviewer 组合与检出率、arm-P 生成器选型：`cv:998-1004` 已列为下位参数化，本轮不重开。

---

## 5. 自我修正

1. **第四次同一形状的盲区，且这次是我自己写的处方留下的**：我 R7 的最低修正原文是「若其 origin job 的传递闭包**可达**任一已发布睡眠产物」（`reattack5-S2.md:123`）。v7 逐字继承了这个未定方向的「可达」，才产生 M-2。教训：**要求"再加一层闭包"时，必须同时指定边的方向与闭包的边界语义**，否则我提的修法本身会成为新缺陷源。
2. 我在 R2 攻击过 S1 的「闭包越大越安全」式直觉，理由是无界闭包会让机制不可满足；本轮 M-2 读法 A 正是该批评的实例，而我前六轮一直站在"应更严"的一侧，没有为"最严读法会自噬"设检查。今后每提一条污点/闭包门，我须同时给出该门在本语料上的**可满足性代入**，而不是只给 fail-closed 结果。
3. 我前六轮审的一直是「证据如何被**登记**」（来源、job、event、revision、hash、签名），从未审「证据为何会**存在**」。M-1 是这条盲区的直接产物；`411`/`MER` 早已把答案写在语料里（pre-exposure、positive_reference），是我先读了却没当作攻击面。

---

## 6. 本轮收敛条件

- **C-1**：`cv:89-99/409-417/423-429` 增加 event 级 `elicitation` 轴与第 8 合取（未被诱发锚 ≥2），定义 `BLOCKED_UNPROVEN_ELICITATION`，`T27/M27/M27b` 入 `cv:889-938`，`cv:964` 台账 19 降级并新增第 20 条。（对应 M-1）
- **C-2**：闭包方向单一化为正向派生边；删除 `cv:414/426/485` 的双向「不可达」措辞；registry 版本钉入 `cv:127/758/862` 并加 `M28`。（对应 M-2）
- **C-3**：统一 `cv:140-141` 与 `cv:741-745/576` 的 `statement_nl` 类型与字段名；`cv:350` 列出 `inference_type` 封闭取值。（对应 R-1/R-2）

三条均为「单一规则 + 可机检门」，不需要新增责任域或改动三域架构；但 M-1 必须在字段模型层加一条轴，故不能靠 registry 格式选型关闭。
