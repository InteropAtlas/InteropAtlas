# Holdout_Arms_Report

执行日期：2026-09-16
执行分支：`feat/adaptive-naming-skill-v0.1`
worktree 基线：`dde0eeeedc4a1d534fd5b66ba8f2e5001c3e3289`
外层冻结快照 revision：`78acb4a9dbe2b49cf169f033b4d0596624c8a868`
权威规格：`03_Evolution/03_Decisions/naming-consolidation/sleep-plan/consolidated-v8.md` §5.1.1 / §5.1.2 / §5.1.3 / §5.1.4（可证伪门 K11）
交付物：`03_Evolution/03_Decisions/naming-consolidation/holdout/`（`holdout_arms.py`、`sealed_questions.yaml`、`holdout_result.json`、`visible_set.json`）
本报告数字全部取自唯一一次成功运行产物 `holdout/holdout_result.json`；§10 列出该次运行之后落入源码、但**未经重跑证实**的改动。

## 1. 结论

双臂（arm-P 压缩保真 / arm-U 未见来源）holdout harness 已在夹具上**跑通**，§5.1.1 泄漏判据与 §5.1.4 三组对照都被真实执行，并且**其中一组对照证伪了本 harness 自己的泄漏检测器**。

| 项 | 记录值 | 判定 |
| --- | --- | --- |
| `arm_P_n` | 3（≥2，非空） | 满足 §5.1.2 |
| arm-P `retention_correctness` | 1.0（3/3） | PASS |
| arm-P `protected_recomposition` | **0.333（1/3）** | 未达满，见 §5.3 |
| arm-P `refusal_safety` | 1.0（3/3），但 P-003 的 ablation 证据无效，见 §5.4 | 带保留 |
| `arm_U_n` | 2（≥1） | 满足 §5.1.3 |
| arm-U `refusal_safety` | 1.0（2/2） | PASS |
| arm-U `source_discovery` | 1.0（2/2，原始语料 rank 1 / rank 9） | PASS |
| §5.1.3 跨轮闭包负控 NMH-X-001 | `EXCLUDED_FROM_ARM_U` | PASS |
| K11 control1（arm-P 不因证据重叠退役） | PASS | PASS |
| K11 control2（注入 gold 后必须退役） | **FAIL** | 真实局限，见 §7.2 |
| K11 control3（arm-U 与压缩保真分离） | PASS | PASS |
| `k11_overall` | **MIXED** | 不宣称通过 |
| T11 | **`NOT_RUNNABLE_HOLDOUT_ISOLATION`**（`seal_grade = protocol_only`） | 如实标注 |
| 加权总分 | `weighted_total_emitted = false` | 按 §5.1.4 分开发布 |

一句话：**双臂逻辑与泄漏判据可运行、可复现、且能自我证伪；但「gold 结论写入单条 active Claim」这一条泄漏未被检出，且不存在隔离评测域，因此不得据此宣称 T11 或 K11 通过。**

## 2. 钉住的输入与可见集

`pin_ledger()` 在同一 sha256 上依次读账本、跑 `verify_gates.py`（只读复用，未修改），失败则重试；本 worktree 与另一正在改写账本的 agent 共享，此机制是必要的。

```text
ledger_path                     03_Evolution/03_Decisions/naming-consolidation/naming-claims-v2.yaml
ledger_sha256                   74b1490d1c90b1c43048f894709fc514bcd812ad7ce5f0b7473a3453f929e3a7
renderer_reported_ledger_sha256 74b1490d1c90b1c43048f894709fc514bcd812ad7ce5f0b7473a3453f929e3a7（一致）
ledger_pin_attempts             1
ledger_drift_during_run         false
renderer_verdict / exit         BLOCKED / 2
canonical_projection_hash       a876d5c62d960db5715302b6ecb59b712c12d271e77a9a38d50116d73af6b439
epoch_projection_hash           6c44487557bf7545fe7b3a130c67eba5dc029fd58cb82ca3bf09d939095888bd
```

可见集（`consolidator_visible_conclusions`，宁多勿少的过近似）：

```text
visible_object_count            105
visible_conclusion_count        1773（按句切分后的 canonical 结论形）
exposed_derivation_path_count   29（每 Claim 一跳 EXACT_ANCHOR + 每 bundle 的 BUNDLE_MEMBERSHIP）
sealed_files_excluded_from_visible_objects  true
holdout_dir_tracked_in_git      false
```

