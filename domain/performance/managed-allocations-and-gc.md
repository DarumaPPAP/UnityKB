---
title: "Managed Allocation・GC・リーク診断"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/profiler/visualizing-data/cpu/introduction"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/performance-memory/managed-memory/garbage-collector"
tested_editor_versions: []
---

# Managed Allocation・GC・リーク診断

> 原典: Unity Technologies『Unity ゲームのプロファイリングに関する決定版ガイド（Unity 6版）』（2025年・添付PDF）、本文記載のページ。原典とUnity 6000.3公式資料を2026-11-06に照合。Unity Player・ターゲット実機での検証は別途必要。

## 結論

`GC.Alloc`と`GC.Collect`を**別の現象**として捉え、頻繁な割当と停止時間を分離して診断する。処理が重い理由が本当にGCなのか、ProfilerのAlloc Call Stacksで確かめる。eBook p.66–69。

## 調査手順

1. Unity Profiler MemoryモジュールでGC Allocated in Frameの発生区間を特定。
2. CPU UsageのTimeline/Hierarchyで`GC.Alloc`と`GC.Collect`を区別。発生箇所のCall Stacksを取得する（現行UnityのCall Stacks収集はDeep Profilingなしでも可能）。
3. サイズ・頻度・発生シーンを記録。100回×微小割当など、頻発する経路の総量を評価。
4. 修正前後を同一Player条件でProfile AnalyzerとMemory Profiler双方で比較。
5. Scene切替後の残留はSnapshot Compareで参照保持・Pool・静的参照などを確認。

## eBookにある割当候補（p.68–69）

- 一時文字列生成、文字列連結やFormat、文字列解析。
- コレクション・配列生成、boxing、割当が発生するUnity API。
- 毎フレーム生成するコルーチン待機オブジェクト。
- LINQ/正規表現等の利用箇所（**必ず割り当てるとは限らず使用方法依存**）。

## リファクタ方針

`Update`等のホットパスでは再利用できるList・Bufferを検討する。ただし、事前確保した巨大Poolがメモリバジェットを超えたり、残留参照で回収不能になる副作用を測る。StringBuilder・NonAlloc系API・キャッシュも**Alloc削減の実測後に**採用。

## Incremental GC

増分GCは停止を分割し得るが、Write Barrierなどの負荷や総処理量が増える可能性がある。オプションON/OFFでメインスレッドの長いフレームと平均、CPU/Memoryを比較。eBookの1ms等の単発数値は一般上限として扱わない。

## `GC.Collect()`の扱い

ロード画面等で明示収集する案はeBook p.69にあるが、**通常フレームでの常用は推奨しない**。実際の停止時間・Memory回復・再割当・動作条件を実機で確認してから判断する。

## 関連

[Memory Profiler](memory-profiler.md) / [CPUスレッド](cpu-thread-diagnostics.md)


## 検証状態

- Source: 添付eBookおよび上記公式ドキュメントを参照・照合。
- Unity Editor / Player / Device / Performance: **未実施**。実機効果・Profiler計測済みと解釈しない。
