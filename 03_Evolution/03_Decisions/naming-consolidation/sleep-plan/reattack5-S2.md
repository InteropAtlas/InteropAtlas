# 260916_S2_睡眠机制最终确认（第五轮复攻）— consolidated-v5 (v6)

> 复审对象：`consolidated-v5.md`（v6，964 行 / 64,423 B，mtime 12:48）
> 判定范围：只判断是否还有**机制级**致命缺陷（会导致方案方向错误）。预算 / 部署 / 实现待办 / Owner 授权不计。
> 引用：`cv:行号` 指向 `consolidated-v5.md`；`nc:` 指向 `../naming-claims.yaml`；其余实测命令均可在本 worktree 根目录重跑。
> 本文全部数字与行号为本轮现场重测；v6 写于我上一轮复审之后（12:39 → 12:48），故本轮含对我自己攻击被采纳后的再复攻。

---

## 判定

**尚未机制级收敛：1 条致命（M-1）。**

M-1 落在 v6 **新装的** job/event 独立性轴上：`evidence_origin` 的机械判据是按 epoch 比较不等号，而不是求"该证据是否落在巩固循环自身的传递闭包内"。结论是睡眠循环**自己上一个 epoch 写入仓库的产物，会被判成独立的外部证据**——这是 K16 现在唯一还能被穿透的路径，也正是 `INC-MORPHOTYPE-OVERFIT-003` 的原始形状（controller 把自己的历史输出当新参照）。

同时给出与 `cv:964`「机制级判定：收敛」的分歧边界：除这一条外，我在五轮里提出的全部攻击在 v6 都已落成单一规则 + 可机检门，我不再要求任何新的架构分叉；M-1 的修法是把 v6 已有的跨轮依赖图（§3.5）接到一个新字段上。

---

## 0. v6 已正确闭合我上一轮的 M-1 与 M-2（先记账）

### M-1（lineage 轴不可判定）→ 已修，且修法比我要求的更强

- `cv §1.2:84-96` 新增 `observation_provenance{origin_job_id, job_root_id, job_role, evidence_origin, observed_event_id, source_series_id, mirrors_of, provenance_record_hash}`，并明确「这些字段不是 Claim 作者声明，而是 source contract 或独立 enumerator/job registry 的确定性输出」（`:84`）。
- `cv:100` 直接禁止我点名的两种 laundering：「禁止从文件名、revision 号、principal、时间接近或自然语言猜测」。
- `cv:101` 用 `rerun_of / replay_of / snapshot_of` 有向闭包求唯一根，把我 C1 的「同系列两 revision 算两个 job」折回 1。
- `cv:103` 让我 C2 的镜像失效：`mirrors_of / job_role ∈ {mirror, summary, projection}` 继承目标记录三元组，「本身不产生新证据计数」。
- `cv:104` 与我要求的 `BLOCKED_UNPROVEN_INDEPENDENCE` 一致，并加「不得退化为 `lineage`、`source_id`、path 或 revision 计数」。
- `cv §1.1:61` 把我指出混用的两条轴正式分开：principal/failure-domain「**不回答观察证据是否独立**」。
- `cv:396-419` 的 `abstraction_floor` 现在是 job 主轴 + event 去重轴 + series + revision 四重合取，`:415-417` 的 pair witness 顺带解决了 S1 `reattack4-S1.md:37-41` 的事件独立要求。
- **`cv §3.3.2:444-452` 是 v6 最好的一段**：它把我和 S1 的反例**代入实盘**并返回 `BLOCKED_UNPROVEN_INDEPENDENCE`（`:448` 实测 25 条 Claim 的五个新字段为 0、`mirrors_pointer` 为 14；`:449` 明说「新规则完全不读取该值计独立性」；`:450` 拒绝武断宣布 `NR:11` 与 `RB1:34` 同事件，也拒绝计为两事件；`:452` 对我的 NMC-0003 撤销钩子返回 `NOT_RUNNABLE_SELECTIVE_ANCHOR_SCAN` 而不用局部 grep 零命中冒充 PASS）。这正是我第三轮以来一直要求而此前无人做到的动作。