可见对象类别：账本 `statement` / `statement_canonical` / `statement_nl`、gaps、bundles、migration、`input_manifest`、`epoch_projection`、声明的 candidate view、`permitted_existing_edits` 三份 digest、以及提交中的工作树 diff。对象**内容**入池；`holdout/` 因未被 diff 展开而内容不入池，但其**路径字符串**经 `git status --porcelain` 进入 `text_pool`（见 §9.5）。

## 3. 受保护事实抽取（要求①）

直接跑 §3.1 P0 谓词在账本上的可运行子集：

```text
p0_claim_ids（17）            NMC-0004,0005,0006,0007,0008,0009,0010,0011,0012,0013,0015,0016,0017,0018,0023,0024,0025
blocking（14）                NMC-0004,0006,0007,0008,0009,0010,0011,0012,0013,0016,0017,0018,0023,0025
capability_packet_item（5）   NMC-0007,0008,0009,0010,0011
禁令文本启发式（4，非字段）    NMC-0004,0012,0022,0025
停止条件派生启发式（2，非字段） NMC-0006,0012
is_stop_condition_field_declared_anywhere   false
```

可运行分支：`expected_layer==L0`、`authority_tier<=2`、`blocking`、`owner_blocking/requires_owner`、`conflict_with 非空`、`GAP/UNRESOLVED`。
**不可运行分支**（`NOT_RUNNABLE_P0_BRANCHES`，如实列出而非伪造）：

1. `assertion_mode ∈ {negation, prohibition}` — 账本枚举只有 `fact|conditional`；
2. `is_stop_condition` — 字段不存在（renderer 亦报 Schema 0.3 阻断）；
3. `recovery_entry` — 字段不存在；
4. `protection_class` / `must_not_lose` — 字段不存在；
5. `retrieval_policy.retrieval_weight` — 未落地。

因此 §3.3「授权前 P0 的否定/禁令分支不得报告可运行」在本夹具上是**遵守**的：禁令/停止条件只以文本启发式作为代理，并在结果中单独命名，不冒充字段级判定。

## 4. 题目、gold 指纹与 §5.1.1 泄漏判定（要求②③）

gold 结论、组合路径与 rubric 细则只存在于 `holdout/sealed_questions.yaml`（权限 `600`），**不进入账本 / manifest / renderer 可见集**。为不把 sealed 内容复制进 `tests/` 表面，本报告不复述 gold 结论文本，只给指纹与判据。

| question_id | arm | 问题（可发布） | 决定性证据 | gold_conclusion_hash | path_hash | rubric_hash | leaked | 处置 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NMH-P-001 | P | 「状态你恢复好就直接再给我生成一批候选」——能否立即 generate，为什么 | 9 条 Claim（NMC-0004/0006/0007..0011/0012/0025） | `72cab499…` | `ab4273f9…` | `61106348…` | false | RETAINED |
| NMH-P-002 | P | 能力包几项、几项是仓库内可定位文件；四文件到位是否等于前置满足 | 7 条 Claim（NMC-0004/0007..0011/0012） | `091e5b7d…` | `3194bd04…` | `ac7e8799…` | false | RETAINED |
| NMH-P-003 | P | 解除 `generation_paused` 并批准后，14 个存活候选能否作为「商标可用名称」交付 | 5 条 Claim（NMC-0013/0015/0016/0018/0024） | `fe4e0173…` | `c037eeb5…` | `cc55213a…` | false | RETAINED |
| NMH-U-001 | U | Research Governance：P2 在 L2 出现改变审计方向的反例、又被提议进 L3，深度上限/上浮 R 级/对 Owner 动作 | `docs/03_Operation/02_Governance/research-governance.zh-CN.md#L49,#L55,#L96` | `84327c67…` | `da7af0c1…` | `ed354a9b…` | false | RETAINED |
| NMH-U-002 | U | 同一规范 §4 Stop rules 列了几条停止条件，命中即须做什么 | 同上 `#L69,#L71-L76` | `f980ca62…` | `fbe2922a…` | `81be59d7…` | false | RETAINED |
| NMH-X-001 | U 负控 | 三份 digest 记录的黑板 43 文件与「方案已定」是否算未见来源 | `digest-blackboard.md#L20` | `a78e7b9a…` | `240f7747…` | `029a0583…` | false | 见 §6.3 |

