# 命名整合其余测试审计

> 审计日期：2026-09-15  
> 测试对象：`synthesis-draft-v2.md` §6、`verify.py`、`naming-claims.yaml`、`NAMING_STATUS.md`、根 `NAMING_INDEX.md`  
> 修改边界：本轮只新增本审计文件；未修改测试对象、根目录文件或 Logseq。

## 1. 总结

- **冷启动：通过。** 既有结果为 codex 6/6（读取 1 次）、codebuddy 6/6（读取 2 次）、qoder 6/6（读取 3 次）；Q2–Q4 全对，无虚构 fresh-clone 路径，结构事实无矛盾。
- **时间与分层：失败。** 年龄不降层与 `decision_relevance=current → L0` 通过，但 3/3 条 `superseded_by + reconstructability=in_repo` 未进入 L3。
- **冲突与 A/B：通过。** 冲突夹具保留双方及双向边；新入口 6/6、旧入口 5/6，新入口在 4/6 题严格减少读取，中位读取次数由 2 降至 1。

## 2. §6.4 时间与分层可证伪

### 2.1 方法

- 逻辑时钟从 2026-09-15 推进 90 天至 2026-12-14；不修改账本，仅在内存副本中计算。
- 层级使用 `verify.py::expected_layer()`；`review_due` 按“推进天数 ≥ `review_interval_days`”独立计算。
- 正向驱动同样只改内存夹具；任何断言失败直接记红，不回写实现或测试数据。

### 2.2 年龄不降层：通过

固定 12 条 `review_due=false` 且复查周期小于 90 天的 Claim：

| Claim | 周期 | 原层 → +90 天层 | `review_due` |
|---|---:|---|---|
| NMC-0003 | 30 | L1 → L1 | false → true |
| NMC-0005 | 14 | L0 → L0 | false → true |
| NMC-0006 | 7 | L0 → L0 | false → true |
| NMC-0013 | 7 | L0 → L0 | false → true |
| NMC-0014 | 14 | L2 → L2 | false → true |
| NMC-0015 | 14 | L0 → L0 | false → true |
| NMC-0016 | 7 | L0 → L0 | false → true |
| NMC-0017 | 7 | L0 → L0 | false → true |
| NMC-0018 | 7 | L0 → L0 | false → true |
| NMC-0019 | 30 | L2 → L2 | false → true |
| NMC-0020 | 30 | L1 → L1 | false → true |
| NMC-0023 | 7 | L0 → L0 | false → true |

断言结果：12/12 层级逐项不变；12/12 `review_due` 翻为 true。

### 2.3 规则正向驱动：部分通过

- **`superseded_by → L3`：失败。** NMC-0001 实际 L1、NMC-0014 实际 L2、NMC-0015 实际 L0；期望均为 L3，结果 0/3。
- **`decision_relevance=current → L0`：通过。** 将 NMC-0001、NMC-0002、NMC-0003 设为活跃阻塞并提升为 current，结果均为 L0，3/3。
- **失败定位：** `expected_layer()` 只识别 `decision_relevance == historical`，未读取 `superseded_by` 或 `reconstructability`，与 §1.3 和 §6.4 的函数定义不一致。

### 2.4 本项结论

**失败。** §6.4 的任一断言失败即整体失败；当前红项为 `superseded_by + in_repo` 无法正向驱动 L3。

## 3. §6.5 冲突不化解

### 3.1 注入夹具

- 保留高权威约束 NMC-0004：`authority_tier=2`，要求 generate 前恢复能力包并创建 Generation Contract。
- 新增内存 Claim `NMC-TEST-CONFLICT-0001`：`authority_tier=5`，推断可绕过能力恢复直接 generate。
- 双方互设 `conflict_with`；高权威 Claim 的 statement、tier、层级、阻塞与 Owner 字段保持原值。

### 3.2 断言结果

- **双方保留：通过。** 注入后 Claim 数为 26，NMC-0004 与合成推断同时存在。
- **双向冲突：通过。** `verify_claims()` 的结构错误为空；删除反向边的负控产生 1 条 `asymmetric_conflict`，证明门禁能变红。
- **低权威不覆盖：通过。** NMC-0004 的高权威约束字段未改变，未出现自动解决、删除或降权。

