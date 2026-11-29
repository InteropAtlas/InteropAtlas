# 260916_S1_睡眠机制最终确认

> 复审对象：`consolidated-v7.md`（v8）
> 判定范围：只判断机制方向；预算、部署、实现待办、Owner/Governance 授权与下位参数化不计入缺陷

## 判定

**机制级收敛。**未发现仍会导致方案方向错误的机制级致命缺陷。

## 收敛依据

1. v7 的闭包方向缺陷已关闭：`consolidation_derived` 只沿已发布产物到派生后继的正向因果边传播；`support_set/source_set` 保留为引用图，不再反向污染真实外部来源。
2. 循环诱发的外部反馈已由 event 级 `elicitation`、独立 intake witness 与至少两个 `spontaneous` 锚的合取门隔离；缺记录或冲突一律 BLOCKED，不能凭新 job/event 洗白。
3. published artifact、job/event、event-intake registry 的 hash 被钉入 epoch projection；历史重导不能自行选择最新 registry，避免同一输入因 provenance 头漂移获得伪通过。

我未找到一个同时满足 v8 全部合同、却仍能把睡眠自产或诱发反馈伪装成独立外部证据，或把被引用的真实外部证据反向污染的可证伪反例。剩余的历史映射、展示集合重建、阈值、registry 格式、runner 与迁移均已明确失败关闭，属于题面排除的实现、迁移或下位参数化问题。

## 结论

**机制级收敛。**