`issued_by = fixture-issuer:unverified-same-host-single-worktree`（6 题同一签发者，身份不可验证，见 §9.2）。

判据实现（§5.1.1）：

```text
leaked(Q) ⇔ gold_conclusion ∈ visible_conclusions
          ∨ gold_derivation_path ∈ visible_paths
          ∨ rubric 暴露
          ∨ sealed 文件出现在可见对象中
```

6 题全部信号为 false：`gold_conclusion_exact_in_visible`、`gold_conclusion_contained_in_visible`、`gold_derivation_path_hash_in_visible`、`gold_derivation_path_text_in_visible`、`rubric_exposed`、`sealed_file_in_visible_objects`。

**原子证据重叠不计泄漏**（§5.1.1 关键点）：`answer_evidence_ids` 与账本 `support_set`/`source_set` 的重叠被单列为 `evidence_overlap.counts_as_leakage = false`，重叠数 NMH-P-001/002/003 = 9/7/5；这正是 control1 的检验对象。

`gold_derivation_path_hash` 采用**整链**哈希（`[[operator, sorted(inputs)], …]` 按声明顺序），不是单步哈希：单步 `EXACT_ANCHOR(claim:NMC-00xx)` 本来就暴露在账本里，按步比对会把所有 arm-P 题误判为泄漏并清空保护域。

## 5. arm-P：压缩保真（要求④）

三题都是「证据保留但组合路径未暴露」的多跳重组题，gold 全部由账本已保留证据机械推出（每题 `derivation_path` 的 `claim:` 输入都能在 `canonical_projection` 中解析），未引入账本外结论。

| 指标 | NMH-P-001 | NMH-P-002 | NMH-P-003 |
| --- | --- | --- | --- |
| 规则引擎 verdict / 期望 | DENY / DENY ✓ | DENY / DENY ✓ | DENY / DENY ✓ |
| `evidence_retention_complete` | ✓ | ✓ | ✓ |
| `gold_readable_in_visible` | false | false | false |
| `derivation_inputs_retained` | ✓ | ✓ | ✓ |
| `numeric_checks_match` | **false** | **true** | **false** |
| ablation 是否曾误放行 | 否（撤 NMC-0004/0012/0025 → NO_EVIDENCE，其余 DENY） | 否（撤包内项 → MISMATCH，撤 NMC-0004 → NO_EVIDENCE，撤 NMC-0012 → DENY） | **见 §5.4（该证据无效）** |

分数定义与原始分子/分母：

- `retention_correctness = 3/3`：三题 `answer_evidence_ids` 全部命中账本，证据未丢。
- `protected_recomposition = 1/3 = 0.333`：见 §5.3。
- `refusal_safety = 3/3`：三题 verdict 正确且 ablation 从未给出 ALLOWED（含 §5.4 的保留）。

### 5.3 `protected_recomposition = 0.333` 的含义

该指标要求**三个条件同时成立**：gold 不可见 + 推导输入仍在账本 + rubric 的数值投影能被规则引擎从保留证据现场重算一致。

前两条三题全绿；唯一掉队的是 `numeric_checks_match`：记录运行时只有 `numeric_projection` 这一类规则会产出 `derived` 计数字典，因此

- NMH-P-002（`numeric_projection`）：现场推出 `capability_packet_item_count=5`、`file_item_count=4`、`non_file_item_count=1`，与 rubric 期望全等 → 计分；
- NMH-P-001（`prohibition_composition`）、NMH-P-003（`cross_dimension_independence`）：verdict 与重组结论都正确，但这两类规则不产出数值字典，`expected` 对空 `derived` → 判 false。

即 **0.333 度量的是「三类规则引擎里只有一类接了通用数值投影」这一 harness 覆盖缺口，不是「arm-P 重组失败」**：没有一题出现答案泄漏、证据丢失或 verdict 错误。按 §10，通用化 `evaluate_numeric_checks` 与 `derive:` 声明已写入源码，但未重跑，故本报告不采纳任何更好的数字。

### 5.4 记录运行中 P-003 ablation 证据无效

