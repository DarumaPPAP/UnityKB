---
title: "DOTSの前提：メモリ・CPU Cache・スレッド"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://unity3d.jp/game/game-ebooks/unity-dots/"
  - "https://docs.unity3d.com/Packages/com.unity.entities@1.5/manual/performance-chunk-allocations.html"
tested_editor_versions: []
---

# DOTSの前提：メモリ・CPU Cache・スレッド

> 原典：Unity Technologies『Unity の上級開発者向け Data-Oriented Technology Stack (DOTS)』（2024年発行、**Unity 2022 LTS版**）、PDF p.5–8, 37–44。2026-11-07にUnity 6000.3 / Entities 1.5の公式資料と照合。原典の事例・コードは当時の条件。

## 原典の背景

p.6–7はCPUコードが遅くなる主要因としてGC停止、コンパイル結果、並列化不足、データ/コードのCache局所性、過度な抽象化を列挙する。p.37–41はメモリ割り当て・GC・スレッド競合・メモリ階層を解説する。

- `class`参照が散在する場合はデータの再利用・先読みが難しくなる。一方、連続配列では逐次アクセスしやすい。
- `NativeArray`のGC対象外という性質は**明示的解放や所有権の責務が増える**ことと引き換え（p.14）。
- 並列化でCPUコアを増やしても、共有データの競合、同期、メモリ帯域幅、Job粒度の影響で理想的な線形スケールにならない（p.39–40）。

## 典型的な失敗

| 期待 | 失敗条件 |
| --- | --- |
| Burstなら何でも速い | メモリ待ちが支配／データが小さい／コンパイル対象外 |
| Jobを増やせば速い | Scheduling・`Complete`待機・競合でCPU時間が増える |
| NativeならGCがゼロ | Job周辺のmanagedデータ構築で割り当てが生じる |
| ECSならキャッシュが良い | Archetypeが多数・Chunkが疎・毎フレームStructural Change |
| Data-orientedなら簡単 | Authoring・変換・Debug・既存システム橋渡しが増える |

## 分離すべき計測

- GC.Alloc / GC.CollectとNative allocation、CPU Active Time、Main/Render/Worker Timeを区別。
- Cache Miss/Memory Bandwidthを取得可能なCPUツールで確認（Platform依存）。ProfilerのWait Markerをそのまま処理時間と見なさない。
- フレーム全体の改善がないなら、演算ループの局所的な速度向上だけで成功扱いしない。

関連：[Jobs](../jobs/job-system-and-dependencies.md)／[Chunk設計](../ecs/archetypes-chunks-and-queries.md)／[CPUプロファイリング](../../performance/profiler/cpu-thread-diagnostics.md)


## 検証範囲

- Source：原典PDF該当箇所とPropertiesの公式URLを照合。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。`status: reviewed`は実機テスト済みを意味しない。
