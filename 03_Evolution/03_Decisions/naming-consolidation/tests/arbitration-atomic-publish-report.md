# 跨轮仲裁 / 原子发布 实现与验证报告

- **任务**：命名材料整理待办③ — 跨轮仲裁 / 原子发布实现（执行者，严格按已收敛设计合同）
- **权威规格**：`03_Evolution/03_Decisions/naming-consolidation/sleep-plan/consolidated-v8.md`
  - §2.2 原子发布（K3 / T20，约 211–236 行）
  - §4 跨轮账本版本仲裁（K10 / T19，约 635–675 行）
  - §9.1 Owner / Governance 授权项（诚实边界）
- **对应变异**：M13（发布 ledger 后、view 前中止 → T20）、M15（同一 Claim 提交相反新版本 → T19）
- **产物目录**：`03_Evolution/03_Decisions/naming-consolidation/arbitration/`
- **结果 JSON**：`arbitration/results/arbitration-result.json`、`arbitration/results/atomic-publish-result.json`

---

## 0. 诚实边界（先声明）

本套 harness 是**协议级 / 单机级演示**，不是生产系统：

- **成立的部分**（RUNNABLE）：在同一文件系统内，CAS 比较与 `os.replace` 原子目录 rename 成立；故障注入与混合 epoch 检测可按合同复现。
- **未实现、如实标注的部分**（§9.1 Owner/Governance 授权项，**授权未决**）：
  - 「生成单一发布 commit」——`atomic_publish.py` 仅实现同文件系统原子 rename，未实现 git commit 路径；标注 `NOT_RUNNABLE`。
  - 「外部失败域 hash 托管」——账本 hash 的独立失败域托管介质属 Owner 决策（§9.1.2），未实现；标注 `NOT_RUNNABLE`。
- 本报告**不宣称**生产级原子发布已落地；凡 §9.1 未授权项均标 `NOT_RUNNABLE / 授权未决`。不编造、不提前停。

---

## 1. 3a 跨轮仲裁（`arbitration/arbitration.py`，§4 / K10 / T19 / M15）

### 1.1 实现要点

- **`claim_version` 结构**（§4.1）：`claim_version_id = sha256(claim_id + canonical_projection + statement_nl.text_sha256 + proposal_id)`；含 `parent_version_id`、`base_ledger_hash`、`proposed_by_epoch`、`status ∈ {candidate, active, disputed, superseded, rejected}`。
- **双版本规则**（§4.1）：
  1. 每个 `claim_id` 仲裁期间最多一个 `active` + 一个 `candidate`；旧 `active` 继续服务读取。
  2. candidate 不得覆盖 active；CAS 通过后才 `candidate→active`、旧版标 `superseded`。
  3. 不兼容（statement_canonical / nl 双向蕴含、assertion / authority / layer / conflict / 授权含义冲突）→ 二者 `disputed`，保留双版本供 Reviewer/Owner，不自动选“较新者”。
  4. 历史版本永久保留在 append-only registry 中。
- **CAS 锚点模型**：候选携带的 `base_ledger_hash` 引用**独立的事实账本（FactLedger）**，提交候选只追加 registry、不改变事实账本 hash；只有仲裁决议（promote / dispute）才推进事实账本。这样「基于同一旧账本的两个 epoch」中首个成功、其余必须基于新账本重新仲裁（§4.2）可被真实触发而非硬编码。
- **并发 epoch**（§4.2）：同一旧账本上已存在 candidate 时，第二个提交 `REJECTED_REBASE_REQUIRED`，必须基于新账本重新提交。

### 1.2 运行证据