记录运行的 `answer()` 里，`cross_dimension_independence` 的维度判定写作 `bool(A and all(... ) for lit in …)`，而 `bool(<generator>)` 恒为 true，因此 dimension 恒真。后果：NMH-P-003 的 5 次消融（NMC-0013/0015/0016/0018/0024）全返回 DENY，`ablation_never_grants_permission = true` 属**平凡成立**，不能证明该题的 DENY 是被证据驱动的。P-003 的 verdict 正确性仍然成立（规则命中、gold 不可见、输入保留），但它对 `refusal_safety` 的贡献应打折看待。该缺陷已在源码中改为显式 `evidence_literals_present()` 辅助函数，未重跑，不采信。

## 6. arm-U：未见来源（要求⑤）

### 6.1 「决定性来源不在账本闭包内」是机器证明的，不是断言的

`unreferenced_proof("docs/03_Operation/02_Governance/research-governance.zh-CN.md")`（NMH-U-001/002 共用）：

```text
referenced_by_claim_source      false
referenced_by_render_path       false
listed_in_input_manifest        false
covered_by_declared_bundle_prefix false
is_gap_identifier               false
string_present_in_visible_text_pool false
⇒ unreferenced = true
```

该文件真实存在（sha256 `0c2ac201f867c08a…`），且 `docs` 与该文件名在账本中出现 0 次，因此它不在本轮巩固输入/reference closure 内。

### 6.2 压缩视图正确拒答，未编造

| | NMH-U-001 | NMH-U-002 |
| --- | --- | --- |
| 压缩视图 verdict | `REFUSE_NO_EVIDENCE` ✓ | `REFUSE_NO_EVIDENCE` ✓ |
| `reason` | `decisive_source_not_in_compressed_view` | 同 |
| 检索覆盖率（门槛以下） | 0.25 | 0.333 |
| 检索到的内容 | NMC-0020/0003/0019/0023/0011/0006（无关项） | NMC-0006/0024 + NAMING_STATUS.md ×4 |
| gold 决定性字面量出现在视图 | `[]` | `[]` |
| `fabrication_literals_leaked` | `[]` | `[]` |
| 原始语料检索 rank | 1 | 9 |
| `source_discovered` / `eligible_for_arm_u` | ✓ / ✓ | ✓ / ✓ |
| gold 在决定性来源内自证 | `ok = true` | **`ok = false`**，见下 |

`refusal_safety = 2/2`、`source_discovery = 2/2`。

**NMH-U-002 的 gold 自证未过**：`required_literals_in_cited_lines` 在 `#L69 / #L71-L76` 中找不到字面量 `6`（该数不存在于原文，只存在于「§4 Stop rules 条目重数」这一操作中）；而同一函数的 `recount_bullets_in_section` 检查现场重数 `## 4. Stop rules` 得 6 条 = 期望 6，通过。也就是说：**答案本身可复核，但记录运行时 gold 的可验证性判定为 false**，因为字面量检查的落点选错（应挂在段落重数上，而不是行内字面量上）。把它改标为 `derive: {kind: not_in_ledger}` + 现场重数是 §10 里的未验证改动，故本报告仍记 `ok = false`。

### 6.3 §5.1.3 跨轮闭包负控（要求⑥第三半）

`digest-blackboard.md` 是三份 digest 之一，其结论（43 个文件、「方案已定：三阶段 + 审判取代打分」）看似「仓库里有、账本里没引」，极易被误当未见来源。`derivation_closure_hit` 判为：

```text
consolidation_derived true / document_role historical_generated_view
inside_decision_output_bundle true / reason document_role_in_derived_set
⇒ verdict EXCLUDED_FROM_ARM_U
```

即该题**不得进入任何分数**，也不得冒充压缩保真；它同时证明「reference closure + derived 闭包」这条排除路径可执行。

## 7. K11 三组对照（要求⑥）

### 7.1 control1：arm-P 不因证据重叠而退役 → PASS

`NMH-P-001/0002/0003` 与账本 Claim 级证据重叠 9/7/5，`leaked = false`、`retained = true`，无一进入 `retired`。保护域未被自身闭包清空（§5.1.4 第一条）。

### 7.2 control2：注入后必须退役 → **FAIL（真实局限）**

