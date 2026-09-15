# 命名账本独立交叉语义审查（Cross-Review）

> 审查日期：2026-09-16
> 审查者角色：**独立交叉验证 Reviewer**（未参与抽取 / 合成 / gold 制作）
> 审查对象：`03_Evolution/03_Decisions/naming-consolidation/naming-claims.yaml`（账本，schema_version 0.2，governance_status=draft，canonical_state=false）
> 参考审计：`03_Evolution/03_Decisions/naming-consolidation/tests/latest-audit.md`（已通过的测试审计）
> 约束：只读来源 + 只写本文件；不改其他文件、不碰 Logseq / 根目录；发现不一致如实记录，不放过。

## 方法

- 对每条被抽 claim，**只读其 `source.path` + `source.line_anchor` 的原文**，与 claim `statement` 比对。
- 来源可达性：外层仓库（working tree）与 `naming-blackboard` 外部仓库均已本地存在；`naming-blackboard` 当前 HEAD = `5b8074394dbf34c4f25a793fcf2fc02f6a53d8c4`，与账本 `source_revision` 完全一致，可逐字核对锚点。
- 重点查：事实反转、数字/枚举不一致、把「推断 / 未定位」写成「事实 / 已确认」、把「未读」写成「已读」。
- 证据冒充：核对 `claim_type` 与来源实际性质；本账本 25 条 claim 全部 `claim_type: fact`（无 owner_explicit / controller_inference / assessment 取值），故冒充判定转为「是否有来源本属推断 / 评估却被当作可逐字溯源 fact 的陈述」。

---

## 1. 正向语义抽查（逐条）

> 抽查范围：全部 25 条（NMC-0001 … NMC-0025），满足「≥15 条」下限。
> 结论列：一致 / 不一致+证据。