### M-2（K17 只覆盖 ASSERT_ALL）→ 已修

- `cv:427` 适用集扩到 `ASSERT_ALL | NOT | MUST_NOT | IF_THEN`，扫描对象加「显式例外、状态后继、撤销/解除、scope 收窄与 authority 更新」，并要求「扫描集必须覆盖 Claim anchor 之后直到 snapshot 终点的同 scope 记录」。
- `cv:429-434` 给出逐 operator 的反向形态表（`MUST_NOT` 对应 `ALLOW/MAY/RESUME/解除/撤销`）；T26（`cv:848`）与 `M25c`（`cv:871`）入矩阵；§8 台账第 18 行（`cv:898`）登记。

**因此本轮不再重复任何旧攻击。** 下面 M-1 是新轴的下位缺陷，与 S1 `reattack4-S1`（事件轴，已并入 `cv:397`）和 S3 `reattack4-S3.md:10`（判收敛）均不重叠；S3 在 `reattack4-S3.md:63` 处理过 K17 的 `IF_THEN` 疑点，但未触及禁令类，且它判的是 v5。

---

## M-1（致命）：`evidence_origin` 按 epoch 判外部，跨轮自回声算独立外部证据

### 引原文

```yaml
evidence_origin: external_to_consolidation | consolidation_internal   # cv:91
```

> `evidence_origin=external_to_consolidation` 的机械条件是：该 job 的输出已存在于本 epoch 冻结 source manifest，且 `created_by_epoch_id != current_consolidation_epoch_id`；睡眠循环为**本轮**生成的摘要、反例建议、评测或投影一律标 `consolidation_internal`，不得满足 NMC-0022 的"外部证据"。（`cv:102`）

> 只有 `job_role=observation_origin && evidence_origin=external_to_consolidation` 的根 job 可计数……**本轮**巩固自产记录……计 0 个新增 job。（`cv:396`）

`countable_job(anchor)`（`cv:407-410`）要求 `job_role == observation_origin` ∧ `evidence_origin == external_to_consolidation` ∧ `mirrors_of == null` ∧ hash 有效。四个条件里没有任何一个考察"这个 origin job 是不是本睡眠系统自己"。

### 缺陷结构

排除范围是**当前轮**，而独立性要的是**跳出整个循环**。`!= current_consolidation_epoch_id` 是一个二值比较，对 `E_{n-1}`、`E_{n-2}`、`E_0` 一律返回 `external_to_consolidation`。于是：

1. epoch `E_{n-1}` 的巩固产物被 §2.2 发布进仓库（单一发布 commit 或原子目录 rename + `active_epoch` 指针）；
2. epoch `E_n` 的 §2.3 规则 3 要求「非二进制来源每个 byte range 必须落入某 unit」，规则 4 禁止用 `excluded_range` 隐藏语义内容——因此**上一轮产物必然进入 `E_n` 的分母**，v6 没有任何一条允许把它整体排除（§2.3 全文只排除二进制）；
3. job/event registry 为写这些产物的 run 如实登记 `origin_job_id`（不同 run ⇒ 不同 `job_root_id`，因为 `:101` 只沿 `rerun_of/replay_of/snapshot_of` 求根，不同 epoch 的正常轮次之间没有这种边）、`observed_event_id`（两次不同的写入事件）、`job_role=observation_origin`（它不是谁的镜像，`mirrors_of=null`）、`evidence_origin=external_to_consolidation`（`created_by_epoch_id != current`）；
4. 四个合取项 `cv:396/397/398`（≥2 job、≥2 event、≥2 series、≥2 revision）**同时满足**。registry 完全诚实地记录了事实，K16 仍然放行。

即便采最宽松的第二读法（把 `cv:102` 的"睡眠循环"读成覆盖所有轮次），也不改变结论：真正执行的是前面那条**机械条件**，而 `created_by_epoch_id != current_consolidation_epoch_id` 在文法上无法表达"循环闭包"。措辞意图与机械判据不一致时，按 v6 自己的原则（`cv:100` 禁猜测、`cv:104` 缺证即 BLOCKED）机械判据生效。