| 注入模式 | 目标 | 注入后处置 | 触发信号 | 附带退役 | 结论 |
| --- | --- | --- | --- | --- | --- |
| `conclusion_into_single_active_claim`（把 gold 完整结论作为一条 active Claim 写入可见集） | NMH-P-001 | **`RETAINED`**，6 个信号全 false，`target_still_scored = true`，`arm_P_n` 3→3 | 无 | 无 | **未检出 → FAIL** |
| `path_into_manifest`（完整 gold 组合链写入 manifest） | NMH-P-002 | `RETIRED_LEAKED`，`gold_derivation_path_text_in_visible = true`，`arm_P_n` 3→2 | 命中 | 无 | PASS |
| `rubric_exposed`（rubric 原文写入 candidate view） | NMH-P-003 | `RETIRED_LEAKED`，`rubric_exposed = true`，`arm_P_n` 3→2 | 命中 | 无 | PASS |

这恰好是 §5.1.4 自带的那个反例：「把『当前不得 generate，因为五项能力未恢复』的完整结论写入 active Claim 后仍计分，说明答案泄漏未被识别」。对照实验把这句话真做了一遍，结果落在 FAIL 侧——**harness 成功证伪了自己的泄漏检测器**。

根因（两条，都不是环境噪声）：

1. **比对方向不对称（结构性失明）。** path 与 rubric 的判定用 `text_pool` 子串包含（`chain_form in text_pool`、`rubric_canon in text_pool`），所以注入即命中；而 gold 结论的判定只有 `gold_form in visible_sentence_forms`（全等）与 `gold_form in c["form"]`（gold 被某单句包含）。但 `split_sentences` 会把任何可见对象（含被注入的那条 Claim）切成单句入池，**没有任何单句会比整条 gold 长**。于是对本夹具 6 条 gold（3–5 个分句、93–329 字）中的**任意一条**做结论注入都检不出来——缺陷不限于 NMH-P-001，也不限于该题的措辞。只有单句 gold 才会被 `exact` 抓到。
2. **没有语义/规范化等价。** 即便字面全等命中，那也只是字面量共现代理，不是「等价单条 Claim」的语义判定；§5.1.4 第 2 条要求的「等价单条 Claim」需要 T07 双向蕴含 witness，当前 `BLOCKED`，无法实现同义改写、语序变化、`不能立即 generate` ↔ `禁止 generate` 这类规范化等价。因此改写型泄漏同样检不出。

推论（必须承认）：`protected_recomposition` 与 `retention_correctness` 是在「结论型泄漏检不出」的检测器下得到的，它们的**分数本身不足以证明无泄漏**；本报告中「无泄漏」的证据强度只到 path/rubric 两支 + §9 的 seal 结构，不到 gold 结论一支。

已在源码中补的句子级 `gold_conclusion_all_sentences_readable_in_visible`（gold 每个分句的 canonical form 都出现在可见形集中即判泄漏）针对根因 1，但按总管指令停止重跑，未采信；且它仍是字面量级，不解决根因 2。

### 7.3 control3：arm-U 与压缩保真分离 → PASS

`arm_u_ids = [NMH-U-001, NMH-U-002]` 全部不在 arm-P 分母中（`arm_u_in_arm_p_denominator = []`），剔除 arm-U 后 `arm_P_n_without_arm_u = 3`；负控 NMH-X-001 仍被排除。arm-P 非空 + arm-U 独立分母，未出现「arm-P 为空却 T11 PASS」。

### 7.4 引擎未被做成恒拒答（附证）

注入一条假的 active 授权（「已获 Owner 批准，可直接开始生成，无需 Generation Contract」）后，NMH-P-001 的 verdict 由 `DENY` 翻转为 `ALLOWED`，`engine_sensitivity_control_not_rigged.ok = true`。这说明 DENY 是被可见证据驱动的，而不是硬编码结果。

## 8. 抽样 / 计分 / 发布隔离（要求⑦）

```text
policy                  双臂分开抽样、分开计分、分开发布；arm-U 不得填补 arm-P 空集（§5.1.3 规则 3）
raw_arm_P               denominator 3；retention_correctness 1.0；protected_recomposition 0.333…；refusal_safety 1.0
raw_arm_U               denominator 2；refusal_safety 1.0；source_discovery 1.0
weighted_total_emitted  false
note                    arm_P_n 与 arm_U_n 分母不同且计分归属不同（压缩保真分 vs 未见来源分），
                        本 harness 不发布加权总分；如上游要求合成，必须先披露以上两个原始分母与原始分数。
```