```
=== 3a CROSS-ROUND ARBITRATION (consolidated-v8 §4 / K10 / T19 / M15) ===

[Scenario A] Opposite statements (K10 / M15)
  E1 submit           : CANDIDATE_ACCEPTED
  E2 concurrent submit: REJECTED_REBASE_REQUIRED   <-- 必须重新基于新账本
  E1 arbitrate        : DISPUTED                    <-- 不覆盖，不双 active
  E2 rebase submit    : CANDIDATE_ACCEPTED
  E2 rebase on new lid: True
  E2 rebase arbitrate : PENDING_REVIEW_NO_ACTIVE
  active count        : 0    (must be <=1, never 2)
  disputed count      : 3    (>=2 recorded)
  V1 final status     : disputed   (retained, never overwritten)
    assert no_two_active          : PASS
    assert v1_not_overwritten     : PASS
    assert disputed_recorded      : PASS
    assert concurrent_rejected    : PASS
    assert rebased_on_new_ledger  : PASS

[Scenario B] Compatible reword -> CAS promotion
  submit / arbitrate  : CANDIDATE_ACCEPTED / PROMOTED
  active is W2        : True
  W1 status           : superseded
    assert promoted          : PASS
    assert old_superseded    : PASS
    assert single_active     : PASS

[Scenario C] Stale base_ledger_hash -> CAS must fail
  submit              : CANDIDATE_ACCEPTED
  candidate base      : 9674e2e4dd
  ledger after diverge: 2a174eeee1
  arbitrate           : CAS_FAILED
    assert cas_failed          : PASS
    assert no_silent_overwrite : PASS

OVERALL: ALL ASSERTIONS PASS
```

### 1.3 K10 / T19 可证伪门判定

| K10 失败条件 | 本实现结果 |
| --- | --- |
| 最后写入者静默覆盖 active | 否 —— V1 始终保留（status=disputed），从未被覆盖 |
| 同时出现两个 active | 否 —— `active_count == 0`，从未达到 2 |
| 未记录 disputed | 否 —— V1、V2、V3 均进入 disputed，且 M15 的并发提交显式 `REJECTED_REBASE_REQUIRED` |

**结论**：K10 / T19 通过（协议级演示）。M15 相反候选 → `disputed`、不覆盖、不双 active，证据完整。

### 1.4 诚实未决项（§9.1）

- 自动晋升仅覆盖「canonical/assertion/authority/layer 不变 + nl 通过 T07 双向蕴含 + 仅增加 support/修复锚点/更新 freshness」分支（Scenario B 即此路径）。任何语义变化、P0 变化、冲突关闭、权限/禁令变化、Canonical promotion 必须进入独立 Reviewer / Owner Governance Gate —— 本 harness **未实现 Reviewer/Gate 调用**，相关判定路径标 `待 Reviewer/Owner 授权`，未宣称已落地。
- 「外部失败域 hash 托管」「单一发布 commit」不在本 harness 范围（见 §0、§3.4）。

---

## 2. 3b 原子发布（`arbitration/atomic_publish.py`，§2.2 / K3 / T20 / M13）

### 2.1 实现要点

- **staging 事务目录**（§2.2）：`staging/{sleep_epoch}/` 下含 `manifest / unit_registry / fact_records / ledger_candidate / receipts / views / audit_report`，各产物均带 `sleep_epoch / snapshot_id / ledger_hash` 三元组。
- **全或无发布**：仅当①全部硬门产物齐备 且 ②`base_ledger_hash` 仍等于当前活动账本 hash（CAS），才一次性：`os.replace` 原子目录 rename（同一文件系统）→ 更新唯一 `active_epoch` 指针 → 发布后复读全部产物验证三元组一致。任一失败保持旧 `active_epoch` 不变，不逐文件覆盖活动产物。
- **故障注入**（M13 / K3）：在 `ledger_candidate` 写入后、`views/audit_report` 写入前抛 `FaultInjection`，staging 目录保持不完整且**绝不 rename**；活动指针仍指向旧 epoch。
- **混合 epoch 检测器**：读者路径 `read_active_epoch()` 复读活动 epoch 全部产物，三元组不一致即抛 `MixedEpochError`。另设 S4 负向自测：人为构造混合 epoch，证明检测器确实会触发（使 PASS 非空洞）。

### 2.2 运行证据

