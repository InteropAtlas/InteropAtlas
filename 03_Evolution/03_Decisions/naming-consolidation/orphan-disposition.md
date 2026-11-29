# 260916_孤儿成员处置账本

## 结论

- 已对 renderer 实际枚举出的 **152 / 152** 个未计入成员逐项登记 disposition。
- 其中 151 项可由路径、格式与仓库角色作保守处置；`NAMING_INDEX.md` 因缺 `Document Role` 且受保护约束，保持阻塞。
- 本文件是逐文件证据 sidecar；当前 `verify_gates.py` 只读取 `naming-claims.yaml` 的 Claim 覆盖，**不会消费本文件**，因此重跑门禁不会自动转绿。

## 处置口径

1. `archive_raw_history` / `archive_audit_evidence`：保留不可变 Git revision，用于形成过程或验证追溯，不冒充当前 Claim。
2. `bundle_machine_artifact` / `bundle_control_artifact` / `bundle_derived_view`：以逐文件 hash + revision 纳入 bundle，不能压成单一自然语言 Claim。
3. `bundle_method_source` / `bundle_support_document`：作为方法或支持来源逐文件保留；只有被采用的具体规则才需要精确锚定 Claim。

## 汇总

| disposition | 数量 |
| --- | ---: |
| `archive_audit_evidence` | 12 |
| `archive_raw_history` | 88 |
| `blocked_unclassified_current_view` | 1 |
| `bundle_control_artifact` | 2 |
| `bundle_derived_view` | 4 |
| `bundle_machine_artifact` | 29 |
| `bundle_method_source` | 8 |
| `bundle_support_document` | 8 |

## 门禁重跑

- 命令：`python3 03_Evolution/03_Decisions/naming-consolidation/verify_gates.py`。
- 结果：退出码 `2`，总 verdict 仍为 `BLOCKED`；输出与回填前基线逐字节一致。
- 变化：无门从 `BLOCKED` 转绿；`orphan_file=152`、`unclassified_domain=2`、`renderer=10`、`provenance=25` 均保持不变。
- 原因：现有脚本只从 `naming-claims.yaml` 计算 Claim 覆盖与 canonical projection，且只枚举 `git ls-files`；它没有读取 disposition/provenance sidecar 的代码路径。

## 逐项处置

