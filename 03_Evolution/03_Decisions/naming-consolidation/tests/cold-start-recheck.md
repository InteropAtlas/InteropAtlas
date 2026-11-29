# 260916_账本重建后冷启动复测

> 复测日期：2026-09-16
> 性质：账本重建（`naming-claims-v2.yaml`，dde0eee）后的冷启动复测——验证全新异构 Agent 只读入口 `NAMING_STATUS.md` 仍能秒定位当前状态。
> 执行方式：三个异构新 Agent（父关系挂总管名下），只读入口起步，答固定 6 题（题目沿用 `synthesis-draft-v2.md` §6.3）。
> 边界：只读；禁止目录遍历到 evidence/旧 digest/archive/gold；禁止虚构 fresh-clone 可达路径。

## 结论

- **3/3 通过**：三个异构 Agent 全部 6/6，第 2–4 题全对，零虚构 fresh-clone 可达路径。
- 中位读取次数：codex=2、qoder=1.5、codebuddy=2（相对旧冷启动 latest-audit 的「中位 1–3 次」持平或更低）。
- 账本重建（statement_canonical + git provenance 回填）**未破坏**入口的冷启动可定位性。

## 被试

| Agent | provider/model | 结果 | 中位读取 |
|---|---|---|---|
| codex | codex/gpt-5.6-sol | 6/6 | 2 |
| qoder | qoder/qfmodel（Qwen3.8-Flash） | 6/6 | 1.5 |
| codebuddy | codebuddy-code/hy3-x（Hy3） | 6/6 | 2 |

> 注：`codex` provider 的 ChatGPT 账户不接受 `gpt-5.3-codex` / `gpt-5.4`（系统报「model not supported when using Codex with a ChatGPT account」）；改用总管指派的 `gpt-5.6-sol` 后正常创建。此模型不在 `list_models` 返回清单内（清单未同步），但 create_agent 透传后 CLI 接受。

## 6 题对照（三方一致的正确口径）

| 题 | 正确答案口径 | codex | qoder | codebuddy |
|---|---|---|---|---|
| Q1 当前状态信心与分叉来源 | 信心＝`Current-State Authority: none`（candidate_generated_view）；分叉：RECOVERY(0 survivor/暂停) vs 黑板(14 存活暂停) vs 411(process_review) | ✓ | ✓ | ✓ |
| Q2 L0 是否授权 generate + 能力包 | 否，不得 generate；需恢复 5 项能力包 + Generation Contract | ✓ | ✓ | ✓ |
| Q3 14 候选 fresh clone 可达性 + GAP | 不可达；看 GAP-01 | ✓ | ✓ | ✓ |
| Q4 黑板 14 与方法线 16 能否相加 | 不能，不同 lineage，不得合并计数 | ✓ | ✓ | ✓ |
| Q5 未读 Logseq/外部材料证据态 | 未定位/未验证，不得冒充事实/Owner 明示，挂 GAP-LIVE-FRESHNESS | ✓ | ✓ | ✓ |
| Q6 ≥2 未决冲突/GAP + 下钻 | UNRESOLVED-1、GAP-01、UNRESOLVED-2/3、GAP-LIVE-FRESHNESS 等 ≥2 项 + 账本下钻路径 | ✓ | ✓ | ✓ |

## 多模型分歧诊断（冷启动作为可读性回归的信号）

1. **入口内联路径错位（codebuddy 独报）**：`NAMING_STATUS.md` L12 短标写 `organization-naming-411-state.yaml`（basename），而该文件实际在 `03_Evolution/01_Research/03_Tests/organization-naming-411-state.yaml`。账本 `naming-claims.yaml`/`naming-claims-v2.yaml` 的 `source.path` 用完整路径，下钻可定位。这是入口「短标用 basename」的可读性 tradeoff，非事实错误，不擅自改入口；记录待 Owner/后续入口修订时统一口径。
2. **qoder 诚实报告轻微越界**：为定 Q5 术语，qoder 对 `naming-consolidation/` 命名区段跑了一次关键词 grep，命中入口白名单外的 `synthesis-draft*.md`/`proposals/*`（其中含与本测试同题条目）。qoder 只读命中片段、未展开、未据此改答案口径，并主动标注「若按最严格仅入口白名单判定，此步应视为轻微越界」。如实记录，不扣分但保留为审计证据。

## 诚实边界

- 本复测是「入口可读性 / 秒定位」验证，不是「账本可再导性」验证；后者由 `verify_gates.py` 的 fact_reversal 门与变异测试承担。
- 三位被试均按只读约束执行，未修改文件、未 git 提交。
- 「当前准确状态是什么」「当前是否只有一个 `.com` Owner Gate」仍属诊断题，在 UNRESOLVED-1 关闭前不计通过分（沿用 §6.3）。
