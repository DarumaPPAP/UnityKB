---
title: "ECSのArchetype・Chunk・Queryとメモリ配置"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
  - "https://docs.unity3d.com/Packages/com.unity.entities@1.5/manual/performance-chunk-allocations.html"
  - "https://docs.unity3d.com/Packages/com.unity.entities@1.5/manual/optimize-structural-changes.html"
tested_editor_versions: []
---

# ECSのArchetype・Chunk・Queryとメモリ配置

> 原典：Unity Technologies『Unity の上級開発者向け Data-Oriented Technology Stack (DOTS)』（2024年発行・**Unity 2022 LTS版**）、PDF p.15–18。Unity 6000.3 / Entities 1.5の下記公式資料を2026-11-07に照合。

## 主要概念

- **Entity**：Componentデータの集合を識別するID。GameObject/MonoBehaviourの単なる代用品ではない。
- **Archetype**：同じComponent型の組合せを持つEntityのグループ（p.16）。
- **Chunk**：Archetypeに属するデータを格納する16 KiBのメモリブロック。Entity IDと各Componentは**型ごとの連続配列**に格納（p.17）。
- **Query**：必要なComponent型から一致するArchetypeを選び、そのChunkを反復する（p.18）。

## p.16–17の図の読み方

Archetype A+BとA+B+Cは別分類。p.17の図はEntity ID・Component A/B/Cが**型ごとの配列**に並ぶことを示す。Entity 1体ぶんを個別にHeap Allocationしたものではない。削除時は最後のEntityを空き位置に移すことで配列を密に維持する（ただし並び順不変とは限らない）。

### 収容数の正確な理解

原典p.17の「最大128 Entity」は**上限**。Entities 1.5のChunkは16 KiB固定で、実際の`ChunkCapacity`はComponentの総サイズ・レイアウトにより変わる。**128体を必ず格納できるという意味ではない。** 小規模なComponent集合は満杯になりやすく、大きい集合は複数Chunkに分かれる。

## 強みと負債

| 仕組み | 強み | 失敗条件 |
| --- | --- | --- |
| SoA配置 | 同型Componentの連続アクセス | 必要な値が複数Chunkに散る・メモリ帯域制約 |
| Archetype検索 | 同じデータ形状を反復 | 種類が増えすぎQuery更新・小Chunk増加 |
| 密な配列 | O(1)に近い削除時の詰め替え | Entityの格納順序・Indexを永続参照にすると破綻 |
| 共有Component | 同値Entityをまとめる | 値が固有すぎるとChunk断片化 |

## 診断

Entities 1.5の**Archetypes Window**でArchetype数・Chunk数・Capacity・Unused領域を比較。ProfilerでUpdate Time、Structural Change、Native Memoryも確認。128という数値より**有効占有率と実際の反復時間**を重視する。

関連：[Structural Changes](structural-changes-and-fragmentation.md) / [SystemとJob](systems-and-entity-jobs.md)


## 検証範囲

- Source：原典PDFとPropertiesの公式資料を照合。eBookにない補足は「Entities 1.5資料」と明記。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。