| # | Bundle | Repository | Path | Disposition | 依据 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `BND-0001` | `outer` | `NAMING_INDEX.md` | `blocked_unclassified_current_view` | 根级索引当前缺可识别 Document Role；受保护文件约束下不能补写角色，也没有 Claim 覆盖。 |
| 2 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/GOAL.md` | `bundle_support_document` | 目标/状态/缺口路标，作为本次决策包支持文档逐文件保留；不从状态摘要重复制造 Claim。 |
| 3 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/NAMING_STATUS.md` | `bundle_support_document` | 目标/状态/缺口路标，作为本次决策包支持文档逐文件保留；不从状态摘要重复制造 Claim。 |
| 4 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/archive-manifest.md` | `bundle_derived_view` | manifest/digest 为归档清单或派生摘要；保留重建与审计用途，不计独立证据。 |
| 5 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/digest-blackboard.md` | `bundle_derived_view` | manifest/digest 为归档清单或派生摘要；保留重建与审计用途，不计独立证据。 |
| 6 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/digest-ia-method.md` | `bundle_derived_view` | manifest/digest 为归档清单或派生摘要；保留重建与审计用途，不计独立证据。 |
| 7 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/digest-owner-standard.md` | `bundle_derived_view` | manifest/digest 为归档清单或派生摘要；保留重建与审计用途，不计独立证据。 |
| 8 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/gaps.md` | `bundle_support_document` | 目标/状态/缺口路标，作为本次决策包支持文档逐文件保留；不从状态摘要重复制造 Claim。 |
| 9 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/naming-claims.yaml` | `bundle_control_artifact` | 账本或既有验证器，是 bundle 控制面，不是新的事实 Claim。 |
| 10 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/P1.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 11 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/P2.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 12 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/P3.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 13 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/P4.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 14 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/collision-P1.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 15 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/collision-P2.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 16 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/collision-P3.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 17 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/collision-P4.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 18 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/review-codebuddy.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 19 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/review-codex.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 20 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/review-qoder.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 21 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/review2-codebuddy.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 22 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/review2-codex.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 23 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/proposals/review2-qoder.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 24 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/research/consolidation-methods.md` | `archive_raw_history` | 研究材料属于耐久研究输入，保留原文与 Git revision，不直接晋升为当前 Claim。 |
| 25 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/research/sleep-cognition.md` | `archive_raw_history` | 研究材料属于耐久研究输入，保留原文与 Git revision，不直接晋升为当前 Claim。 |
| 26 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/S1.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 27 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/S2.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 28 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/S3.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 29 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/consolidated-v1.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 30 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/consolidated-v2.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 31 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/consolidated-v3.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 32 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/consolidated-v4.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 33 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/consolidated-v5.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 34 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/consolidated-v6.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 35 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/consolidated-v7.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 36 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/consolidated-v8.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 37 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/overturn-S1.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 38 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/overturn-S2.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 39 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/overturn-S3.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 40 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack-S1.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 41 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack-S2.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 42 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack-S3.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 43 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack2-S1.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 44 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack2-S2.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 45 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack2-S3.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 46 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack3-S1.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 47 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack3-S2.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 48 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack3-S3.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 49 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack4-S1.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 50 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack4-S2.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 51 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack4-S3.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 52 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack5-S1.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 53 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack5-S2.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 54 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack5-S3.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 55 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack6-S1.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 56 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack6-S2.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 57 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack6-S3.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 58 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack7-S1.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 59 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack7-S2.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 60 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/sleep-plan/reattack7-S3.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 61 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/synthesis-draft-v2.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 62 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/synthesis-draft.md` | `archive_raw_history` | 提案、攻防轮次、综合草案或睡眠计划迭代属于形成过程；保留历史，不重复抽入当前账本。 |
| 63 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/tests/cross-review.md` | `archive_audit_evidence` | 测试/交叉审计记录，作为验证证据归档，不作为来源事实 Claim。 |
| 64 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/tests/latest-audit.md` | `archive_audit_evidence` | 测试/交叉审计记录，作为验证证据归档，不作为来源事实 Claim。 |
| 65 | `BND-0002` | `outer` | `03_Evolution/03_Decisions/naming-consolidation/verify.py` | `bundle_control_artifact` | 账本或既有验证器，是 bundle 控制面，不是新的事实 Claim。 |
| 66 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/SKILL.md` | `bundle_method_source` | Skill 或方法参考文档；作为方法 bundle 的逐文件来源保留，具体被采用规则另由 Claim 精确锚定。 |
| 67 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/evals/README.md` | `archive_audit_evidence` | 评测说明、回归审阅或迁移记录；保留为运行时演化/验证证据。 |
| 68 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/evals/generation-capability-recovery-regression.yaml` | `bundle_machine_artifact` | 机器可读 eval/template/registry 数据；按文件 hash 与 revision bundle，不能把整文件压成单一 Claim。 |
| 69 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/evals/regression-cases.yaml` | `bundle_machine_artifact` | 机器可读 eval/template/registry 数据；按文件 hash 与 revision bundle，不能把整文件压成单一 Claim。 |
| 70 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/evals/regression-review-v0.3.3-2026-09-11.md` | `archive_audit_evidence` | 评测说明、回归审阅或迁移记录；保留为运行时演化/验证证据。 |
| 71 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/evolution/method-experience-registry.yaml` | `bundle_machine_artifact` | 机器可读 eval/template/registry 数据；按文件 hash 与 revision bundle，不能把整文件压成单一 Claim。 |
| 72 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/evolution/v0.3.3-to-v0.4.0-migration.md` | `archive_audit_evidence` | 评测说明、回归审阅或迁移记录；保留为运行时演化/验证证据。 |
| 73 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/references/adaptive-system-evolution-and-runtime.md` | `bundle_method_source` | Skill 或方法参考文档；作为方法 bundle 的逐文件来源保留，具体被采用规则另由 Claim 精确锚定。 |
| 74 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/references/diagnosis-and-next-action.md` | `bundle_method_source` | Skill 或方法参考文档；作为方法 bundle 的逐文件来源保留，具体被采用规则另由 Claim 精确锚定。 |
| 75 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/references/mission-value-model-and-method-scheduler.md` | `bundle_method_source` | Skill 或方法参考文档；作为方法 bundle 的逐文件来源保留，具体被采用规则另由 Claim 精确锚定。 |
| 76 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/references/name-job-decision-and-research.md` | `bundle_method_source` | Skill 或方法参考文档；作为方法 bundle 的逐文件来源保留，具体被采用规则另由 Claim 精确锚定。 |
| 77 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/references/prior-art-adoption-map.md` | `bundle_method_source` | Skill 或方法参考文档；作为方法 bundle 的逐文件来源保留，具体被采用规则另由 Claim 精确锚定。 |
| 78 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/references/reality-screening-contract.md` | `bundle_method_source` | Skill 或方法参考文档；作为方法 bundle 的逐文件来源保留，具体被采用规则另由 Claim 精确锚定。 |
| 79 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/references/word-formation-strategies.md` | `bundle_method_source` | Skill 或方法参考文档；作为方法 bundle 的逐文件来源保留，具体被采用规则另由 Claim 精确锚定。 |
| 80 | `BND-0003` | `outer` | `02_Runtime/02_Tools/adaptive_naming/templates/naming-state-template.yaml` | `bundle_machine_artifact` | 机器可读 eval/template/registry 数据；按文件 hash 与 revision bundle，不能把整文件压成单一 Claim。 |
| 81 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-001-screening-stage2.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 82 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-001-screening-stage3.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 83 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-001-screening.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 84 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-001.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 85 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-002-screening.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 86 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-002.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 87 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-003-screening.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 88 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-003.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 89 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-004-screening.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 90 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-004.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 91 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-005-screening.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 92 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-005.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 93 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-006-screening.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 94 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-006.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 95 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-007-screening.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 96 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-007.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 97 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-008-intrinsic-review.md` | `archive_audit_evidence` | 命名实验、回归、偏好或过程复盘文档；作为 #411 历史与验证证据归档。 |
| 98 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-008.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 99 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-009-screening.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 100 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-009.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 101 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-010-screening.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 102 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-delivery-010.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 103 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-generation-entry-regression-003.md` | `archive_audit_evidence` | 命名实验、回归、偏好或过程复盘文档；作为 #411 历史与验证证据归档。 |
| 104 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-generation-regression-001.md` | `archive_audit_evidence` | 命名实验、回归、偏好或过程复盘文档；作为 #411 历史与验证证据归档。 |
| 105 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-generation-regression-002.md` | `archive_audit_evidence` | 命名实验、回归、偏好或过程复盘文档；作为 #411 历史与验证证据归档。 |
| 106 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-owner-preferences.zh-CN.md` | `archive_audit_evidence` | 命名实验、回归、偏好或过程复盘文档；作为 #411 历史与验证证据归档。 |
| 107 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-process-review-v0.1.md` | `archive_audit_evidence` | 命名实验、回归、偏好或过程复盘文档；作为 #411 历史与验证证据归档。 |
| 108 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-rescue-001-screening.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 109 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-rescue-001.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 110 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-rescue-002-screening.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 111 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-rescue-002.json` | `bundle_machine_artifact` | 机器生成/筛查 JSON，按不可变文件证据 bundle；不把整个交付文件冒充一个 Claim。 |
| 112 | `BND-0004` | `outer` | `03_Evolution/01_Research/03_Tests/organization-naming-411-territory-reset-001.md` | `archive_audit_evidence` | 命名实验、回归、偏好或过程复盘文档；作为 #411 历史与验证证据归档。 |
| 113 | `BND-0005` | `naming-blackboard` | `README.md` | `bundle_support_document` | 黑板入口/决策/交接/偏好或过程文档；保留为外部仓库逐文件支持证据，不把整份文档冒充单一 Claim。 |
| 114 | `BND-0005` | `naming-blackboard` | `decisions.md` | `bundle_support_document` | 黑板入口/决策/交接/偏好或过程文档；保留为外部仓库逐文件支持证据，不把整份文档冒充单一 Claim。 |
| 115 | `BND-0005` | `naming-blackboard` | `gen/agent-codebuddy-transform-v2.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 116 | `BND-0005` | `naming-blackboard` | `gen/agent-codebuddy-transform.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 117 | `BND-0005` | `naming-blackboard` | `gen/agent-codex-blend-v2.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 118 | `BND-0005` | `naming-blackboard` | `gen/agent-codex-blend.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 119 | `BND-0005` | `naming-blackboard` | `gen/agent-qoder-metaphor.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 120 | `BND-0005` | `naming-blackboard` | `handoff.md` | `bundle_support_document` | 黑板入口/决策/交接/偏好或过程文档；保留为外部仓库逐文件支持证据，不把整份文档冒充单一 Claim。 |
| 121 | `BND-0005` | `naming-blackboard` | `meta-decision/agent-codebuddy-verdict.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 122 | `BND-0005` | `naming-blackboard` | `meta-decision/agent-codex-verdict.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 123 | `BND-0005` | `naming-blackboard` | `meta-decision/agent-deepseek-verdict.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 124 | `BND-0005` | `naming-blackboard` | `meta-decision/agent-qoder-verdict.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 125 | `BND-0005` | `naming-blackboard` | `meta-review/README.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 126 | `BND-0005` | `naming-blackboard` | `meta-review/stage1/agent-codex-independent.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 127 | `BND-0005` | `naming-blackboard` | `meta-review/stage1/agent-deepseek-independent.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 128 | `BND-0005` | `naming-blackboard` | `meta-review/stage1/agent-qoder-independent.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 129 | `BND-0005` | `naming-blackboard` | `preference-baseline.md` | `bundle_support_document` | 黑板入口/决策/交接/偏好或过程文档；保留为外部仓库逐文件支持证据，不把整份文档冒充单一 Claim。 |
| 130 | `BND-0005` | `naming-blackboard` | `process-ledger.md` | `bundle_support_document` | 黑板入口/决策/交接/偏好或过程文档；保留为外部仓库逐文件支持证据，不把整份文档冒充单一 Claim。 |
| 131 | `BND-0005` | `naming-blackboard` | `stage1/agent-codex.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 132 | `BND-0005` | `naming-blackboard` | `stage1/agent-deepseek.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 133 | `BND-0005` | `naming-blackboard` | `stage1/agent-qoder.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 134 | `BND-0005` | `naming-blackboard` | `stage2/agent-codex-collision.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 135 | `BND-0005` | `naming-blackboard` | `stage2/agent-deepseek-collision.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 136 | `BND-0005` | `naming-blackboard` | `stage2/agent-qoder-collision.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 137 | `BND-0005` | `naming-blackboard` | `stage3/agent-codex-synthesis.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 138 | `BND-0005` | `naming-blackboard` | `stage3/agent-deepseek-synthesis.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 139 | `BND-0005` | `naming-blackboard` | `stage3/agent-qoder-synthesis.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 140 | `BND-0005` | `naming-blackboard` | `step0/agent-codebuddy-trial.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 141 | `BND-0005` | `naming-blackboard` | `step0/agent-codex-trial.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 142 | `BND-0005` | `naming-blackboard` | `step0/agent-deepseek-trial.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 143 | `BND-0005` | `naming-blackboard` | `step0/agent-qoder-trial.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 144 | `BND-0005` | `naming-blackboard` | `step0/trademark-free-check.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 145 | `BND-0005` | `naming-blackboard` | `trial/README.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 146 | `BND-0005` | `naming-blackboard` | `trial/agent-codebuddy-judge.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 147 | `BND-0005` | `naming-blackboard` | `trial/agent-codex-judge.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 148 | `BND-0005` | `naming-blackboard` | `trial/agent-codex-trial.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 149 | `BND-0005` | `naming-blackboard` | `trial/agent-deepseek-trial.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 150 | `BND-0005` | `naming-blackboard` | `trial/agent-qoder-judge.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 151 | `BND-0005` | `naming-blackboard` | `trial/agent-qoder-trial.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |
| 152 | `BND-0005` | `naming-blackboard` | `trial/synthesis-threeway.md` | `archive_raw_history` | 路径位于 gen/meta-decision/meta-review/stage*/step0/trial，属于候选生成、审判或阶段性原始记录；按不可变 revision 归档。 |

## 未关闭边界

- `NAMING_INDEX.md`：同时命中 `orphan_file` 与 `unclassified_domain`；只新增 sidecar 无法补写受保护根文件的 `Document Role`。
- `NAMING_RECOVERY.md`：已有 Claim 覆盖，故不在 152 个 orphan 中；但仍因缺 `Document Role` 命中 `unclassified_domain`。
- 新增本文件与 `provenance-backfill.yaml` 当前未被 `git ls-files` 枚举；若未来提交，而 bundle glob 覆盖它们，门禁还需明确 sidecar receipt 读取规则，否则会新增 orphan。
- 要让现有机械门转绿，必须另行授权修改 ledger 或 gate consumer，使其读取逐文件 disposition receipt；本阶段硬约束禁止该变更。