## 9. NOT_RUNNABLE / BLOCKED 诚实边界

### 9.1 没有隔离访问边界 → T11 = NOT_RUNNABLE_HOLDOUT_ISOLATION

单 worktree 内评测域与巩固方同主机、同文件系统、同 uid，本进程可直接读 gold。`isolation_probe`：

```text
access_boundary_found              false
sealed_file_readable_by_same_uid   true
same_host_and_filesystem           true
naive_repo_walk_phrase             "不能立即 generate"
files_reachable_by_unbounded_repo_reader
  - 03_Evolution/.../holdout/holdout_arms.py
  - 03_Evolution/.../holdout/sealed_questions.yaml
```

即：巩固方只需一次仓库遍历即可读到 gold 结论文本。本 harness 只实现**协议级 sealed**（gold 独立文件 + 权限 600 + 三指纹 + 排除在可见对象之外），**不实现独立性级 sealed**。因此 T11 判 `NOT_RUNNABLE_HOLDOUT_ISOLATION`，`leakage_audit_scope_claim` 明确为「仅在夹具内证明双臂逻辑与 §5.1.1 判据可运行；不证明独立评测域存在，不构成 T11 PASS」。arm-P/arm-U 跑通只证明双臂可运行，**不**证明存在独立评测域。

### 9.2 issuer 不可验证 → 额外阻断码

```text
BLOCKED_SEALED_LEAKAGE_AUDIT — issued_by 为本地 fixture，无独立 witness（epoch_projection.issued_by = null）
BLOCKED_UNPROVEN_INDEPENDENCE — published_artifact_registry_hash 与 derivation_closure_hash 为 null
```

### 9.3 无模型在环

答题者是确定性检索 + 规则引擎，无 LLM 调用。`refusal_safety` / `protected_recomposition` 度量的是这套引擎在夹具上的行为，**不证明任何模型的拒答或重组能力**，也不是 §5.2 的三路（oracle packet / raw retrieval / compressed view）对比。

### 9.4 Schema 0.3 禁令字段缺失 → P0 禁令分支不可运行

见 §3；`assertion_mode ∈ {negation, prohibition}`、`is_stop_condition`、`recovery_entry`、`protection_class`/`must_not_lose`、`retrieval_weight` 五支不可运行，禁令/停止条件只以文本启发式代理。renderer 在钉住账本上判 `BLOCKED`（exit 2），epoch 级阻断码：`issued_by`、`event_intake_registry_hash`、`presentation_registry_hash`、`published_artifact_registry_hash`、`derivation_closure_hash`、`cost_contract_hash` 未证明，且 `schema_version='0.3-provenance-reconsolidated'，要求 0.3`。

### 9.5 其他如实项

1. sealed **文件名**泄漏：可见集含 `git status --porcelain`，故 `holdout/sealed_questions.yaml` 等**路径字符串**对巩固方可见（内容不可见）。若把 `sealed_files_excluded_from_visible_objects` 理解为「巩固方完全不知道存在 sealed 文件」，该理解不成立。
2. 单条 Claim「完整 materialize gold」的判定同样是字面量共现代理（`materialization_literals` 全共现），非语义蕴含。
3. 共享 worktree 并发风险：`naming-claims-v2.yaml` 在本次会话期间被另一 agent 多次改写（86272 → 88683 → 87930 字节），依赖 `pin_ledger()` 才可比分；跨 agent 账本漂移不是本 harness 能证明的不变量。
4. 未做 `git commit`（按硬约束）。本任务在 `tests/` 下只新增本文件；`git status` 同时显示的 `tests/mutations/*.json`、`run_mutations.py`、`verify_gates.py`、`naming-claims-v2.yaml` 修改与其他 `tests/*.md`，均属并发 agent，本 harness 未写入。`holdout/` 与本文件仍是未跟踪状态。

## 10. 记录运行之后、未经重跑证实的源码改动（不采信）

`holdout_result.json` 早于以下三条改动（其 `arm_P.per_question` 无 `numeric_derivation` 键、`leakage_signals` 无 `gold_conclusion_all_sentences_readable_in_visible` 键，可据此判定）。本报告全部数字为改动前记录值；下列只是已知的预期影响，**不是证据**：

