---
title: "ProfilerMarker・Call Stacks・Deep Profilingの使い分け"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/profiler/markers"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/profiler/deep-profiling"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/profiler/visualizing-data/cpu/introduction"
tested_editor_versions: []
---

# ProfilerMarker・Call Stacks・Deep Profilingの使い分け

> 原典: Unity Technologies『Unity ゲームのプロファイリングに関する決定版ガイド（Unity 6版）』（2025年・添付PDF）、本文記載のページ。原典とUnity 6000.3公式資料を2026-11-06に照合。Unity Player・ターゲット実機での検証は別途必要。

## 結論

最初は既存Profilerマーカー・Call Stacksで探し、必要なHot Pathに**限定したカスタムProfilerMarker**を置く。Deep Profilingは最後の切り分け手段で、**通常測定のBaselineには使わない**。eBook p.14–16, 47–49, 67, 80–83。

## 3段階の計測

| 方法 | 長所 | 注意 |
| --- | --- | --- |
| 通常Profiler | Unity側の重要マーカー、CPU/Rendering/Memoryの経路 | マーカーのないC#処理は集約される |
| Call Stacks / カスタムProfilerMarker | `GC.Alloc`の発生箇所や対象メソッドを詳細化 | マーカー密度・Stack取得にオーバーヘッド |
| Deep Profiling | 管理メソッドを広くインストルメント化 | 呼び出し回数が多いコードのコストを過大に見せる・大量Memoryを消費 |

## 原典にある重要な境界

- サンプリングベースは低オーバーヘッドで全体像を、インストルメンテーションベースはマーカー箇所の高詳細を得る（p.14–15）。
- Deep Profilingは各メソッドにマーカーを追加するため、**深いコールスタックほど追加計測コスト**がかかりうる（p.80–81）。
- `GC.Alloc`は割当箇所/サイズを確認するもので、`GC.Alloc`マーカーの時間を割当コストそのものと見なさない（p.27）。
- Unity 6000.3のCPU Usage公式資料では`GC.Alloc`、`UnsafeUtility.Malloc`、`JobHandle.Complete`のFull Call Stacks取得が説明されている。

## 実務ルール

1. 通常のPlayer Captureで最も大きい区間・頻度・呼び出し経路を選ぶ。
2. 必要なスコープだけマーカーを追加する。個々のオブジェクトに無制限にProfilerMarkerを付けない。
3. Debug/DevelopmentとReleaseのCPU時間の差、InstrumentationのON/OFFでの負荷を確認。
4. Deep Profilerの結果は**原因探索用**に使い、最終性能比較は通常Profilerで取り直す。

## 関連

[CPUスレッド診断](cpu-thread-diagnostics.md) / [Managed Allocation](managed-allocations-and-gc.md)


## 検証状態

- Source: 添付eBookおよび上記公式ドキュメントを参照・照合。
- Unity Editor / Player / Device / Performance: **未実施**。実機効果・Profiler計測済みと解釈しない。
