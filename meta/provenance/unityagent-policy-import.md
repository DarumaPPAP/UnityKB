---
title: "UnityAgent開発規約のローカル移植記録"
type: reference
status: reviewed
source_checked: "2026-11-05"
---

# UnityAgent → UnityKB ローカル規約移植

移植元は `DarumaPPAP/UnityAgent` の `docs/standards/`、参照Branchは `main`、固定Commit SHAは `eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd`（2026-11-05）。**24件のMarkdown原文をUnityKB内へ実ファイルとして配置**した。原文の主張は省略せず、ファイル名・フォルダ名および文中の既存規約パスをUnityKB形式へ変換した。各ノートの`sources`が出典の固定Commitを示す。

※UnityAgentの`docs/standards/`自体の移植であり、`AGENTS.md`やRuntime/Policy/Skillの実装全体を持ち込むものではない。元の`ShaderPerformance/`は`development/shader-performance/`へ変更。

| 移植元パス | 元Blob SHA | ローカル実体 |
| --- | --- | --- |
| `docs/standards/ARCHITECTURE_DECISION_POLICY.md` | `18f8299d37f1123ed6671fda04c043d7a6be20d9` | [architecture-decision-policy.md](../../development/architecture-decision-policy.md) |
| `docs/standards/ARCHITECTURE_STANDARDS.md` | `f7a83b02565d5bfa041ff51f596af2b90dee9681` | [architecture-standards.md](../../development/architecture-standards.md) |
| `docs/standards/BEAUTIFUL_DEFINITION_INTEGRATION.md` | `d0dbcb10497cbe30fe6e90274c6df1f1d995b5a9` | [beautiful-definition-integration.md](../../development/beautiful-definition-integration.md) |
| `docs/standards/CODE_FORMATTING_STANDARDS.md` | `33a45e505a3b1ba4393c8303523f4b794c7165b4` | [code-formatting-standards.md](../../development/code-formatting-standards.md) |
| `docs/standards/CODING_STANDARDS.md` | `d74f1936ebc332a1b5096c687e7edd2974faec0f` | [coding-standards.md](../../development/coding-standards.md) |
| `docs/standards/COMMENT_REVIEW_CHECKLIST.md` | `e7a97ddab28e42126ee3a980c6679f3bbddd00d2` | [comment-review-checklist.md](../../development/comment-review-checklist.md) |
| `docs/standards/CONTEXT_ENGINEERING.md` | `7914df95012613a6e02f242ba916d0745b27c7a5` | [context-engineering.md](../../development/context-engineering.md) |
| `docs/standards/CSHARP_ANTIPATTERN_POLICY.md` | `c74ba5490f31d805ae4e4516a4c7e422e22f5141` | [csharp-antipattern-policy.md](../../development/csharp-antipattern-policy.md) |
| `docs/standards/CSHARP_ANTIPATTERN_RULES.md` | `985c1a365998ab4937ab2ab5ea1bae687cb6b5f0` | [csharp-antipattern-rules.md](../../development/csharp-antipattern-rules.md) |
| `docs/standards/ENGINEERING_DESIGN_PRINCIPLES.md` | `8c882289e647d7f5510c48099eed022838322484` | [engineering-design-principles.md](../../development/engineering-design-principles.md) |
| `docs/standards/JAPANESE_CODE_COMMENT_STANDARDS.md` | `bed3666431c57bdeee84c686e81fd3f637746241` | [japanese-code-comment-standards.md](../../development/japanese-code-comment-standards.md) |
| `docs/standards/RENDERING_STANDARDS.md` | `524849793a103a39db20fb9cc71f96b8c341c387` | [rendering-standards.md](../../development/rendering-standards.md) |
| `docs/standards/REVIEW_CHECKLIST.md` | `40f9c45ccd853fb3d4a46e99679e757a40136649` | [review-checklist.md](../../development/review-checklist.md) |
| `docs/standards/SHADER_PERFORMANCE_STANDARDS.md` | `7e3e9ea476ba4e288fdb8aa609fc69b18d34d5c8` | [shader-performance-standards.md](../../development/shader-performance-standards.md) |
| `docs/standards/TYPE_NAMING_STANDARDS.md` | `022e841962c2e24b33973cfdf7c79d7e461e3509` | [type-naming-standards.md](../../development/type-naming-standards.md) |
| `docs/standards/UNITY_SKILL_AUTHORING_STANDARD.md` | `38835afa27a77093dcf4fcfb3c1707f2a5efd4c2` | [unity-skill-authoring-standard.md](../../development/unity-skill-authoring-standard.md) |
| `docs/standards/ShaderPerformance/ARCHITECTURE_MATRIX.md` | `43dfd74f9dd0d7d8dca96bb1647090015e0191c4` | [architecture-matrix.md](../../development/shader-performance/architecture-matrix.md) |
| `docs/standards/ShaderPerformance/BRANCHING_POLICY.md` | `fedcf15b0df11e9baf5328b9f3c79facef0a8b71` | [branching-policy.md](../../development/shader-performance/branching-policy.md) |
| `docs/standards/ShaderPerformance/REFACTOR_POLICY.md` | `0d4ad27b4b8ccc27c24efef398bf901c1720cc4c` | [refactor-policy.md](../../development/shader-performance/refactor-policy.md) |
| `docs/standards/ShaderPerformance/RULE_CATALOG.md` | `6906a4aa5787b40fc7054aa8d9d9f2b5cfbf1c14` | [rule-catalog.md](../../development/shader-performance/rule-catalog.md) |
| `docs/standards/ShaderPerformance/SEVERITY_MODEL.md` | `16b170325022fc54dd85bcc4b967a263d9d52d89` | [severity-model.md](../../development/shader-performance/severity-model.md) |
| `docs/standards/ShaderPerformance/SHADER_REVIEW_GATE.md` | `0afd69a1ef201fa0c012d7519220d18fd12acb33` | [shader-review-gate.md](../../development/shader-performance/shader-review-gate.md) |
| `docs/standards/ShaderPerformance/UNITY_URP_POLICY.md` | `0c2958099fa60adcb1ca745e5748633e29aaba71` | [unity-urp-policy.md](../../development/shader-performance/unity-urp-policy.md) |
| `docs/standards/ShaderPerformance/VARIANT_POLICY.md` | `979be3c801a068e4f2ef7865ae18f7e9f8bb4ced` | [variant-policy.md](../../development/shader-performance/variant-policy.md) |

## 採用と除外の境界

- C#・Architecture・Rendering等の規約は**採用候補**（`status: draft`）。この配置だけでUnityKBの強制規約として確定しない。
- `context-engineering.md`、`unity-skill-authoring-standard.md`、`beautiful-definition-integration.md`はAgent固有のため**参照専用**（`type: reference`）。
- UnityAgentのTask Graph/Approval/Provider/Runtime/Persistence、Git運用契約をUnityKBへ移植していない。
- 旧4件の要約ノートは冗長化を避けて削除し、ローカル正本へのリンクへ置換。
- 元のGitHubリンクは出典・差分比較のために保持するが、日常の編集・AIによる閲覧対象はUnityKBローカルファイル。**自動同期・上書きは禁止**。

[開発規約索引](../../development/README.md) / [関連ADR](../decisions/0004-local-standards.md)
