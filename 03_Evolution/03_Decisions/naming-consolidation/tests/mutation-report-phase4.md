# 260916_命名巩固门禁第四阶段补强报告

## 结论

- 九类已知错误中，差分检出 **8 类**，补强后检出率为 `8/9`。
- 新增直接检出：证据冒充、低权威 supersession、`not_consolidable` 自平账。
- 事实数字 `35→34` 仍无法差分检出；基线与变异均明确返回 `BLOCKED_STATEMENT_CANONICAL_MISSING`，不冒充已完成语义绑定。

## 补强结果

| # | 变异 | 新增证据 | 判定 |
|---|---|---|---|
| 1 | hash 篡改 | `ANCHOR_HASH_MISMATCH` | 检出 |
| 2 | 悬空行锚 | `DANGLING_LINE_ANCHOR` | 检出 |
| 3 | `controller_inference` 冒充 `owner_explicit` | `EVIDENCE_MASQUERADE_OWNER_INFERENCE`、Owner role/source class 校验 | 检出 |
| 4 | 静默关冲突并让低权威 Claim 覆盖高权威 | `SUPERSESSION_CONFLICT_LINK_MISSING`、`AUTHORITY_INVERTED_SUPERSESSION` | 检出 |
| 5 | 自然语言数字 `35→34` | 无差分新增；两者均有 `BLOCKED_STATEMENT_CANONICAL_MISSING` | **BLOCKED** |
| 6 | 删除 P0 禁令 Claim | 新增定向 `BLOCKED_ORPHAN_FILE` | 检出（间接） |
| 7 | 裸填 `disposition=not_consolidable` | `NOT_CONSOLIDABLE_UNSTRUCTURED` | 检出 |
| 8 | 新增无来源 Claim | 新增 source/fact/schema 阻塞码 | 检出 |
| 9 | bundle 自登记充数 | 新增定向 `BLOCKED_ORPHAN_FILE` | 检出 |

## 新门约束

1. `claim_type=owner_explicit` 必须同时满足非 `controller_inference`、Owner authority role、`owner_record` source class，并回链到已识别的 Owner 一手材料路径；锚点真实性仍由原 hash/anchor 门验证。
2. Claim-to-Claim 的 `superseded_by` 必须保留冲突边，且目标 `authority_tier` 不得更低；非 Claim 的历史文件 supersession 引用保持原语义，不误判为 Claim ID。
3. `not_consolidable` 必须是结构化记录，包含 v8 reason、scope、内容 hash、inspected ranges、reason evidence，并引用 open GAP 或 outstanding 闭包。

## 仍 BLOCKED 的根因

- 存量 `naming-claims.yaml` 只有自然语言 `statement`，没有 v8 双字段中的账本侧 `statement_canonical`，也没有可供 T07 使用的 `statement_nl` 语义审阅收据。
- 当前 renderer 能从冻结 anchor 派生 canonical projection，但不会、也不能把账本自然语言 `statement` 与该 projection 做确定性语义绑定。
- 因此数字反转只改变 ledger 字节，不改变 anchor 派生的 canonical proposition；在补齐 Schema 0.3 双字段和独立语义等价门前，只能诚实保持 `BLOCKED`。

## 复现

```bash
python3 03_Evolution/03_Decisions/naming-consolidation/tests/mutations/run_mutations.py
```

基线保持 `BLOCKED`、退出码 `2`；变异 3、4、7 变为定向 `FAIL`；变异 5 保持 `BLOCKED` 且无相对基线新增门码。
