# R3 灾难恢复演练 — 命名材料整理（任务④）

<!-- InteropAtlas Document Metadata v0
Document Status: work-record
Document Updated At: 2026-09-16T17:59:48+08:00
Metadata Provenance: direct_record
Lifecycle Time Provenance: direct_record
Contribution Identity Provenance: commit_explicit
Latest Substantive Contribution:
  Initiator: Human Owner — 总管（编排）
  Executor: Agent — 执行子 Agent（命名材料整理 R3 演练）
  Reviewer: pending Owner review
-->

本文件记录「命名材料整理的 R3 灾难恢复演练」（任务④）的执行过程、结果与诚实边界。它是一次**git bundle 副本的恢复验证**，不是严格意义的独立失败域 R3 演练；全文不得被解读为「T14 已通过」。

## 0. 定义依据

R3 定义（`sleep-plan/consolidated-v1.md` §2，K2 / T14）：

- `R3 字节重建`：在原工作区完全不可用时，从独立副本恢复指定 refs / 对象 / 文件并逐字节 hash 相等。
- 边界红线：「只在当前源上重算 hash 不算 R3；同磁盘副本不自动算独立失败域」。
- `K2 R3 独立恢复`：关闭或删除原工作区后，仅凭声明副本恢复完整目标集并 hash `100%` 相等。
- `T14 R3 灾难恢复`：使原工作区不可用，只用独立副本恢复 refs/对象/文件并核 hash；任何依赖原目录或漏对象即 FAIL。

## 1. 外层仓库 R3 演练（git bundle 副本恢复验证）

### 1.1 前置状态

- 仓库根：`$(git rev-parse --show-toplevel)`
- 外层 remote：`origin = https://github.com/InteropAtlas/InteropAtlas`
- 当前分支：`feat/adaptive-naming-skill-v0.1`
- HEAD：`dde0eeeedc4a1d534fd5b66ba8f2e5001c3e3289`（「账本重建：statement_canonical+git provenance，变异检出9/9」）
- 演练对象：`03_Evolution/03_Decisions/naming-consolidation/` 下 5 个关键**已提交**文件。

### 1.2 执行步骤

1. 记录源工作区 5 个关键文件的 sha256（工作树内容，与 HEAD 一致，见 §1.4 对照表）。
2. 生成完整历史 bundle：
   ```bash
   git bundle create /tmp/r3-drill.otjdtQ/interopatlas-full.bundle --all
   ```
   产物大小 `5,178,717` 字节。
3. 校验 bundle：
   ```bash
   git bundle verify /tmp/r3-drill.otjdtQ/interopatlas-full.bundle
   ```
   结果：`The bundle records a complete history.`（sha1 hash 算法；包含 HEAD、`refs/remotes/origin/main`、`refs/tags/consolidation-v1` 等全部 refs）。
4. 在干净临时目录克隆 bundle（不依赖原工作区目录）：
   ```bash
   git clone /tmp/r3-drill.otjdtQ/interopatlas-full.bundle /tmp/r3-drill.otjdtQ/restored
   ```
   克隆后 HEAD = `dde0eeeedc4a1d534fd5b66ba8f2e5001c3e3289`（与源一致）。
5. 对 5 个关键文件逐字节计算 sha256 并与源对照。

### 1.3 结果

**成功（本样本）**：5 个关键已提交文件从 bundle 副本恢复后 sha256 与源全部一致。

### 1.4 sha256 对照表

