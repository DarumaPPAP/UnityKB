---
title: "Main・Render・Worker ThreadのCPUプロファイリング"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/profiler/visualizing-data/cpu/introduction"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/profiler/visualizing-data/highlights"
tested_editor_versions: []
---

# Main・Render・Worker ThreadのCPUプロファイリング

> 原典: Unity Technologies『Unity ゲームのプロファイリングに関する決定版ガイド（Unity 6版）』（2025年・添付PDF）、本文記載のページ。原典の例・推奨値は測定条件に依存する。Unity 6000.3の公式資料と確認日（2026-11-06）を区別して記録。

## 結論

CPUの問題はMain/Render/Workerの**最も遅い経路と依存待ち**から特定する。メインスレッドだけを高速化してもRender/Job待ちが残ればフレーム時間が改善しない。eBook p.25–33。

## Profilerで見る場所

| 状況・マーカー例 | 解釈の出発点 | 次の調査 |
| --- | --- | --- |
| `BehaviourUpdate`、Animation、Physicsが長い | Main Threadが処理中 | Timeline→Hierarchyでどのサンプルが累積したか |
| `Camera.Render` / カリング / レンダリング命令 | MainまたはRender Thread側の描画準備 | カメラ数・Renderer数・Draw/SetPassを分離 |
| `Gfx.WaitForPresentOnGfxThread` | 描画スレッドやGPU待ちの可能性 | Render Thread作業区間・GPU完了待ち・VSync |
| `Gfx.WaitForGfxCommandsFromMainThread` | Render ThreadがMain Threadから命令を待つ | Main側処理を確認 |
| `WaitForJobGroupID` / `JobHandle.Complete` | Job結果の待ち合わせ | Workerの実行区間・Job依存・同期時点 |
| `GC.Alloc`、`GC.Collect` | 割当・収集が発生 | サイズとCall Stackを追跡 |

## Main-bound

1. TimelineでMain Threadがフレームを占有していることを確認。
2. Camera/Culling、Animation、Physics、Scripts、UIを分ける。eBook p.27のサンプルでは**複数カメラの描画ループ**が重要要因だったが、他Sceneへの一般化は不可。
3. Hierarchyで自己時間と子を含む合計時間を混同しない。

## Render-bound

eBook p.29–30の例では描画命令の発行が遅く、Cameraと過剰なDrawが原因候補だった。Frame DebuggerでDrawの種類とバッチを調査。**Draw Callを減らすこと自体を目的にせず**CPU Render Thread時間で評価。

## Worker-bound

Jobの非同期化は成功を保証しない。eBook p.31–32はBurst済みJobでも`WaitForJobGroupID`が長くなり得る例を示す。スケジュールの前倒し・読み出し時点の遅延・依存関係の見直しを検証する。ただしデータ更新のフレーム遅延やメモリ増加に注意。

## 重要な境界

`GC.Alloc`のマーカー時間だけを割当のCPUコストと解釈しない（eBook p.27）。待機マーカーは原因ではなく**症状**のことがある。

## 関連

[フレーム予算](frame-budget-and-bottleneck.md) / [GCと割当](managed-allocations-and-gc.md) / [描画ツール](render-debugging-tools.md)


## 検証状態

- Source: 添付eBookおよび上記公式ドキュメントを参照・照合。
- Unity Editor / Player / Device / Performance: **未実施**。実機効果・Profiler計測済みと解釈しない。
