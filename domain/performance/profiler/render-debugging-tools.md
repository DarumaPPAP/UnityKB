---
title: "Frame Debugger・Rendering Debuggerの診断範囲"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/graphics-performance-profiling/profile-rendering/frame-debugger/frame-debugger"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/view"
tested_editor_versions: []
---

# Frame Debugger・Rendering Debuggerの診断範囲

> 原典: Unity Technologies『Unity ゲームのプロファイリングに関する決定版ガイド（Unity 6版）』（2025年・添付PDF）、本文記載のページ。原典とUnity 6000.3公式資料を2026-11-06に照合。Unity Player・ターゲット実機での検証は別途必要。

## 結論

Frame Debuggerは**描画イベント/Draw Call/状態の構造を見るツール**、Rendering DebuggerはURP/HDRPの**表示・ライト・Material等の可視化ツール**。GPU時間の高精度計測はNative GPU Profilerに任せる（eBook p.70–77）。

## どのツールで何を見るか

| ツール | 調査対象 | 測定と混同しないこと |
| --- | --- | --- |
| Frame Debugger | イベント順・Pass・Draw・Material・バッチが切れる理由 | 列挙されたDrawの数はGPU実行時間ではない |
| Rendering Debugger | Material、ライト、Overdraw等の可視化・Debug表示 | Debug View自体が画面や処理を変更する |
| URP Render Graph Viewer | Pass間Texture依存、Pass統合・非実行・RT | Frame Debuggerとは表現が異なる |
| Native GPU Debugger | 実機GPUのPass Timing、Shader/Memory/Tiles | Platform/API依存で取得可能な指標が違う |

## 適用

1. まずCPU Render ThreadとGPUのどちらが律速か確定。
2. Draw/SetPassの増加ならFrame DebuggerでLightMode、Material/Shader Variant、Opaque/Transparent、Shadow、Renderer Featureを確認。
3. Fillrate/Overdrawの疑いならRendering DebuggerやGPUキャプチャで透明描画の面積・重なりを調査。
4. CPU命令発行・GPU実行・Memoryを**別々の計測値**で比較。
5. URPのRender GraphでRT書き戻し・Copy/Resolveが増えた場合はViewerとGPU Profilerを併用。

## 注意

eBookのp.75はOcclusion、Batching等を選択肢に挙げるが、Occlusion計算のCPUコストとCulling粒度が逆効果になり得る。SRP BatcherはSetPass/CPU状態更新に寄与するが**常にDraw Callsを結合する機能ではない**。

## 関連

[GPU解析](gpu-profiling.md) / [URPの描画診断](../../rendering/urp/performance/urp-performance-profiling.md)


## 検証状態

- Source: 添付eBookおよび上記公式ドキュメントを参照・照合。
- Unity Editor / Player / Device / Performance: **未実施**。実機効果・Profiler計測済みと解釈しない。