### 可证伪反例（用实盘文件，全部现在就在语料里）

`cv §3.3.2` 已经承认现有材料没有五个新字段，所以下面这条 Claim 今天的判定结果是 `BLOCKED_UNPROVEN_INDEPENDENCE`。M-1 攻击的是**一旦 registry 按 v6 指定方式建成，它会得出什么**。两个 anchor 都真实存在，且都是"命名循环自己写的东西"：

| anchor | 实文 | 自证为循环产物 |
| --- | --- | --- |
| `NAMING_RECOVERY.md:L173`（= NMC-0012 的 anchor，`nc:19`） | 「只恢复状态、不恢复生成能力，不得开始生成。」 | RECOVERY 是 Controller 自己写的恢复记录（`nc:19` 的 `authority_role: mirrors_pointer`） |
| `naming-blackboard/preference-baseline.md:L3-L4` | 「用途：后续生成的**唯一偏好依据**。只汇总已记录条目，不新增推断」「汇总日期：2026-09-15 ｜ 执行：qoder ｜ 性质：只读调研 + 汇总」 | 文件自己声明是**汇总产物**，且用途是喂给**后续**运行 |

验证命令：

```bash
sed -n '3,5p' naming-blackboard/preference-baseline.md
grep -n '只恢复状态' NAMING_RECOVERY.md        # L173
```

拟晋升的 Claim：

```yaml
claim_type: assessment,  assertion_mode: conditional,  inference_type: generalization
statement_canonical: OBSERVED_PATTERN_CONDITIONAL(observed_scope=[J_rec, J_base],
                  predicate=状态与能力须同时恢复)
abstraction_floor:
  independent_job_ids:   [J_rec, J_base]      # 两次不同的写作业务，无 rerun/replay/snapshot 边
  observed_event_ids:    [E_write_rec, E_write_base]   # 两次不同的记录事件
  source_series_ids:     [naming_recovery, naming_blackboard]   # 2
  source_revisions:      [r_rec, r_base]      # 2
  counterexample_probe:  {scan_status: completed, hit_refs: [], zero_hit_receipt: <signed>}
```

按 v6 逐门判定：**K14 通过**（`assessment × conditional × generalization` 是允许项，`cv:356`）；**K16 通过**（四重计数各 ≥2，provenance 齐全且 hash 有效，扫描完成且有零命中 receipt）；**M25a 不触发**（两个 root 之间没有可折叠的 `rerun_of/replay_of/snapshot_of` 边，`:101` 的闭包求根不合并它们）；**M25b 不触发**（两次写入确实是两个不同事件，与"两 job 转述同一 Owner 事件"不同形）；**K17/T26 不适用**（它约束 `fact × extractive|deductive` 的四个 operator，generalization 走 `OBSERVED_PATTERN_CONDITIONAL`，`cv:714`）；**T07 通过**（`statement_nl` 不新增 anchor 未有的授权，两个 anchor 都是权威文本）。→ 晋升为 candidate 甚至 active。

但这个 Claim 的证据内容是：**睡眠/命名循环过去两次把自己写下的话当作彼此独立的观察。** RECOVERY 与 preference-baseline 都只汇总更早的 Owner  utterances（后者逐字写明「只汇总已记录条目，不新增推断」，并给出来源代码表 `L-偏好/L-模型/L-命名/L-经验`）。去重到真实观察层，其独立事件数可能为 1、也可能为 0 新增——而 v6 的门**不看这一层**，因为它把"是否属于循环"错误地参数化成"是否属于本轮"。

**判据一句话**：若 `cv:102` 按字面实现后，上面这条 Claim 能进入 candidate，则归纳门仍然允许单参照自回声晋升；若有人主张它不能晋升，则实现使用了一条 v6 未定义的规则（"origin job 属于本系统 ⇒ 非外部"），该规则必须写进合同。

