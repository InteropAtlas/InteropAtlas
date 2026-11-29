# 260916_Renderer_取证审计

## 结论

- `verify_gates.py` 已可执行，并能从冻结 Git blob、当前账本字节与外部 `git ls-files` 枚举生成确定性投影和 hash。
- 两次独立执行均返回 `BLOCKED`（退出码 `2`），三项 hash 完全一致；没有把缺失证明误报为 PASS。
- 当前只完成只读 renderer + 取证门夹具；v8 完整 T06 可再导出性仍未证明。

## 执行证据

### 命令

```bash
python3 03_Evolution/03_Decisions/naming-consolidation/verify_gates.py
```

### 稳定输出

- `ledger_sha256`: `3e79d739786a7d93a616e9e6c7bc0d83657e6d96cd2a687afbd9e2c5fe10c62b`
- `canonical_projection_hash`: `ae8d97ee645a3d68ab951e7fcb5ea66875ccee3e3d8f02708fce3a9cf6e919b0`
- `epoch_projection_hash`: `2c173b163c3bd7f41fe2cd9dfbbd58eccffe1276327adf1c4c7ec88ccc421a49`

两次执行的三项 hash 相同；25 条 Claim 中 15 条 `fact` 可由精确 anchor 生成 `ASSERT_ALL` AST，10 条 `conditional` 因缺合同化 premise/conclusion record 返回 `BLOCKED_FACT_EXTRACTION`。

## 门禁结果

### PASS

- `dangling_anchor`: 25 条来源均可在冻结快照解析，行锚未越界。
- `hash_mismatch`: 25 条 anchor hash 均与冻结快照一致。
- `asymmetric_conflict`、`evidence_masquerade`: 未发现非对称冲突或现有规则定义下的证据冒充。

### BLOCKED

- `provenance`、`derived_closure`: 25 条均缺 `observation_provenance`，无法证明 job/event 身份或正向 `consolidation_derived` 闭包。
- `elicitation`、`display_evidence`: 25 条均缺 intake；`displayed_set_hash` 或独立 `no_display_receipt` 二选一未证明。
- `structure`、`epoch_projection`: Schema 仍为 `0.2`，且 principal、registry、closure、cost contract 等 v8 必填证据未建立。

### 外部枚举阻塞

- `orphan_file`: 通过实际 `git ls-files` 枚举发现 152 个成员只被 bundle 自登记，未被 Claim 或逐文件证据覆盖。
- `unclassified_domain`: `NAMING_INDEX.md` 与 `NAMING_RECOVERY.md` 缺可识别 `Document Role`，非空即不得判绿。
- 以上结果只记录现状，不修改受保护文件，也不替 Owner/Governance 完成分类。

## Renderer 边界

- 已实现：冻结 source blob、精确 anchor 抽取、规范 JSON 序列化、ledger/canonical/epoch hash、逐门 PASS/BLOCKED/FAIL。
- 已阻止：从 `statement`/自然语言反推 canonical、用 path/actor/revision 猜 job/event、用 `displayed_set_hash: null` 证明未展示、用 bundle 自登记平账。
- 未实现：Schema 0.3 迁移、job/event/intake/presentation registry、正向 provenance DAG、条件事实抽取、签名 principal 校验与完整 T06/T07 runner。
