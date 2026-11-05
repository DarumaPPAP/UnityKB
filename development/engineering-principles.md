---
title: "Unity開発の設計原則（UnityAgent移植案）"
type: standard
status: draft
source_checked: 2026-11-05
sources:
  - https://github.com/DarumaPPAP/UnityAgent/blob/eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd/docs/standards/ENGINEERING_DESIGN_PRINCIPLES.md
  - https://github.com/DarumaPPAP/UnityAgent/blob/eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd/src/unityagent/policy/user/user-policy.yaml
---

# Unity開発の設計原則（移植案）

> UnityAgentの規約から独立した、UnityKB側の**採用レビュー待ち**の要約。元規約を自動同期しない。移植元は[Provenance](../meta/provenance/unityagent-policy-import.md)。

## 判断順

要求と既存Owner → 最小Requirement Surface → KISS → YAGNI → Cohesion/SRP → 実在する重複に限るDRY → 必要なSOLID原則 → Type/File構造 → 命名。

KISSは最少ファイル数や全部1Classを意味しない。独立したOwner、Lifetime、Execution Boundaryが実在する場合は責務を分離できる。

## 採用候補ルール

- Unityの既存Lifecycle・Callback・APIで直接解決できないか先に調べる。不要なManager、Service、Factory、Cache、Watcher、抽象レイヤーを追加しない。
- 新しいTypeの前に、既存Ownerで解決できるか、状態の所有者・寿命、変更理由を確認する。既存Unity Objectに正本があるなら状態を無根拠に二重化しない。
- 既存API、Serialized Field、Prefab参照、Save Dataを命名改善や書式変更だけのために壊さない。
- `struct`、`static`、`readonly struct`は一律禁止ではないが、Jobs/Burst/ECSの契約や値型が有効な場面など実利を確認する。可変static状態は所有・Reset・Domain Reloadを検討する。
- DRYは似た構文ではなく、同じ知識・同じ変更理由が実際に重複しているかを基準とする。
- Type名は設計結果。Contextで必要十分な名前にし、命名短縮のためだけに別Typeを作らない。

## 境界

UnityKBは**学習した技術知識の正本**であり、UnityAgentのTask Graph/Provider/Runtimeの命令は取り込まない。個別プロジェクト固有の規約やユーザーの新しい明示指示がある場合は、それらとの衝突をレビューする。