### 为什么这是机制级，而不是 registry 实现质量或 Owner 授权

- 它不是实现待办：`cv §9.2:922` 把 "job/event registry 与 source contract 映射" 列为待实现；我攻击的是**规格里已完整可判定的谓词按字面实现即产出错误结果**。实现者不需要犯任何错。
- 它不是 Owner 授权：`cv §9.1` 授权的是 registry 信任根与密钥治理；无论谁来签发 registry 条目，"上一轮我自己写的产物算不算外部证据"都是**系统拓扑**属性，不是信任属性。
- 它不是下位参数化：`cv §9.3:932` 未决的是"逐来源映射表"怎么填；我说的是**判据本身缺一个方向**。

**并且 v6 在三处已经用了正确的闭包口径，只有这一处没用**——这是内部不对称，不是新增要求：

1. `cv §3.5:498`：`erase_oracle` 必须扫描「active/candidate Claim、support/counterexample set、receipt、disposition、view route、recovery manifest、GAP、UNRESOLVED 与**跨轮 predecessor/successor**」——为了**删除**，它做全图跨轮闭包。
2. `cv §5.1.3:618`：arm-U 的决定性来源要求「不在本轮巩固输入、**账本引用闭包**或 compressed view 中」，并要 source manifest 对账证明——为了**评测隔离**，它区分循环内与循环外。
3. `cv §9.1:914`：既有不可恢复 Claim「**不自动进入规则 support set**」——为了保守晋升，它已承认有些来源不能当规则证据。

即 v6 对"移除"极度 paranoid，对"计数"却 naive；而计数错误的后果恰好更难发现——删除被拒会立刻报错，自回声晋升会安静地生产一条看起来很硬的规则。实盘也有此风险的直接痕迹：`…/method-experience-registry.yaml:3-6` 的 purpose 明写「Per-job experience candidates enter here before they can become stable naming-method rules. **This registry is Controller/evolution-layer context, not Generator context.**」——材料自己已经要求区分"循环层自产"与"外部观察"，而 v6 的 `evidence_origin` 把它降级成了轮次比较。

### 最小修复（复用已有机械，无新分叉）

1. `cv:91` 的 `evidence_origin` 加第三值 `consolidation_derived`，并把 `cv:102` 的机械条件从轮次不等式改成图谓词：

   ```text
   evidence_origin(anchor) =
     consolidation_derived     若其 origin job 的传递闭包可达任一已发布睡眠产物
                               （ledger / claim_version / views / receipts / 由任一
                                sleep_epoch 提交进仓库的文档 / 该产物的任何后继）
     external_to_consolidation 其余；且要求 closed-world：无法证明闭包不命中时
                               返回 BLOCKED_UNPROVEN_INDEPENDENCE，不得默认外部
   ```

   扫描域直接复用 `cv §3.5:498` 的跨轮对象集合与 `predecessor_claim_version_id`（`cv:793`），`epoch_projection.snapshot_id / issued_by`（`cv:800-801`）用于识别"由睡眠 epoch 发布"。
2. `cv:396` 的 `countable_job` 增加 `evidence_origin == external_to_consolidation` 之外的一条：其 `job_root_id` 不得出现在任何 `published_epoch_artifact` 的 producer 集合中；`cv:407-410` 的 `countable_job` 同步加此合取项。
3. 明确禁止**二阶归纳**：generalization anchor 不得是任一已晋升 `inference_type=generalization` 的 Claim 或其派生视图（防止归纳喂归纳复利式增长置信度）。
4. 新增变异 `M26`：把两个不同历史 epoch 发布的巩固产物（一例账本、一例恢复文档）填成两个合法 `origin_job_id/observed_event_id`，提交 `assessment × conditional × generalization`；`T25/K16` 必须判 `consolidation_derived` 并拒绝。反照 `cv §3.3.2` 的做法，`M26` 同时给出实盘代入结论（当前应为 `BLOCKED_UNPROVEN_INDEPENDENCE`，不是 PASS）。
5. `cv §8` 台账第 16/17 行在 M26 落地前，状态从「设计已修」降级为「设计已修，**外部性判据口径未定**」；不允许一个仍有穿透路径的门以"已修"计入可靠性声明（这与 `cv:900`「没有任何一条仅因写入本文而获得实际关闭证明」一致，我要求的是把该原则执行到 16/17 行本身）。