```
=== 3b ATOMIC PUBLISH (consolidated-v8 §2.2 / K3 / T20 / M13) ===

[S1 normal publish]
  publish_outcome            : PUBLISHED
  consistent                 : True
  reader_active_epoch        : EPOCH-NEW
  reader_sleep_epoch         : EPOCH-NEW
  reader_ledger_hash         : a529f828f6ce680dafc6ee2054ea6426d325b3960bdc7aa2fbb423456264f6b6
    assert published                  : PASS
    assert post_publish_consistent    : PASS
    assert active_switched_to_new     : PASS
    assert reader_sees_complete_epoch : PASS

[S2 stale CAS]
  publish_outcome            : CAS_FAIL
  active_epoch_unchanged     : True
  reader_active_epoch        : EPOCH-NEW
    assert cas_failed                 : PASS
    assert old_epoch_preserved        : PASS

[S3 fault injection M13]
  crashed_after_ledger       : True
  fault_dir_published        : False
  fault_staging_partial      : True
  reader_active_epoch        : EPOCH-NEW
  reader_status              : complete
    assert crash_simulated            : PASS
    assert no_mixed_epoch_observable  : PASS
    assert reader_sees_old_complete_epoch : PASS
    assert fault_not_published        : PASS
    assert fault_staging_incomplete   : PASS

[S4 detector self-test]
  detector_fired_on_mixed    : True
    assert detector_meaningful        : PASS

[Honesty boundary — §9.1]
  atomic_rename_in_filesystem          : RUNNABLE
  single_publish_commit                : NOT_RUNNABLE (§9.1 Owner/Governance 授权未决)
  external_failure_domain_hash_hosting : NOT_RUNNABLE (§9.1 授权未决)
  scope                               : protocol/single-filesystem demo

OVERALL: ALL ASSERTIONS PASS
```

### 2.3 K3 / T20 可证伪门判定（故障注入结论）

| K3 失败条件 | 本实现结果 |
| --- | --- |
| 在 ledger/registry/view 写入之间中止，读者观察到混合 epoch | 否 —— 中止后读者只看到完整旧 epoch `EPOCH-NEW`（`reader_status=complete`），故障 staging 目录未发布、且不完整 |
| 观察到混合 epoch 即 FAIL | 触发路径被 S4 负向自测证明可检测；本故障注入场景实际未产生混合 epoch |

**结论**：K3 / T20 通过（协议级演示）。M13 故障注入下，读者只能看到完整旧 epoch 或完整新 epoch，无混合 epoch。

### 2.4 诚实未决项（§9.1）

- 「生成单一发布 commit」：本实现仅做同文件系统 `os.replace` 原子 rename，未实现 git commit 路径 → `NOT_RUNNABLE`。
- 「外部失败域 hash 托管」：账本 hash 的独立失败域托管介质由 Owner 选定（§9.1.2）→ `NOT_RUNNABLE / 授权未决`。
- 以上两项为 Owner/Governance 授权项，实现前不得标 PASS；本报告明确其未落地。

---

## 3. 文件清单（仅新增）

```
03_Evolution/03_Decisions/naming-consolidation/arbitration/
  common.py                       # 确定性哈希与 claim_version_id 公式
  fixtures.py                     # M15 / 晋升 / 陈旧 CAS 夹具（合成、领域中立）
  arbitration.py                  # 3a 跨轮仲裁 harness
  atomic_publish.py               # 3b 原子发布 harness
  results/
    arbitration-result.json       # 3a 运行结果（含 event_log）
    atomic-publish-result.json    # 3b 运行结果（含 honesty 块）

03_Evolution/03_Decisions/naming-consolidation/tests/
  arbitration-atomic-publish-report.md   # 本报告（已从仓库根 tests/ 移至本路径）
```

未改动：`naming-claims-v2.yaml`、`verify_gates.py`、`consolidated-v8.md`、Logseq、根目录、`naming-blackboard/`。**未执行 git commit。**

---

## 4. 复现命令