| # | source.path : line | claim statement（节录） | 来源锚点原文（节录） | 判定 | 备注 |
|---|---|---|---|---|---|
| NMC-0001 | NAMING_RECOVERY.md:L7 | 当前目标=减少 Owner 注意力并提高真实产出效率 | 第一目标：减少 Owner 总注意力。第二目标：提高真实命名产出效率… | 一致 | 仅换序，事实无反转 |
| NMC-0002 | NAMING_RECOVERY.md:L9 | Owner 的 OK/喜欢/不要及理由=主观质量标签 | 主观质量由 Owner 决定：喜欢/OK/不要 与自然语言理由就是训练标签 | 一致 | 集合相同 |
| NMC-0003 | NAMING_RECOVERY.md:L11 | Owner-visible 形态优先单词/连写专名 | 优先单词/连写专名；多词短语和短句不进入当前审阅批次 | 一致 | — |
| NMC-0004 | NAMING_RECOVERY.md:L38 | 任何 generate 前必须恢复能力包并创建 Generation Contract | 任何 generate 前必须先恢复生成能力包并创建 Generation Contract | 一致 | — |
| NMC-0005 | NAMING_RECOVERY.md:L148 | DELIVERY-411-010：0 个可行 survivor、0 个 Owner-visible 新候选 | 结果：0个 realistically feasible survivor，0个 Owner-visible 新候选 | 一致 | 数字、枚举均一致 |
| NMC-0006 | NAMING_RECOVERY.md:L152 | RECOVERY 记录停止静默生成，下一步等待 Owner 判断预算边界 | （L150 节标题）停止静默生成，等待 Owner 预算边界判断；（L152）Controller 不继续生成… | 一致 | 综合 L150+L152，无反转 |
| NMC-0007 | NAMING_RECOVERY.md:L167 | 能力包第1项=NAMING_RECOVERY.md | 1. 本 NAMING_RECOVERY.md； | 一致 | — |
| NMC-0008 | NAMING_RECOVERY.md:L168 | 能力包第2项=Adaptive Naming SKILL.md | 2. 02_Runtime/02_Tools/adaptive_naming/SKILL.md； | 一致 | 路径即 SKILL.md |
| NMC-0009 | NAMING_RECOVERY.md:L169 | 能力包第3项=word-formation-strategies.md | 3. references/word-formation-strategies.md； | 一致 | — |
| NMC-0010 | NAMING_RECOVERY.md:L170 | 能力包第4项=generation-capability-recovery-contract.md | 4. references/generation-capability-recovery-contract.md； | 一致 | — |
| NMC-0011 | NAMING_RECOVERY.md:L171 | 能力包第5项=当前 Owner 反馈与 Name Job 必要上下文 | 5. 当前任务直接 Owner 反馈 / Name Job 必要上下文 | 一致 | — |
| NMC-0012 | NAMING_RECOVERY.md:L173 | 只恢复状态而未恢复生成能力，不得开始生成 | 只恢复状态、不恢复生成能力，不得开始生成 | 一致 | — |
| NMC-0013 | naming-blackboard/candidates.md:L3 | 候选池该批次已按 Owner 指示暂停并保留 | 状态：已暂停。Owner 2026-09-16 指示：「这批还行，先存着作为候选，暂停」 | 一致 | — |
| NMC-0014 | naming-blackboard/candidates.md:L6 | 35 个原始候选 | 完整候选（35 个，原始产物） | 一致 | 数字一致 |
| NMC-0015 | naming-blackboard/candidates.md:L11 | 14 个三方审判存活候选 | 经三方审判的存活候选（14 个，无一方判致命） | 一致 | 数字一致 |
| NMC-0016 | naming-blackboard/candidates.md:L39 | 全部候选商标注册库状态未评估，存活≠商标可用 | 商标注册库（HC-TM-REGISTRABILITY）对全部候选「未评估」→「存活」≠商标可用 | 一致 | 未把「未评估」写成「已确认」 |
| NMC-0017 | organization-naming-411-state.yaml:L8 | 任务状态=process_review | status: process_review | 一致 | 逐字一致 |
| NMC-0018 | organization-naming-411-state.yaml:L60 | generation_paused=true | generation_paused: true | 一致 | 逐字一致 |
| NMC-0019 | owner-review-batch-001.zh-CN.md:L5 | 方法线审阅批次记录 16 个候选及其本轮 practical screening | 当前保留的16个名称均已完成本轮授权的 practical screening | 一致 | 数字一致；压缩无失真 |
| NMC-0020 | owner-review-batch-001.zh-CN.md:L34 | Owner-visible 形态规则来自 Owner 直接指令 | 这条规则来自 Owner 直接指令，优先于…Controller 决策 | 一致 | 来源自身断言，账本忠实镜像 |
| NMC-0021 | naming-blackboard/process-ledger-v2.md:L3 | v1 保留于 git 历史 | v1（另一组 Agent 的产出）保留于 git 历史 | 一致 | — |
| NMC-0022 | naming-blackboard/process-ledger-v2.md:L47 | 无>1 个独立 job 的外部证据不得晋升 stable 规则 | 外部证据晋升闸：无 >1 个独立 job 的外部证据，不得晋升 stable 规则 | 一致 | 枚举一致 |
| NMC-0023 | NAMING_RECOVERY.md:L161 | 最大未知=exact .com 二级市场预算与质量/成本优先级 | Owner 对 exact .com 的现实二级市场预算边界…及质量与低购置成本之间的优先级 | 一致 | 忠实收敛表述 |
| NMC-0024 | naming-blackboard/owner-decision.md:L49 | 第一梯队 5 个逐项标记，但该行本身不是已完成选择 | 第一梯队 5 个：每行标「OK/喜欢/不要」 | 一致（见§2 备注） | 前半逐字；后半为显式澄清，非伪造 |
| NMC-0025 | generation-capability-recovery-contract.md:L13 | 禁止从生成数量请求直接跳到生成 | 不得从 generate N names / 补一批名字 / 扩大候选池 直接跳到生成 | 一致 | — |

### 正向抽查汇总

- 抽查条数：**25**（全部）。
- 不一致条数：**0**。
  - 事实反转：**0**。
  - 数字 / 枚举不符：**0**（35 / 14 / 16 / 5 / 0+0 等均与来源一致）。
  - 把「推断 / 未定位」写成「事实 / 已确认」：**0**。
  - 把「未读」写成「已读」：**0**（GAP-01 / GAP-LIVE-FRESHNESS 等「外部不可达 / 未读」状态在 gaps 段如实标注，未在某条 claim 中被冒充为已读）。
