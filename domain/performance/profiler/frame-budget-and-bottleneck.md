---
title: "フレーム予算とCPU/GPU律速の判定"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/profiler/visualizing-data/highlights"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/profiler/visualizing-data/cpu/introduction"
tested_editor_versions: []
---

# フレーム予算とCPU/GPU律速の判定

> 原典: Unity Technologies『Unity ゲームのプロファイリングに関する決定版ガイド（Unity 6版）』（2025年・添付PDF）、本文記載のページ。原典の例・推奨値は測定条件に依存する。Unity 6000.3の公式資料と確認日（2026-11-06）を区別して記録。

## 結論

**FPS平均値だけではスパイクを見落とす**。ターゲットfpsからフレーム予算をmsで決め、CPU Active TimeとGPU Time、フレーム時間のばらつきを確認する。CPUとGPUは異なるフレームを並列に処理できるため、単純に2者の時間を加算しない。

| 目標 | 1フレームの表示間隔 |
| --- | ---: |
| 30 fps | 33.33 ms |
| 60 fps | 16.67 ms |
| 120 fps | 8.33 ms |

出典: eBook p.9–13, 23–25。

## 判断の流れ

1. Profilerの**Highlights**でTarget Frame Timeを設定する。CPU/GPUの超過フレームと全体の傾向を確認。
2. CPU Active TimeとGPU Timeが両方予算内なら、まずメモリ予算を検査する。予算内なら無駄な最適化を避ける。
3. CPUが律速ならTimelineでMain Thread、Render Thread、Job Workerの**実作業と待機**を分離する。
4. GPUが律速なら対応するネイティブGPU ProfilerまたはGPU Usageで高負荷Pass/Shaderを探す。
5. 両方が重い場合は独立して分析。対策の優先順位は実測改善幅・リスク・費用で決める。

## 待機マーカーの読み違い

- `WaitForTargetFPS`は通常フレームレート制限の待機を示し、同時間をスクリプト負荷として数えない。
- `Gfx.WaitForPresentOnGfxThread`等は、単独でGPU律速と断定できない。Render Threadの忙しさ、VSync、GPU待機とフレームの関係をTimelineで確認。
- Unity 6000.3のHighlightsはMain/Render Threadの待機を除いた**CPU Active Time**を表示する。GPU Timeと合算せずそれぞれの予算超過を確認。

## 失敗条件

FPSだけ比較する、VSync有効/無効を混ぜる、EditorとPlayerを混ぜる、平均だけで長いフレームを無視する、測定区間を揃えない。

## 関連

[測定フロー](profiling-workflow.md) / [CPUスレッド診断](cpu-thread-diagnostics.md) / [Profile Analyzer](profile-analyzer.md)


## 検証状態

- Source: 添付eBookおよび上記公式ドキュメントを参照・照合。
- Unity Editor / Player / Device / Performance: **未実施**。実機効果・Profiler計測済みと解釈しない。