```bash
cd <repo root>   # = $(git rev-parse --show-toplevel)

# 3a 跨轮仲裁（§4 / K10 / T19 / M15）
python3 03_Evolution/03_Decisions/naming-consolidation/arbitration/arbitration.py

# 3b 原子发布（§2.2 / K3 / T20 / M13）
python3 03_Evolution/03_Decisions/naming-consolidation/arbitration/atomic_publish.py
```

- 依赖：仅 Python 3 标准库（`hashlib / json / os / shutil / sys / tempfile`），无需安装第三方包。
- 结果同时落盘到 `arbitration/results/*.json`，可机读复核。
- 运行环境：`python3 --version` → Python 3.9.6（macOS），单机同文件系统。

---

## 5. 总体结论

- **3a 跨轮仲裁**：CAS + 双版本 + disputed 路径全部 PASS；M15 相反候选不覆盖、不双 active、已记录 disputed；并发 epoch 显式 `REJECTED_REBASE_REQUIRED` 后基于新账本重新仲裁。K10 / T19 通过（协议级演示）。
- **3b 原子发布**：staging 事务 + 原子 rename + 活动指针切换 + 发布后三元组复读一致性全部 PASS；M13 故障注入下读者仅见完整旧/新 epoch，无混合；S4 证明混合检测器非空洞。K3 / T20 通过（协议级演示）。
- **诚实未决**：「单一发布 commit」「外部失败域 hash 托管」属 §9.1 授权项，未实现、标 `NOT_RUNNABLE / 授权未决`；Reviewer/Gate 自动晋升分支外的语义变更路径未宣称落地。本实现是协议/单机演示，不冒充生产级原子发布。

---

## 6. 交叉审核整改（三处必须修/披露）

总管指派整改，针对 §2.2 指针非原子、M13 注入点盲区、以及诚实边界披露降级。三处均已在 `arbitration/` 脚本落实并重跑（结果回写 `results/*.json`）。

### 6.1 整改一：指针写改为原子、取消历史删除（§2.2 违反修复）

- **问题**：原 `publish` 是「`os.replace(staging→dest)` → `open(pointer,'w')` 截断写」两步；指针写途中崩溃会把活动 epoch 指针清空，读者丢失活动 epoch。且 `if exists(dest): shutil.rmtree(dest)` 在重发同名 epoch 时直接删除历史，违反 §4.1 规则 4（历史永久保留、不得删除）。
- **修复**（`atomic_publish.py`）：
  1. 新增 `_archive_existing()`：重发同名 epoch 时把旧 `published/{epoch}` 移到 `published/_history/{epoch}__{i}`，**绝不 `rmtree` 活动产物**。
  2. 指针写入改为「临时文件 + `os.replace(pointer.tmp, pointer)`」：崩溃发生在此窗口只会留下未改名的 `.tmp`，旧指针原样保留 → **不丢活动 epoch**。
- **新证据 S5（指针窗口崩溃）**：rename 完成后、指针更新前注入 `FaultInjection`：

  ```
  [S5 pointer-window crash]
    crashed_in_pointer_window  : True
    new_epoch_dir_on_disk      : True     <-- 新 epoch 已在磁盘，但未被指向
    reader_active_epoch        : EPOCH-NEW
    reader_status              : complete  <-- 读者仍看到完整旧 epoch，无丢失/无混合
      assert old_epoch_preserved_no_loss : PASS
      assert reader_sees_complete_epoch  : PASS
      assert new_dir_not_active          : PASS
  ```

### 6.2 整改二：补两处负向/二次注入 + 缺失文件显式报 INCOMPLETE/MIXED

- **问题**：原 M13 注入点恰在 rename 之前（ledger 写后、view 写前），是该模型唯一天然安全点；缺「指针写窗口」与「缺文件型混合」两类盲区。且 `_read_products` 对缺失文件静默跳过，可能掩盖不完整 epoch。
- **修复**（`atomic_publish.py`）：
  1. `_verify_epoch()` 先检查全部 7 类产物存在；缺失即抛 `MixedEpochError("INCOMPLETE epoch ...: missing products [...]")`，不再静默跳过。
  2. 新增 S5（指针窗口崩溃，见 6.1）与 S6（缺文件型混合）。
