---
title: "Nested Prefab・Variant・Splineの制作"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# Nested Prefab・Variant・Splineの制作

## Prefab設計

- Nested Prefabは部屋/家具や舞台/小道具などの独立した作業単位を組み合わせる（PDF p.22）。
- Prefab Variantは共通ベースに対し、異なるプロパティのみをOverrideする。ベース変更は非Override項目へ波及する（p.22–23）。
- Model PrefabからVariantを派生させる方法は、DCCのFBX更新とゲーム向け設定の責務を分離する助けになる（p.61）。ただしDCC側のHierarchy・Node変更で参照が絶対壊れないという保証はない。

## Splines

道路、河川、レール、カメラパス、連続したPrefab生成配置にSplineを使う（p.25–26）。制御点をEditorで編集し、ゲームロジックはカーブ上の位置と方向を参照する。

## 検証

Model再Importの子Node追加・削除・名称変更、VariantのOverride保持、Nested内部変更を別々にテストする。Missing参照・意図せぬOverrideを確認。Spline利用時はサンプリング間隔、生成物数、更新頻度、CPU/GCを測る。

## 適用判断

共有部品の更新を分担したい場合はNested Prefab。大量の外観差分にはVariant。数個の手動配置しかないなら過剰なネストや継承は増やさない。Editorで操作しやすいこととRuntimeで軽いことは独立に評価する。

出典：提供PDF p.22–26、p.61。Editorでの回帰検証は未実施。
