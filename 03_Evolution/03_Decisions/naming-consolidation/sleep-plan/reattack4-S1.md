# 260916_S1_睡眠机制最终收敛确认

> 复审对象：`consolidated-v4.md`（v5）
> 判定范围：只判断机制方向；预算、部署、实现待办与 Owner/Governance 授权不计入缺陷

## 判定

**尚未机制级收敛。**仍有一条可使单事件过拟合穿透归纳晋升门的机制级致命缺陷。

## 机制级新缺陷：`A(x)` 验证来源独立，却未验证观察事件独立

v5 声称：

> “恢复并对象化跨事件归纳晋升门 `A(x)`：`abstraction_floor` 强制至少 2 个独立 lineage、至少 2 个不同 revision，并完成反例扫描。”（`consolidated-v4.md:12`）

但实际硬门只要求：

> “`|independent_lineage_ids| >= 2`”（`consolidated-v4.md:369`）

> “`|source_revisions| >= 2`”（`consolidated-v4.md:370`）

`abstraction_floor` 没有保存或校验 `distinct_observed_event_ids`，K16 也没有要求至少两个独立事件。来源、记录或 revision 独立，不等于被观察现象独立；同一次 Owner 反馈可以被黑板、提交记录和状态文档分别转述，形成多个 lineage 与 revision，却仍只是一个事件。

因此，v5 名义上限制“跨事件归纳”，机械门实际只限制“跨记录归纳”。这会让它要阻断的单参照过拟合继续合法晋升。

### 可证伪反例

1. Owner 只在事件 `E1` 中对候选 “Merosophy” 给过一次正向反馈。
2. `E1` 被两个独立记录链保存：黑板记录 `L1/R1` 与后续状态总结 `L2/R2`；二者拥有不同 lineage、不同 immutable revision，但都通过 provenance 指向同一事件 `E1`。
3. 系统提交 `assessment × conditional × generalization`：“在已观察样本中，Owner 可能偏好该 morphotype”，并列出两个 anchors；完整 snapshot 中没有反例，故反例扫描完成且返回零命中 receipt。
4. 当前 K16 的 lineage、revision、扫描与 receipt 条件全部通过，但 `observed_scope` 去重后只有 `{E1}`。

若该 Claim 可进入 candidate，`A(x)` 未阻断单事件过拟合；若被拒绝，则实现使用了 v5 未定义的事件独立门。该反例不依赖预算、部署、实现质量或 Owner 授权，直接证伪现有归纳证据下限。

## 最低修正

`abstraction_floor` 必须增加稳定、可追溯的 `observed_event_ids`，并要求：

1. `|distinct_observed_event_ids| >= 2`；同一事件的转述、镜像、摘要与跨 revision 记录只计一次。
2. lineage、revision 与 event 三类独立性同时满足；任何一类不能代替另一类。
3. K16 与 M23 增加“两个独立来源记录同一事件”的变异，去重后单事件必须拒绝晋升。

因此，本轮判定为：**存在机制级新缺陷，尚未收敛。**
