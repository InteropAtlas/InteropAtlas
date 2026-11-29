# 命名材料归档清单

> Document Role: generated_archive_view | Source: `naming-claims.yaml#bundles`
>
> 成员由 `verify.py` 使用 `git ls-files` 现场枚举。

| Bundle | Repository | `path_prefix` | 分类 | 状态 |
| --- | --- | --- | --- | --- |
| `BND-0001` | outer | `NAMING_` | current_state | migration_source |
| `BND-0002` | outer | `03_Evolution/03_Decisions/naming-consolidation/` | history | decision_bundle |
| `BND-0003` | outer | `02_Runtime/02_Tools/adaptive_naming/` | method | active_method_bundle |
| `BND-0004` | outer | `03_Evolution/01_Research/03_Tests/organization-naming-411-` | evidence | test_evidence_bundle |
| `BND-0005` | naming-blackboard | `.` | evidence | external_runtime_bundle |

## 边界

- bundle 是低价值内容单元的覆盖收据，不是忽略成员的白名单。
- 每个枚举成员必须落入至少一个 claim 或 bundle；合并展示不免除覆盖义务。
- `BND-0005` revision 为 `5b8074394dbf34c4f25a793fcf2fc02f6a53d8c4`，外层 clone 不携带其内容。
