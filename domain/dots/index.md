---
title: "Unity DOTS技術知識索引"
type: reference
status: reviewed
source_checked: 2026-11-07
sources:
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/packages-list/packages-all/pack-safe"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/packages-list/feature-sets/ecsfeature"
tested_editor_versions: []
---

# Unity DOTS技術知識索引

> 原典：Unity Technologies『Unity の上級開発者向け Data-Oriented Technology Stack (DOTS)』（2024年発行、**Unity 2022 LTS版**）、PDF p.1–49。2026-11-07にUnity公式資料およびEntities 1.5の公式資料と照合。原典の事例・コードは当時の条件。

## 位置付け

本書はUnity 2022 LTSを対象とする**採用判断のための概念解説**であり、特定のEditor・Package向けAPIリファレンスではない。DOTSはC# Job System、Burst、Collections、Mathematics、Entities、Entities Graphics、Unity Physics、Netcode等の組合せであり、**一括移行を前提としない**（p.4, 9, 30）。

参照時点のUnity公式Package一覧ではEntities **1.5.0**がReleasedと記載されていた。2024年時点の機能ロードマップ・Package互換性・サンプルVersionを現在の仕様と混同しない。

## テーマ別の正本

| 範囲 | 原典 | UnityKB |
| --- | --- | --- |
| DOD：データから設計／処理パイプライン | p.42–48 | [データ指向設計](fundamentals/data-oriented-design.md) |
| GC／CPU Cache／並列処理の背景 | p.5–8, 37–41 | [Memory・Cache・Threading](fundamentals/cache-memory-and-parallelism.md) |
| C# Job Systemの依存・同期 | p.9–12 | [Job System](jobs/job-system-and-dependencies.md) |
| Burst／Collections／Mathematics | p.12–15 | [BurstとNative Collections](jobs/burst-collections-and-mathematics.md) |
| Entity／Archetype／Chunk／Query | p.15–18 | [ECSデータ配置](ecs/archetypes-chunks-and-queries.md) |
| ISystem／IJobEntity／IJobChunk | p.18–19 | [SystemとJob](ecs/systems-and-entity-jobs.md) |
| Structural Change・断片化 | p.16–18 + Entities 1.5 | [Structural Changes](ecs/structural-changes-and-fragmentation.md) |
| Baker／SubScene／Streaming | p.20–22 | [Baking・Streaming](ecs/baking-and-streaming.md) |
| BatchRendererGroupを使うECS描画 | p.25 | [Entities Graphics](graphics/entities-graphics.md) |
| ECS Physics／Netcode／Character | p.26–29 | [Physics・Netcode](integrations/unity-physics-and-netcode.md) |
| プロジェクトへの採用判断 | p.29–30, 45–48 | [段階的導入と検証](adoption/adoption-decision-and-benchmark.md) |
| 公開サンプル・作品例 | p.22–24, 31–36 | [実例とサンプル](adoption/case-studies-and-samples.md) |

## 実務上の重要な補正

- ECSのChunkは**16 KiB**の固定サイズで、1 Chunkあたりの上限は**128 Entities**。ただし実際の収容数は各ArchetypeのComponentサイズによる。容量が128固定ではない（p.17、Entities 1.5公式）。
- eBook p.13のBurst大幅高速化（342.9ms→1.4ms）はチュートリアル固有の測定。ほかの処理への速度保証ではない。
- eBook p.19の`IJobEntity.Execute(ref LocalTransform, in Velocity)`は引数名が欠落する**説明用の不完全なコード**。そのままコピーしてもコンパイルできない。実装時には採用するPackage VersionのAPIとサンプルを参照する。
- Entities Graphics 1.5の公式ドキュメントでは**URPはForward+のみ**。Switchは対応プラットフォームに含まれるが、Forward構成のまま導入できるとは断定しない。
- Job System + Burst **単独導入**と、Entities/ECS導入、Entities Graphicsによる描画変更は別々のDecision。

## 他ドメインとの境界

CPU/GPU/Memory計測の一般論は[Performance / Profiler](../performance/profiler/index.md)、URPのSetPass/Camera等は[URP描画診断](../rendering/urp/performance/urp-performance-profiling.md)を正本とする。本フォルダはDOTS固有のデータ配置・依存関係・採否判断のみを保持する。


## 検証範囲

- Source：原典PDF該当箇所とPropertiesの公式URLを照合。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。`status: reviewed`は実機テスト済みを意味しない。

> **Versionの扱い**：原典のUnity 2022 LTSや`sources`に含むUnityのマニュアル版は出典情報であり、このDOTS知識全体の適用Versionを固定しない。API・互換Packageは使用する組み合わせで確認する。