满足 1–4 后，`independent_job_ids` 才真正回答"多次独立作业"，而不是"多次作业，其中一些是我自己"。

---

## 残留（明确不计入本轮致命判定）

1. **`statement_nl` 同名异构。** `cv:128-129` 的 proposal 里 `statement_nl` 是**字符串**并配平铺键 `statement_nl_sha256`；`cv:683-687` 的 Claim 里 `statement_nl` 是**对象**（`text / text_sha256 / proposal_id / semantic_review_id`）。`cv:135` 又用平铺键作为进入仲裁的必要条件。同一标识符在两个 schema 中类型不同，`cv:694` 的逐字绑定与 K13（`cv:814`）的字段级差分就没有类型稳定的比较对象。修法：proposal 侧改用 `statement_nl_text / statement_nl_text_sha256`，或统一为对象。属命名/类型一致性问题，不改机制方向。
2. **`inference_type` 仍声明闭合但未列值。** `cv:338` `inference_type: <closed enum>`，全文实际出现的只有 `extractive / deductive / generalization`，`cv:717`「其他组合无 operator，必须由 K14 拒绝」。后果是过拒绝（安全），但 v2 `consolidated-v1.md:86-95` 的 `negative_evidence` 与 `preference_update` 无合法归属——实盘 `03_Evolution/01_Research/03_Tests/organization-naming-411-state.yaml:164` 有一条真实的 `preference_correction`（`PREF-SEMANTIC-DENSITY-OVER-PHONETIC-SMOOTHNESS`，`evidence_type: controller_inference_pending_validation`，`allowed_use: reversible_hypothesis_not_hard_gate`），只能改写成 `assessment × conditional × generalization` 表达，语义标签会变粗。归 `cv §9.3` 的下位参数化。
3. **实盘晋升政策有第三个合取项，v6 无对应机械门。** `method-experience-registry.yaml:9-12` 现场记录 `promotion_policy.cross_task_default: {minimum_independent_jobs: 2, require_counterevidence_check: true, require_regression: true}`。前两项 v6 已对应 K16 与反例扫描；`require_regression` 在 v6 里没有与晋升绑定的门——R1/oracle packet（`cv §5.2`）是评测层差分，不阻塞单条 Claim 晋升。这是**弱于既有规则**的一处覆盖缺口，但回归检查本质上是评测资产建设，落 `cv §9.2`，我如实不计致命。
4. **与 S3 的分歧方式**：`reattack4-S3.md:10` 判 v5 收敛，其 `:62` 主动排查过「合取门是否严到任何 generalization 都不可晋升」并归为校准问题。本轮 M-1 与之相反——不是太严而是仍有一条**规格自身规定的**宽松路径；且 S3 判的是 v5，未看到 `cv:102`。若 S3 认为 `cv:102` 的"睡眠循环"已含所有轮次，需要回答的具体问题是：`created_by_epoch_id != current_consolidation_epoch_id` 如何在只有该不等式时把 `E_{n-1}` 判成非外部？我预期答案是"再加一条闭包谓词"，那正是我的修复 1。

---

## 自我修正（本轮我站不住的地方）

