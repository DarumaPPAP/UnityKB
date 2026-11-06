---
title: "Structural Change・Enableable・Chunk断片化の最適化"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
  - "https://docs.unity3d.com/Packages/com.unity.entities@1.5/manual/optimize-structural-changes.html"
  - "https://docs.unity3d.com/Packages/com.unity.entities@1.5/manual/performance-chunk-allocations.html"
tested_editor_versions: []
---

# Structural Change・Enableable・Chunk断片化の最適化

> 原典：Unity Technologies『Unity の上級開発者向け Data-Oriented Technology Stack (DOTS)』（2024年発行・**Unity 2022 LTS版**）、PDF p.16–18（基本原理）、Entities 1.5で補足。Unity 6000.3 / Entities 1.5の下記公式資料を2026-11-07に照合。

## 原典と新資料の境界

原典p.16–17はComponentの追加/削除によってEntityが別Archetypeに移動し、Chunk配列を詰める基本仕組みを説明する。**具体的なStructural Change最適化手法はEntities 1.5公式資料による追加知識**。

## なぜ高コスト化するのか

Component `A+B`に`C`を追加すると、`A+B+C` ArchetypeのChunk選択、Componentコピー、元Chunkからの削除、Entityメタデータ更新、Query Cache無効化等が生じる。多数Entityで頻繁に繰り返すとCPU・メモリ・Query管理コストが増える。

## 設計上の対策

| 状況 | 候補 | 代償・条件 |
| --- | --- | --- |
| 一時的な有効/無効切替 | `IEnableableComponent` | Chunk内Bit Maskのアクセスコスト。常に最速ではない |
| 大量に同じComponentを追加 | `EntityQuery`による一括処理 | すべての対象が同一処理で良いか |
| 複数のComponentを同時に追加 | `ComponentTypeSet` | APIの使い方と必要な型を確認 |
| Jobから変更要求 | `EntityCommandBuffer` | Playbackの同期点・追加コストが発生 |
| SharedComponentが高Cardinality | 値のグループ化／別格納 | 参照や更新パターンが変わる |
| Archetypeが乱立 | Tag・一時Component数の整理 | Query条件の表現方法変更が必要 |

**Enableable = 万能ではない。** 追加ComponentによりChunk容量が下がる場合や、全Entityをほぼ常にONにするなら実測で判断。

## 診断プロトコル

1. Archetypes WindowのArchetype数、Chunk数、利用率、共有Component値の数を記録。
2. 1Frame当たりのComponent追加/削除/生成/破棄数、ECB Playback時間とMemoryを調べる。
3. 同一機能を(1) add/remove、(2) enable/disable、(3)状態値の更新で比較。
4. 大量にSpawn/DestroyするシーンでMemory、CPU、Frame Spike、ロード時間を確認。
5. 改善がある場合もQueryの読み取り条件・結果の意味が変わっていないかTestする。

## 出典の数値を使う場合

公式の「100万EntityにComponent追加」Benchmarkは実行条件依存。Profilerにない固定ms数を製品の期待性能として持ち込まない。

関連：[Chunk](archetypes-chunks-and-queries.md) / [QueryとJob](systems-and-entity-jobs.md) / [性能検証](../adoption/adoption-decision-and-benchmark.md)


## 検証範囲

- Source：原典PDFとPropertiesの公式資料を照合。eBookにない補足は「Entities 1.5資料」と明記。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。