| 文件（相对 `naming-consolidation/`） | 源 sha256 | bundle 恢复 sha256 | 一致 |
| --- | --- | --- | --- |
| `GOAL.md` | `4b8604f03c8fb217a63c5f31728cfcbbbec8a02e585dffdad187abf127573c67` | `4b8604f03c8fb217a63c5f31728cfcbbbec8a02e585dffdad187abf127573c67` | ✅ |
| `NAMING_STATUS.md` | `a1445c54cfca624efd5b0e9ab9d5c893a73d539f94fc5da0ca7102bd39fd4acc` | `a1445c54cfca624efd5b0e9ab9d5c893a73d539f94fc5da0ca7102bd39fd4acc` | ✅ |
| `naming-claims.yaml` | `3e79d739786a7d93a616e9e6c7bc0d83657e6d96cd2a687afbd9e2c5fe10c62b` | `3e79d739786a7d93a616e9e6c7bc0d83657e6d96cd2a687afbd9e2c5fe10c62b` | ✅ |
| `naming-claims-v2.yaml` | `dbb8512bb2f397c84f17a105af99ea75ef1e896370ffbe447a299cb95e718ec0` | `dbb8512bb2f397c84f17a105af99ea75ef1e896370ffbe447a299cb95e718ec0` | ✅ |
| `verify_gates.py` | `e3f16e8592dd9e50d31efcedfca636c36a16be22ab2725ace2c30a7d8d950ab6` | `e3f16e8592dd9e50d31efcedfca636c36a16be22ab2725ace2c30a7d8d950ab6` | ✅ |

## 2. 诚实边界声明（本演练「不算」的部分）

本次演练是**「git bundle 副本的恢复验证」**，不是严格意义的独立失败域 R3。以下边界必须如实记录，**不得据此宣称 T14 已通过**：

1. **同磁盘副本，非独立失败域**：bundle 与克隆均落在 `/tmp`，与源工作区同主机、同一文件系统/物理介质。按 K2/T14 红线「同磁盘副本不自动算独立失败域」，本演练不构成独立失败域证明。
2. **未真正使原工作区不可用**：演练全程未关闭、未删除、未隔离源工作区；源目录持续可用，克隆过程也未主动切断对源的任何依赖。T14 要求「使原工作区不可用」，本演练未做。
3. **未覆盖工作区未提交改动**：bundle 只包含已提交内容（HEAD `dde0eee`）。源工作区存在以下未提交改动，**不在本次恢复验证范围内**：
   - 已修改（10 个）：`tests/mutations/01_hash_mismatch/…/result.json` 至 `09_bundle_self_registration/…/result.json`（9 个变异 result.json）及 `tests/mutations/baseline-result.json`。
   - 未跟踪（2 个）：`tests/cold-start-recheck.md`、`naming-blackboard/`（嵌套仓库整体未跟踪）。
4. **仅抽样 5 个关键文件**：对照表覆盖 5 个指定关键文件，未对全仓库逐文件 hash 普查；这满足本次任务定义的最小验证集，但不是 K2 要求的「完整目标集」。
5. **未核 refs/对象可达性以外的完整恢复路径**：未验证从 bundle 恢复后能重跑 `verify_gates.py` 等下游校验器（本次只做字节级 hash 一致验证）。

## 3. naming-blackboard（GAP-01）声明

- 命令 `git -C naming-blackboard remote -v` 输出为空 → **无 remote，GAP-01 未关闭**。
- `naming-blackboard` 为嵌套 git 仓库（6 次提交，HEAD `5b8074394dbf34c4f25a793fcf2fc02f6a53d8c4`），且在外层仓库中**未跟踪**，未被外层 bundle 覆盖。
- 结论：**无法造独立副本，naming-blackboard 的 R3 演练未做**。按 `consolidated-v1.md` §1.5：GAP-01 未关闭时，黑板 lineage 必须标 `R3-unproven / source_availability_limited`，不得声称完整灾难恢复，不得低于 `archive`，不得支撑任何需要 R3 的 `erase`。

## 4. 结论

- 外层仓库：git bundle 副本恢复验证 **通过（本样本）**，5 个关键已提交文件 sha256 全部一致。
- 严格 R3 / T14：**未通过、未声称通过**（同磁盘、源未不可用、未覆盖未提交改动、未覆盖黑板）。
- 黑板：**诚实标「未做」**（无 remote，GAP-01 未关闭，无法造独立副本）。

临时产物位置（可清理，不属仓库交付物）：`/tmp/r3-drill.otjdtQ/`（`interopatlas-full.bundle` + `restored/`）。
