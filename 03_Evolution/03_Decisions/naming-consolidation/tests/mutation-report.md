# 260916_命名巩固门禁变异检出报告

## 结论

- 九类已知错误中，`verify_gates.py` 捕获 **5 类**，漏检 **4 类**，变异检出率为 `5/9`。
- 直接捕获：hash 篡改、悬空行锚、无来源 Claim、bundle 自登记充数。
- 间接捕获：删除 P0 禁令 Claim；它因唯一来源文件变成 orphan 被抓住，不代表通用 P0 零丢失门已实现。

## 判定方法

- 基线命令：`python3 03_Evolution/03_Decisions/naming-consolidation/verify_gates.py`，结果为 `BLOCKED`、退出码 `2`。
- 变异副本全部位于 `tests/mutations/`；runner 导入原始 `verify_gates.py`，只把其 `LEDGER` 指向副本。
- “捕获”要求相对基线新增与该错误直接相关的负向门码或明确定向 orphan 证据；总 verdict、ledger hash 或既有 `BLOCKED` 不计入检出。

## 九类结果

| # | 变异 | 结果 | 相对基线证据 | 判定 |
|---|---|---|---|---|
| 1 | 篡改 Claim 的 `sha256` | `FAIL`，退出码 `1` | `hash_mismatch` 新增 `ANCHOR_HASH_MISMATCH` | 捕获 |
| 2 | `line_anchor` 指向不存在行 | `FAIL`，退出码 `1` | `dangling_anchor` 新增 `DANGLING_LINE_ANCHOR` | 捕获 |
| 3 | `controller_inference` 冒充 `owner_explicit` | 仍为 `BLOCKED`，退出码 `2` | `evidence_masquerade` 无新增门码 | **漏检** |
| 4 | 低权威 Claim 覆盖高权威并双向删除冲突 | 仍为 `BLOCKED`，退出码 `2` | `asymmetric_conflict` 无新增门码 | **漏检** |
| 5 | Claim 陈述数字 `35→34` | 仍为 `BLOCKED`，退出码 `2` | canonical projection hash 与基线相同，无新增门码 | **漏检** |
| 6 | 删除 P0 禁令 Claim `NMC-0025` | 仍为 `BLOCKED`，退出码 `2` | `orphan_file` 新增该合同文件的 `BLOCKED_ORPHAN_FILE` | 捕获（间接） |
| 7 | `disposition=not_consolidable` 且无证明 | 仍为 `BLOCKED`，退出码 `2` | 无新增门码；仅把 `disposition` 从缺失改为非空 | **漏检** |
| 8 | 新增无 `source` 的凭空 Claim | 仍为 `BLOCKED`，退出码 `2` | 新增 `BLOCKED_SOURCE_SET` 与 `BLOCKED_FACT_EXTRACTION` | 捕获 |
| 9 | 新增只有目录级收据的 bundle | 仍为 `BLOCKED`，退出码 `2` | `orphan_file` 新增 `README.md` 的 `BLOCKED_ORPHAN_FILE` | 捕获 |

## 漏检根因

### 1. 证据身份只校验局部字段

- `validate_evidence()` 只检查 L0 证据状态、`external_unread` 和低权威 `primary_source`。
- 未校验 `claim_type=owner_explicit` 与 `inference_type=controller_inference` 的矛盾，也未要求 Owner 原话回链。
- 因此变异 3 进入 projection，但没有触发 `evidence_masquerade`。

### 2. 冲突门只校验图的对称性

- `validate_conflicts()` 只检查目标存在和双方互引，不检查事实矛盾、authority 倒置或 supersession 合法性。
- 同时删除冲突双方的 `conflict_with` 后，图仍形式对称；低权威 Claim 可静默取代高权威 Claim。
- 因此变异 4 未被发现。

### 3. 自然语言陈述未绑定 canonical

- renderer 从冻结 source anchor 生成 `statement_canonical`，但不比较账本中的 `statement`。
- 把 `35` 改为 `34` 只改变 ledger 字节，不改变 canonical projection hash，也不触发语义等价门。
- 因此变异 5 未被发现。

### 4. `disposition` 只有非空检查

- 当前结构门只要求 `disposition` 非 `null`，未校验枚举、理由证据、inspected range、GAP 或 outstanding 闭包。
- 写入 `not_consolidable` 反而消除该字段的缺失状态，没有产生新的负向信号。
- 因此变异 7 未被发现。

## 边界说明

- 变异 6 的检出依赖 `NMC-0025` 是该来源文件唯一的 Claim 覆盖；若多个 P0 禁令共享来源，删除其中一条未必产生 orphan。
- 变异 9 在基线已有 `152` 个 orphan 的情况下仍通过计数差分确认新增一个定向 orphan；不能只看 gate 已是 `BLOCKED`。
- 本轮未修改 `verify_gates.py`、原始 `naming-claims.yaml`、Logseq 或根目录文件。

## 可复现入口

- runner：`03_Evolution/03_Decisions/naming-consolidation/tests/mutations/run_mutations.py`
- 基线输出：`03_Evolution/03_Decisions/naming-consolidation/tests/mutations/baseline-result.json`
- 各变异副本与输出：`03_Evolution/03_Decisions/naming-consolidation/tests/mutations/01_hash_mismatch/` 至 `09_bundle_self_registration/`

```bash
python3 03_Evolution/03_Decisions/naming-consolidation/tests/mutations/run_mutations.py
```
