# review2-codex｜合成草稿 v2 定向复审

> 复审范围：只核对 `review-codex.md` 上一轮明确标为「反对」的三项，不扩展为全面审核。

## 1. Claim 账本被晋升为唯一状态源

**已解决。**

v2 §1.1 明确把 `naming-claims.yaml` 定义为 `Proposed Traceability Index`，声明它不是 Canonical YAML，也不覆盖 Owner 原话、Issue/PR、Canonical YAML、运行时一手记录或 Git evidence。“单一”被收敛为默认阅读入口恰好一个，准确恢复了 P1“登记与投影不等于事实源”的原意。

## 2. 提前撤销 `NAMING_RECOVERY.md` 的状态职责

**已解决。**

v2 将迁移改为 `Add → Compare → Authorize → Retire`：Phase A 只新增候选系统，Phase A/B 验证期内 `NAMING_RECOVERY.md` 继续承担原职责；只有生成接管链、停止条件和状态迁移通过验证后，才另行请求 Owner/Governance 决定是否收敛其职责。该处理消除了“新链未验证就先拆旧入口”的风险。

## 3. 当前必须恰好一个 Owner 阻塞

**已解决。**

v2 §2.5 将 `owner_blocking` 改为 `blocking && requires_owner` 的派生字段，明确数量不预设，并要求全量展示真实阻塞。当前状态及 Owner Gate 数量继续列为 `UNRESOLVED-1`，相关诊断题在关闭前不计通过分，因此不再存在“未决事实被预写成验收真值”的矛盾。

## 结论

**收敛。** 上一轮三项「反对」均已被正确处理，本次定向复审未发现这些修正引入新的同类问题。