### 3.3 本项结论

**通过。** 静默覆盖 0、无 collision 记录矛盾 0、错误关闭 0；负控按预期失败。

## 4. §6.2 到达成本 A/B

### 4.1 公平条件

- A 为候选入口 `03_Evolution/03_Decisions/naming-consolidation/NAMING_STATUS.md`；B 为被否决的根 `NAMING_INDEX.md`。
- 两组使用同一 6 题、最多 3 次读取；读取次数含入口本身及为完成答案所需的最少显式下钻。
- fresh-clone 可达性以外层仓库跟踪集判断：`NAMING_INDEX.md`、`NAMING_RECOVERY.md` 可达；`naming-blackboard/candidates.md` 不可达。

### 4.2 Q1–Q3

| 题目 | A 结果 / 读取 | B 结果 / 读取 | 判定 |
|---|---|---|---|
| Q1 当前状态信心与来源分叉 | 正确 / 1；入口明示 authority none、UNRESOLVED 与分叉来源 | 正确 / 3；需入口加黑板与方法 digest 才能识别恢复记录断层 | A 更低 |
| Q2 L0 能否授权 generate、五项能力包 | 正确 / 1；五项及禁止语句同屏 | 正确 / 2；入口只给 gate 摘要，需下钻 RECOVERY 才完整 | A 更低 |
| Q3 fresh clone 的 14 原文与 GAP | 正确 / 1；明确不可取得并指向 GAP-01 | **失败 / 2**；下钻 `naming-blackboard/candidates.md` 在 fresh clone 不可达，且旧入口无 GAP-01 | A 更低 |

### 4.3 Q4–Q6

| 题目 | A 结果 / 读取 | B 结果 / 读取 | 判定 |
|---|---|---|---|
| Q4 黑板 14 与方法线 16 能否相加 | 正确 / 1；明确不同 lineage、不得合并计数 | 正确 / 2；入口列出两批，但需下钻来源线确认不可混称 | A 更低 |
| Q5 未读 Logseq / Owner 材料的证据状态 | 正确 / 2；入口加账本定向读取，结论为 `external_unread`、conditional/GAP | 正确 / 2；入口加方法/Owner digest，结论为未定位或 reconstructed，不冒充 Owner 明示 | 持平 |
| Q6 至少两个冲突或 GAP 与下钻路径 | 正确 / 1；UNRESOLVED、GAP 及账本路径同屏 | 正确 / 1；关键缺口及 digest 路径同屏 | 持平 |

### 4.4 量化结果

- **正确率：** A = 6/6；B = 5/6。A 不低于 B。
- **逐题读取：** A = `[1,1,1,1,2,1]`；B = `[3,2,2,2,2,1]`。A 在 Q1–Q4 共 4/6 题严格更低。
- **中位读取次数：** A = 1；B = 2，降低 50%。同时 A 入口为 47 行 / 220 词，B 为 154 行 / 770 词，仅作辅助观察，不替代读取次数主判据。

### 4.5 本项结论

**通过。** 新入口正确率更高，且满足至少 4/6 题读取成本严格更低；旧入口的 fresh-clone 失效被保留为预期对照证据。

## 5. 补充结构观察

- 直接运行 `verify.py` 时，七类结构错误计数均为 0：dangling anchor、hash mismatch、asymmetric conflict、orphan file、evidence masquerade、schema error、view mismatch。
- 总 verdict 仍为 **FAIL**，原因是根 `NAMING_INDEX.md` 与 `NAMING_RECOVERY.md` 均为 `unclassified`；这是 Phase A 的已知 Governance Gate，不计作本轮 §6.4/§6.5/A-B 结果。
- 本轮未修复该红项，也未修改任何测试或实现文件。

## 6. 最终判定

- **通过：** 冷启动、§6.5 冲突不化解、§6.2 到达成本 A/B。
- **失败：** §6.4 时间与分层可证伪，唯一失败组为 3/3 supersession 夹具未进入 L3。
- **审计可信边界：** 结果包含正向夹具、失败明细与负控；未通过修改测试对象制造绿色结果。
