# 260916_S1_睡眠机制最终确认

> 复审对象：`consolidated-v5.md`（v6）
> 判定范围：只判断机制方向；预算、部署、实现待办与 Owner/Governance 授权不计入缺陷

## 判定

**尚未机制级收敛。**仍有一条会让睡眠系统跨轮次自我制造“外部独立证据”的机制级致命缺陷。

## 机制级新缺陷：`evidence_origin` 是相对当前 epoch 的状态，不是永久因果来源

v6 规定：

> “`evidence_origin=external_to_consolidation` 的机械条件是：该 job 的输出已存在于本 epoch 冻结 source manifest，且 `created_by_epoch_id != current_consolidation_epoch_id`。”（`consolidated-v5.md:102`）

同时，K16 允许计数的 job 条件包含：

> “`job_role=observation_origin && evidence_origin=external_to_consolidation`”（`consolidated-v5.md:396`）

这把“不是本轮生成”误当成“不是睡眠系统生成”。某个产物在生成轮被标为 `consolidation_internal`，进入下一轮后，其 `created_by_epoch_id` 天然不等于新的 `current_consolidation_epoch_id`；按现有机械条件，它即可被重新判为 `external_to_consolidation`。文档没有定义跨 epoch 永久继承的内部来源污点，也没有要求沿派生祖先闭包证明“从未由 consolidation 产生”。

结果是：睡眠系统只需等待一轮，就可能把自己的评测、反例建议或合成观察洗成外部证据，再用这些证据支持下一轮归纳；job/event 双轴无法阻止这种跨轮自证，因为伪独立产物可以拥有不同 job、event、series 与 revision。

### 可证伪反例

1. epoch `E1` 的睡眠循环生成两个内部评测观察 `J1/O1` 与 `J2/O2`；二者分别拥有不同 `job_root_id`、`observed_event_id`、`source_series_id` 与 revision，并在 `E1` 正确标为 `consolidation_internal`。
2. 两个产物被保存进后续冻结 source manifest；没有新增外部材料、Owner 反馈或独立观察。
3. epoch `E2` 开始时，`created_by_epoch_id(J1/J2)=E1 != E2`。按 v6 第 102 行的机械条件，二者可被判为 `external_to_consolidation`。
4. 二者均为 `observation_origin`，且 job、event、series、revision 各不相同；反例扫描零命中并取得 receipt。
5. 当前 K16 的全部计数门因此通过，内部生成的结论可晋升为 generalization candidate。

若 `E2` 接受该晋升，系统已用自身旧输出伪造外部独立证据；若拒绝，则实现依赖了 v6 未定义的永久因果污点规则。该反例不依赖预算、部署、实现质量或 Owner 授权，直接证伪证据独立机制。

## 最低修正

`evidence_origin` 必须改为不可随 epoch 改写的因果属性，而不是“是否由当前轮生成”：

1. 为每个 observation job 保存不可变 `origin_class` 与完整 `derived_from` provenance DAG；任一祖先来自 consolidation，后代默认持续为 `consolidation_internal_derived`。
2. `external_to_consolidation` 只在来源合同证明其根 job 独立于全部 consolidation epoch 时成立；跨轮存放、重放、迁移或人工转录本身不能洗白。
3. K16 增加祖先闭包检查；新增变异：把 `E1` 内部产物放入 `E2` manifest，仍必须计 0 个外部 job。

因此，本轮判定为：**存在机制级新缺陷，尚未收敛。**
