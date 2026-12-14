---
title: "Unity Review Checklist"
type: standard
status: draft
source_checked: "2026-11-05"
sources:
  - "https://github.com/DarumaPPAP/UnityAgent/blob/eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd/docs/standards/REVIEW_CHECKLIST.md"
---

# Unity Review Checklist

## src/unityagent/context

- [ ] Unity version / package versions
- [ ] Render pipeline / Graphics API / target platform
- [ ] Editor vs Player / Mono vs IL2CPP / build type
- [ ] Burst / Jobs / Entities
- [ ] hot-path frequency and workload
- [ ] public API / serialization / prefab / scene / save-data contracts

## Architecture

- [ ] 要求上の責務・Owner・Change Axisと型の境界が対応し、過剰分割・過剰統合・重複状態がない。
- [ ] 管理・制御等の実在する責務に適したRoleが選ばれ、不要な転送層や依存がない。
- [ ] File / Folder構成が責務・依存方向に対応し、数や名称自体を設計目標としていない。
- [ ] 新規・変更対象の型名とファイル名を[Type Naming Standards](type-naming-standards.md)・[Coding Standards](coding-standards.md#class)に照合した。抽象的なRoleが責務の曖昧さや不要な分割を隠していない。Enum / Structの型名形式をC#ファイル名に流用していない。
- [ ] 設計書では型一覧、File / Folder配置、依存関係、実行順序、状態遷移・Ownershipの記述が整合している。
- [ ] [Architecture判断のReview判定](architecture-decision-policy.md#reviewの判定と収束)に従い、修正必須事項と未決定仕様・改善候補・実装時判断・Evidence Requiredを区別した。再Reviewでは採用済みDecisionと過去の指摘への対応理由を照合し、変更を要求する具体的な根拠がある。

## C#

- [ ] semantics, ownership and lifetime
- [ ] nullability and collection contracts
- [ ] async/exception behavior
- [ ] IL2CPP/AOT/stripping
- [ ] Burst/Job managed-data and dependencies
- [ ] hot-path allocations, boxing, closures and repeated lookup
- [ ] struct value semantics, copies and default validity
- [ ] no hidden mutable static lifetime

## Rendering / Shader

- [ ] pass inputs, outputs, timing and resource lifetime
- [ ] Shader external contracts preserved
- [ ] SRP Batcher / `UnityPerMaterial`
- [ ] depth, motion vectors and temporal stability
- [ ] overdraw, bandwidth, register pressure and synchronization
- [ ] variant reduction separated from missing-variant prevention
- [ ] target Player validation

## Evidence

- [ ] static findings separated from Evidence Required
- [ ] Before/After conditions fixed
- [ ] multiple samples and warm-up
- [ ] CPU/GPU bound confirmed
- [ ] image/temporal comparison
- [ ] revert condition recorded
- [ ] unverified claims stated explicitly
