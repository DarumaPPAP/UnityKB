---
title: "再現性のあるUnityプロファイリングワークフロー"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/profiler/profiling-applications/profiling-collect-data-introduction"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/profiler/visualizing-data/highlights"
tested_editor_versions: []
---

# 再現性のあるUnityプロファイリングワークフロー

> 原典: Unity Technologies『Unity ゲームのプロファイリングに関する決定版ガイド（Unity 6版）』（2025年・添付PDF）、本文記載のページ。原典の例・推奨値は測定条件に依存する。Unity 6000.3の公式資料と確認日（2026-11-06）を区別して記録。

## 結論

**変更前Baseline → 変更 → 同条件で再計測 → 判断**。eBook p.8, 19–25, 47–50, 84–85の「早期に・継続的に・大局から詳細へ」を再現可能な手順にする。

## 計測前の固定情報

| 固定する項目 | 記録例・注意 |
| --- | --- |
| Unity | 完全Editor VersionとURP/EntitiesなどのPackage Version |
| Player | Development Build、Scripting Backend、Graphics API、Profiler接続 |
| Device | 実機名/性能Tier、電源・熱・クロック状態 |
| 描画条件 | Rendering Path、解像度、Render Scale、VSync、Target FPS、Quality、カメラ |
| シナリオ | Scene、NPC/Particle数、視点、操作、ロード完了条件、ウォームアップ |
| 計測 | フレーム数・開始終了条件・複数回の測定・記録ファイル |

## 実行手順

1. **実機のDevelopment Player**とProfilerで代表シーンを測定。Editor測定は問題探索の近道に過ぎず、最終値にしない。
2. HighlightsでCPU/GPU/予算超過を把握。TimelineでMain/Render/Worker/GPUの依存を切り分ける。
3. 原因候補を1〜2件に絞って、Hierarchy、Memory Profiler、Profile Analyzer、GPUツール、Frame Debuggerで詳細を調べる。
4. 変更を**単一仮説**に対応させ、Visual・機能・メモリへの副作用も測る。計測に必要なProfiler Recorderやカスタムマーカーの負荷も考慮する。
5. 同シーン/同観測範囲で変更前後を比較。中央値だけでなく長いフレームや分散も記録し、効果が弱い施策は戻す。
6. Console/PC/携帯機、Quality間で回帰を再確認。

## eBook p.22 フローチャートの読解

最初にフレーム予算を確認。超過ならMain Threadが何を待っているかで主経路を分類する。Main-boundならScripts/Physics/Animation/UI/Culling、Worker-boundならJobs依存、Render-boundならCamera/Culling/Batching、GPU-boundならShader・Texture・解像度・PostProcessを疑う。**候補を測った後、また最初へ戻る**のが肝心。

## 失敗・検証条件

Deep ProfilingやGPU Usageを常時ONにした数値をBaseline扱いしない。VSync待ちを負荷と読み替えない。画質を落としてFPSが上がっただけで採用判定を終わらせない。

## 関連

[フレーム予算](frame-budget-and-bottleneck.md) / [自動化と回帰](profiling-automation.md)


## 検証状態

- Source: 添付eBookおよび上記公式ドキュメントを参照・照合。
- Unity Editor / Player / Device / Performance: **未実施**。実機効果・Profiler計測済みと解釈しない。
