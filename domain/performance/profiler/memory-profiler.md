---
title: "Memory Profilerでのメモリ分類とスナップショット比較"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/packages-list/packages-all/pack-safe/com-unity-memoryprofiler"
  - "https://docs.unity3d.com/6000.3/Documentation/ScriptReference/Unity.Profiling.Memory.CaptureFlags.html"
tested_editor_versions: []
---

# Memory Profilerでのメモリ分類とスナップショット比較

> 原典: Unity Technologies『Unity ゲームのプロファイリングに関する決定版ガイド（Unity 6版）』（2025年・添付PDF）、本文記載のページ。原典とUnity 6000.3公式資料を2026-11-06に照合。Unity Player・ターゲット実機での検証は別途必要。

## 結論

**「何に」「いつ」「どれだけ」メモリが割り当てられたか**を、実機のメモリ予算から逆算して調べる。Unity Profiler組込のMemoryモジュールと**別パッケージのMemory Profiler**は用途が異なる（eBook p.39–43, 59–65）。

## ツール・タブの使い分け

| 機能 | 得られる情報 | 注意 |
| --- | --- | --- |
| 組込Memoryモジュール | フレームごとの全体傾向・GC割当 | 個別オブジェクトの全参照関係は掘れない |
| Memory Profiler / Summary | Device上のResident、Allocated内訳、Managed Heap等 | Unity外のUntrackedも含めて解釈 |
| Unity Objects | Texture2D、Mesh等のNative/ManagedやGraphics利用の内訳 | 個別列をそのまま総VRAM使用量としない |
| All of Memory | Allocation/分類と領域の詳細 | Snapshot・Platformにより追跡範囲が異なる |
| Compare Snapshots | Before/Afterでオブジェクト数や領域の増減 | 一時キャッシュや読み込み遅延をリークと断定しない |

## eBook p.62–64の図の解読

- **Memory Usage on Device**はResidentとAllocatedを区別する。Committed/Reserved/Residentは同一ではない。
- **Allocated Memory Distribution**はManaged、Native、Graphics (Estimated)、Executables & Mapped、Untracked等を表示する。特に`Untracked`はUnityが追跡しないNative Plugin/Driver等の可能性がある（p.63）。
- **Unity Objects**では各オブジェクトのサイズとカテゴリを表示するが、`Native Size`、`Managed Size`、`Graphics Size`は異なるメモリ領域の指標。Graphicsが0BでもGPU上にリソースが存在しないとは断定できず、全体のGraphics/Device値やAPI別のネイティブツールと照合する。

## スナップショット比較プロトコル

1. 同じPlatform・Quality・Scene・解像度・Graphics APIでBaselineをキャプチャ。
2. 操作・Scene切替・Assetロード→アンロード後に、必要な処理が完了した時点で比較用Snapshotを取得。
3. Object TypeとNative/Managed/Graphics/Untracked別に差を確認。増加分を所有者・参照・ロードライフサイクルまで追う。
4. 同じ操作を反復し、増加が持続・累積するかを測定。キャッシュ・Pool・一時Allocator・GCタイミングと区別。
5. アプリ全体のResident・OSのメモリ警告・最小仕様機で検証。開発機は製品機よりメモリが多い場合がある。

## 注意

Snapshot取得そのものがメモリ・時間にオーバーヘッドを加える。メモリバジェットの「許容値」はEditor表示値や物理RAM全量では決めない。

## 関連

[GCとAllocation](managed-allocations-and-gc.md) / [ハードウェア予算](../device-budgets-and-thermal.md)


## 検証状態

- Source: 添付eBookおよび上記公式ドキュメントを参照・照合。
- Unity Editor / Player / Device / Performance: **未実施**。実機効果・Profiler計測済みと解釈しない。