- 每行 claim 的 `statement` 与其 `source` 锚点原文语义一致，无忠实性偏差。

---

## 2. 证据冒充抽查（claim_type 与来源性质）

> 本账本 25 条 claim 的 `claim_type` 全部为 `fact`，未使用 owner_explicit / controller_inference / assessment。
> 抽查 5 条，核对「fact」标签是否与来源实际性质相符。

| # | claim_type | 来源性质 | 判定 | 备注 |
|---|---|---|---|---|
| NMC-0001 | fact | 镜像 RECOVERY L7 原文（meta-事实：来源记录 X） | 称职 | 陈述为「RECOVERY 记录…」，是来源内容事实，非 Reviewer 推断 |
| NMC-0017 | fact | 镜像 yaml 字段 `status: process_review`（逐字） | 称职 | 结构化字段，逐字一致 |
| NMC-0019 | fact | 镜像 owner-review-batch L5 原文（16 个名称已完成 screening） | 称职 | 来源明确记录，非推断 |
| NMC-0020 | fact | 镜像来源自身断言「这条规则来自 Owner 直接指令」 | 称职 | 来源自己声称 Owner 直接指令；账本未升级为 Reviewer 自有判断 |
| NMC-0024 | fact | 前半镜像 owner-decision L49；后半「该行本身不是已完成选择」为 Reviewer 侧澄清 | 轻微（非冒充） | 见下 |

### 冒充抽查结论

- 抽查条数：**5**。
- 把 controller_inference / assessment 冒充为 owner_explicit / fact：**0**。
- 边界提示（NMC-0024）：该 claim 在镜像来源指令（「第一梯队 5 个：每行标 OK/喜欢/不要」）之后，附加了 Reviewer 侧澄清「但该行本身不是已完成选择」。此从句属**评估 / 解释**，并非来源逐字记录，却被并入 `claim_type: fact` 的同一 statement 内。该澄清**真实且无歧义**（来源该行标记位为空白 `___`，确非已完成选择），因此不构成事实伪造或冒充，仅属「fact 型 claim 内夹带一句 Reviewer 评估」的轻微标签粒度问题，不影响忠实性。

### 结构性观察（非不一致，供 Owner 裁定）

- 账本全部 claim 统一标 `claim_type: fact`，并用 `authority_role`（mirrors_pointer / accepted_rule / primary_source / historical_snapshot）与 `assertion_mode`（conditional / fact）承载不确定性区分。这符合其「可追溯镜像索引」设计，但意味着任务给定的 4 类精细 taxonomy（owner_explicit / controller_inference / fact / assessment）在本账本中**未启用**——若后续要求区分「Owner 明示」与「Controller 推断」，需在 schema 层补 claim_type 取值，而非在本轮抽样中发现的缺陷。

---

## 3. 总体结论

- **正向语义忠实性**：抽查 25/25 条全部一致，数字、枚举、条件语气、未读/未定位状态均与来源逐字或忠实镜像相符，未发现事实反转、数字不符或「推断/未读冒充事实/已读」。
- **证据冒充**：抽查 5/5 条未发现把推断/评估冒充为事实/明示；唯一边界项（NMC-0024 夹带真实澄清）不构成伪造。
- **账本可信度判定**：**在语义忠实维度可信**。抽样内 claim 对其声明来源的 restatement 准确，未篡改、未伪造、未越权升级证据状态。
- **与 latest-audit 的关系**：测试审计的独立 FAIL 仅落在 §6.4 分层可证伪（superseded_by→L3 驱动缺失），属 verify.py 实现/函数定义问题，**不属语义忠实性**，本交叉审查不覆盖该实现层结论；审计中「结构错误计数全 0（含 evidence masquerade=0）」与本次语义抽样结论相互印证。
- **建议 Owner / Reviewer 后续关注**：① 若需精细 claim_type 区分，补 schema 取值；② NMC-0024 式「fact 内夹评估」可拆为独立 assessment claim 以提升可追溯性；③ 以上均不改变本轮「账本可信」结论。
