# 260916_S1_睡眠机制最终确认

> 复审对象：`consolidated-v6.md`（v7）
> 判定范围：只判断机制方向；预算、部署、实现待办与 Owner/Governance 授权不计入缺陷

## 判定

**尚未机制级收敛。**永久因果污点的方向正确，但 v7 把因果派生闭包与引用可达闭包合并，导致真实外部证据在被睡眠产物引用后永久失去外部身份。

## 机制级新缺陷：双向全图可达把“被引用”误判为“由其派生”

v7 规定：

> “`consolidation_derived` 沿 `derived_from / predecessor / successor / ... / source_set / support_set` 的全图传递闭包传播。”（`consolidated-v6.md:108`）

并要求：

> “`external_to_consolidation` 要求 anchor、producer job 及其全图祖先/后继均不可达 `published_sleep_artifacts`。”（`consolidated-v6.md:485`）

这里混淆了两种方向相反的关系：

1. **因果派生**：睡眠产物是由外部证据派生的，污点只能从睡眠节点沿派生后继向下传播；
2. **引用消费**：睡眠 Claim 通过 `support_set/source_set` 引用外部证据，不能反向把证据污染成“睡眠派生”。

只要检查 anchor 的所有 successor，任何曾被账本 Claim 引用的真实外部证据都会可达一个 `published_sleep_artifact`。于是证据首次参与巩固后即永久不能再作为外部 anchor；随着轮次推进，可复用外部证据集合单调缩小，最终只剩从未被压缩过的新材料。这会破坏跨轮更新、追加反例与重新归纳，方向上不可成立。

### 可证伪反例

1. 外部 job `J1/J2` 独立产生真实事件证据 `A/B`，二者均非睡眠派生。
2. epoch `E1` 发布 generalization Claim `G1`，其 `support_set=[A,B]`；`G1` 正确标为 `consolidation_derived=true`。
3. epoch `E2` 新增独立外部事件 `C`，系统需要用 `A/B/C` 重新评估或细化同一模式。
4. 因 `G1` 是 `A/B` 的引用后继，`derivation_closure(A/B)` 按 v7 的“祖先/后继全图”必然命中 `G1 ∈ published_sleep_artifacts`。
5. K16 因此把 `A/B` 计为非 external 或直接 BLOCKED；合法的原始外部证据仅因曾被消费而失去身份。

若 `A/B` 被拒绝，跨轮巩固无法复用原始证据；若仍被接受，则违反 v7 第 108、414、426 与 485 行的全图可达合同。该反例不依赖预算、部署、实现质量或 Owner 授权，直接证伪当前闭包方向。

## 最低修正

必须拆开两个图，禁止共用“全图可达”：

1. **因果派生 DAG**：仅沿 `derived_from / copied_from / summarized_from / projection_of` 等从父到子的方向传播 `consolidation_derived`；external 判定只检查节点及其因果祖先，不能检查引用 successor。
2. **引用/保留图**：`support_set / source_set / receipt / view route` 用于 erase、可追溯与泄漏审计，但不得反向改变被引用源的 `evidence_origin`。
3. 新增变异：外部证据 `A` 被 `G1` 引用后，在下一 epoch 与新外部证据 `C` 联合重评；`A` 必须仍为 external，而 `G1` 及其派生物必须持续为 derived。

因此，本轮判定为：**存在机制级新缺陷，尚未收敛。**
