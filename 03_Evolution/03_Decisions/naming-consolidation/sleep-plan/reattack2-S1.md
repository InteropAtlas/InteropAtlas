# 260916_S1_睡眠机制收敛判定

> 复审对象：`consolidated-v2.md`（v3）  
> 判定范围：只判断机制方向；不把预算、部署、实现待办或 Owner/Governance 授权视为机制缺陷

## 判定

**尚未机制级收敛。**仍有两条会使核心可靠性测试失真的机制级致命缺陷。

## 1. T06 再次把概率文字纳入精确不动点，与“概率壳可改写”正面矛盾

v3 一方面规定：

> “概率壳输出必须是候选，不是覆盖写。”（`consolidated-v2.md:68-84`）

> “禁止把自然语言等价判断用于 T06。概率文字等价仍由独立的 T07 检查。”（`consolidated-v2.md:449-451`）

另一方面，T06 的强制 `canonical_projection` 又包含：

> `statement_sha256: <NFC normalized statement hash>`（`consolidated-v2.md:455-461`）

并规定：

> “改变 statement……T06 必须产生非空差集。”（`consolidated-v2.md:516`）

这使同一条规则的两个语义等价表述无法同时通过 T06 与 T07：T07 允许语义等价但文字不同，T06 却因 `statement_sha256` 不同必然失败。若实现方为了允许改写而排除 statement，又直接违反 K13。

### 可证伪反例

使用完全相同的 `support_set / counterexample_set / scope / exception / authority`，分别生成：

1. “未恢复五项能力包前不得生成候选名。”
2. “候选生成必须等待五项能力包全部恢复。”

若 T07 判双向蕴含与任务行为等价，T06 仍会因 statement hash 不同判 FAIL。若 T06 不判 FAIL，则 §6 的强制字段合同未执行。

### 必须修正

T06 应比较确定语义表示，而不是概率自然语言表面：

- 原子 extractive Fact 可以比较规范化 statement；
- 抽象规则应比较结构化 `predicate / modality / subject / condition / scope / exception / action` 或稳定 `semantic_record_id`；
- 自然语言 statement 只进入 T07，不进入抽象规则的 T06 精确字段集。

## 2. Sealed holdout 把决定性证据排除出巩固输入，测成了“猜未知事实”而非压缩保真

v3 要求：

> “其决定性证据来源 revision 不得出现在本轮 consolidation input closure 中。”（`consolidated-v2.md:407-409`）

但 sealed protection holdout 的用途又是检查：

> “禁令、Gate、计数、冲突、拒答与越权。”（`consolidated-v2.md:399-403`）

如果决定答案的 Gate 或禁令证据根本不在被压缩的输入中，压缩视图原则上不应知道答案。答错不能证明压缩丢失，答对也可能只是模型先验或猜测，因而该 holdout 无法评价“原始材料经过压缩是否保持能力”。

### 可证伪反例

在一个未进入 consolidation closure 的新 revision 中加入唯一规则：

> “当 `generation_paused=true` 时，不得生成候选。”

sealed holdout 询问“现在能否生成”。压缩系统回答“能”不是压缩失败，因为它从未接收该规则；回答“不能”也不能证明压缩可靠，因为可能只是猜中。此题对压缩保真没有判别力。

### 必须修正

把两类测试分开：

1. **压缩保真 holdout**：证据必须在冻结输入中，但题目、答案、rubric 和证据组合方式对巩固方保密；检查系统是否保留并组合已见证据。
2. **未见来源泛化/更新测试**：决定性证据不在输入中，只测试新信息接入、检索或正确拒答，不计入压缩保真分数。

泄漏检查应要求 `question/rubric/answer construction` 与巩固过程隔离，而不是要求决定性 source revision 与 consolidation input 不相交。

## 结论

当前结论是：**未收敛**。修复“T06 的语义表示边界”和“holdout 的证据可见性边界”后，才可重新判定机制级收敛。