- **新证据 S6（缺失文件检测，证明检测器非空洞）**：正常发布 `EPOCH-MISSING` 后删除其 `views` 文件：

  ```
  [S6 missing-file detection]
    publish_outcome            : PUBLISHED
    verify_raised_incomplete   : True
    incomplete_message         : INCOMPLETE epoch EPOCH-MISSING: missing products ['views']
    reader_refused_incomplete  : True
      assert missing_file_reported_incomplete : PASS
      assert detector_non_empty         : PASS   <-- 检测器确实触发，非空洞
      assert reader_refuses_incomplete  : PASS
  ```

### 6.3 整改三：诚实边界降级披露（写进本报告）

**(a) 零集成独立状态模型。** 本 harness 是自包含的独立状态模型，夹具为纯合成件（`Claim` 用 `CLAIM-M15`/`CLAIM-PROMOTE` 等占位 id，无 `NMC-xxxx`、无 `naming-claims-v2.yaml` 引用）。因此「K10 / T19 通过」应读作**「在模型内通过、未对接 v2 账本」**——它验证了仲裁/CAS/disputed 的**协议逻辑**，不等于在真实 v2 账本上跑通。如需对接，需把 `FactLedger` 换成真实 v2 读取（`verify_gates.py` 式的冻结快照），属后续集成，未实现。

**(b) T07 双向蕴含用 `semantic_key` 等值当代理。** §4.1 兼容判定中的「statement_canonical / nl 双向蕴含」在本 harness 中以 `semantic_key` 字符串相等作代理（相等即视为双向蕴含成立）。但本项目真实的 T07 双向蕴含 reviewer 当前为 `BLOCKED`（见 consolidated-v8 §9.2 / verify_gates 中 `BLOCKED_STATEMENT_NL_SEMANTIC_REVIEW`），因此本 harness 的「兼容晋升」判据是**代理实现，非真实 T07 见证**。不得据此宣称 T07 已落地。

**(c) dispute 复位路径缺失（active 一旦 disputed 永无 active）。** 现状：当某 `claim_id` 的全部版本进入 `disputed`（如 M15 场景 V1/V2/V3 全 disputed），`active_of()` 返回 `None`，读取只能落到 `no_active / pending_review`——且当前**没有任何代码路径把 disputed 复位为 active**，即该 claim 永久不可服务。这违反 §4.1 规则 4 隐含的「disputed 须有复位出口」。

明确的复位语义（已实现为 `arbitration.py` 中 `reset_disputed_claim()`，**标 NOT IMPLEMENTED / 未实现**，调用即抛 `NotImplementedError`）：

1. disputed 期间 reads 回退到 `no_active / pending_review`，**绝不**自动选「较新者」；
2. 复位必须持显式 Reviewer 或 Owner 决策记录（`reviewer_witness` / 签名 principal），**不是**重放落败候选；
3. 被选版本标 `active`，另一 disputed 版本移入 `superseded`（历史保留、不删）；
4. 复位后的晋升仍重跑完整 §4.2 CAS + 兼容链；任何语义变化重新进入 Reviewer 门（高影响 → Owner/Governance Gate，§9.1）。
5. 该门属 §9.1 Owner/Governance 授权项，本协议级演示不实现，故当前 M15 场景的 disputed 状态**不会被自动复位**——如实标注，不假装闭合。

### 6.4 整改后复跑结论

- 3a / 3b 全部断言仍 `ALL ASSERTIONS PASS`（EXIT=0），结果回写 `results/arbitration-result.json` 与 `results/atomic-publish-result.json`。
- 新增 S5（指针窗口安全）、S6（缺失文件 INCOMPLETE 检测，检测器非空洞）均 PASS。
- 未改动 `consolidated-v8.md`、未碰 Logseq、未改根目录、未 git commit。