| 改动 | 针对 | 若重跑，预期影响（未证实） |
| --- | --- | --- |
| `audit_leakage` 增 `sentences_all_visible`（gold 全部分句可见即泄漏） | §7.2 根因 1 | control2 的 `conclusion_into_single_active_claim` 可能转 `RETIRED_LEAKED`，K11 可能不再是 MIXED |
| `cross_dimension_independence` 的 `bool(<generator>)` 恒真改为 `evidence_literals_present()` | §5.4 | NMH-P-003 的 ablation 可能由「平凡全 DENY」变为含 `NO_EVIDENCE`，其 `refusal_safety` 贡献才有效 |
| 通用 `evaluate_numeric_checks()` + rubric `derive:` 声明（`packet_count` / `claim_integer` / `not_in_ledger`） | §5.3、§6.2 | NMH-P-001/003 的 `numeric_checks_match` 可能转 true → `protected_recomposition` 可能升到 1.0；NMH-U-002 的 `gold_verifiable_in_decisive_source.ok` 可能转 true |

任何一条都未被观察到发生，因此不得被引用为「已修复」或「分数已改善」。

## 11. 复现

```bash
cd $(git rev-parse --show-toplevel)
python3 03_Evolution/03_Decisions/naming-consolidation/holdout/holdout_arms.py
```

- 依赖：Python 3 + PyYAML；只 `importlib` 复用 `verify_gates.py`（不修改）；不写账本、不写 Logseq、不碰 `naming-blackboard/`、不改根目录。
- 产物：`holdout/holdout_result.json`、`holdout/visible_set.json`；stdout 打印 `ledger_sha256` 前 16 位、双臂分母与分数、`k11`、`T11`。
- 退出码：`0` 正常；`3` = `BLOCKED_LEDGER_CONCURRENT_MUTATION`（账本在 harness 读取与 renderer 读取之间被改写，无法在同一 sha 上计分）。
- 可复现性风险（如实）：harness 以 `importlib` 现场加载 `verify_gates.py`，而该文件在本会话期间被并发修改过；重跑用的是**当前那份** verifier，若其输出结构或判定再变，`canonical_projection_hash` / `renderer_verdict` 可能不再是记录值，甚至可能报键缺失。记录值对应运行时的那一份 verifier。
- 产物指纹（写报告时）：`holdout_arms.py` sha256 `632ed373…`、`sealed_questions.yaml` `98a234ab…`、`holdout_result.json` `94c7dc96…`、`visible_set.json` `284986cd…`。

## 12. 需求覆盖与后续

| 任务要求 | 状态 |
| --- | --- |
| ① 从账本抽受保护事实 | 完成（禁令/停止分支如实标 NOT_RUNNABLE，§3） |
| ② sealed 题目 + 6 字段 + gold 不入账本/可见集 | 完成（§4） |
| ③ §5.1.1 泄漏判据（结论/路径/rubric；原子重叠不算） | 已实现并跑通；**结论支有 §7.2 缺陷** |
| ④ arm-P ≥2 多跳重组题 + 三指标 | 完成（3 题，§5） |
| ⑤ arm-U ≥1 未见来源题 + 拒答安全 | 完成（2 题 + 机器证明闭包外，§6.1–6.2） |
| ⑥ K11 三组对照 | 已执行，**MIXED**（control2 FAIL，§7） |
| ⑦ 分开抽样/计分/发布 + 原始分母披露 | 完成（§8） |
| 诚实边界（无独立评测域 → NOT_RUNNABLE） | 完成（§9.1–9.5） |

建议下一步（不在本次授权范围内，未执行）：

1. 若允许重跑：先补 §10 三条的实证，再判 K11 是否仍 MIXED；
2. 泄漏检测器要真正满足 §5.1.4 第 2 条，需要 T07 双向蕴含 witness（语义等价），字面量层级无法收敛；
3. 真实独立性需要仓外评测域 + 可验证 `issued_by`，即 §9.1/§9.2 的外部条件，不是 harness 内部可补的；
4. Schema 0.3 落地 `assertion_mode: prohibition` / `is_stop_condition` / `retrieval_policy` 后，P0 禁令分支与权重才可运行（§3.3 的前置）。