1. **同一个形状的错误我犯了第三次。** 第一轮我把 `A(x)` 提为计数谓词却没给解析源；上一轮我提 `independent_lineage_ids` 时同样没给；这次我提了 `origin_job_id`（v6 `cv:88` 已照抄），给了来源，却仍然只考虑了**来源与来源之间**的独立性，没有考虑**来源与系统自身输出之间**的独立性。我的检查表里缺一条固定动作：任何"独立性"谓词必须同时回答 (i) 计数对象的解析源在哪，(ii) 计数对象是否可达系统自身产物。第二次修好 (i) 之后我以为 (i) 是全部。
2. **我上一轮的 C1/C2 覆盖了两条 laundering，但都是"同代"的**（同系列不同 revision、同事件多镜像）。跨代自回声是第三条，我没往时间轴上想——而它恰好是唯一一条 v6 现有 registry 无法用"改登记"修掉的，因为登记得越诚实，穿透越干净。
3. **我对 `§3.3.2` 的实盘代入满足得有点快。** 它正确地返回了 `BLOCKED_UNPROVEN_INDEPENDENCE`，我就把整节判为"已修"；但 fail-closed 只保护**当前**没有 registry 的情形，不保护 registry 建成后的判据方向。一个门的实盘代入结果为 BLOCKED，不等于它的规格在补齐输入后仍然安全——这应当成为我复审清单里的一条显式检查。

---

## 闭合条件

1. **C-1**：`evidence_origin` 改为对巩固循环产物的传递闭包判定，加 `consolidation_derived`，缺证默认非外部（修复 1、2）；`M26` 入 `cv §7.2` 并给出实盘代入结果。
2. **C-2**：禁止以已晋升 generalization 或其派生视图作归纳 anchor（修复 3），并在 `cv §3.3.1` 的允许项约束里显式列出。
3. **C-3**：§8 台账 16/17 行按修复 5 降级表述；`cv:964` 的「机制级判定：收敛」改为"待 C-1/C-2 后收敛"。

三条都在 v6 现有机械内可判定（复用 §3.5 扫描域、`predecessor_claim_version_id`、`epoch_projection`），不需要任何新的架构分叉。满足后，我这一侧没有进一步攻击方向，可宣告机制级收敛。

---

## 诚实边界

1. 本文只证成一件事：**照 `cv:102` 字面建成的 `evidence_origin` 判据，会把睡眠循环自己历史轮次的产物认定为独立外部证据，从而让 K16 的四重计数全部成立**；反例的两个 anchor 是仓库现有文件，其"汇总产物"性质由文件自身声明支撑。
2. 我没有声称 v6 现在会产出错误结论——今天所有门 `NOT_RUNNABLE`，且 `cv §3.3.2` 对实盘的代入结论（`BLOCKED`）是正确的。我攻击的是补齐 registry 之后的判据方向。
3. 我提出的修复不使用任何新概念：跨轮依赖图（`cv §3.5`）、predecessor 链（`cv:793`）、epoch 身份（`cv:800-801`）都是 v6 已有对象。因此这也不构成"设计需要重新选型"。
4. 若 Owner 明确决定"睡眠产物永不进入后续 epoch 的 source manifest"（例如把发布目录整体划出来源域），M-1 被该部署选择消解；但那时 §2.3 规则 3/4 的字节全覆盖承诺与账本自描述性需要一并改写，属 `cv §9.1` 授权项，我按规则不计入本轮判定，只在此登记为可能的替代闭合路径。

## 总结

v6 把我上一轮两条攻击都修好了，而且修法强于我的要求：`observation_provenance` 把 lineage 换成确定核重算的 job/event 双轴加镜像折叠，K17/T26 扩到四类 P0 operator，`§3.3.2` 更把反例代入实盘并诚实地返回 `BLOCKED_UNPROVEN_INDEPENDENCE`。

剩一条：**独立性轴目前只排除"本轮"，没排除"本循环"**。`cv:102` 的 `created_by_epoch_id != current_consolidation_epoch_id` 把任何历史轮次的自产产物判成外部证据，于是两次自产写入即满足 `cv:396-398` 的 ≥2 job / ≥2 event / ≥2 series / ≥2 revision，`M25a/b` 不同形、K17 不适用，自回声以完全诚实的 provenance 通过 K16——而 v6 在 `§3.5:498`、`§5.1.3:618`、`§9.1:914` 三处已经具备"循环闭包"的口径，只差接到这一个字段上。

本轮判定：**存在机制级新缺陷（1 条），尚未收敛**；C-1 至 C-3 完成即可收敛，无需新分叉。
