---
title: "Unity 6プロファイリングガイドの知識索引"
type: reference
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/profiler/visualizing-data/modules-introduction"
tested_editor_versions: []
---

# Unity 6プロファイリングガイドの知識索引

> 原典: Unity Technologies『Unity ゲームのプロファイリングに関する決定版ガイド（Unity 6版）』（2025年・添付PDF）、本文記載のページ。原典の例・推奨値は測定条件に依存する。Unity 6000.3の公式資料と確認日（2026-11-06）を区別して記録。

## 目的と適用範囲

[Performanceドメインの親索引](../index.md)から、デバイス予算・静的診断・Profiler計測へ移動できる。

**横断的な計測手法の正本**。URP固有の描画設定やRender Graph最適化の説明は[URP描画性能診断](../../rendering/urp/performance/urp-performance-profiling.md)に残し、ここではCPU、GPU、メモリ、スレッド、測定の再現性、解析ツール、回帰検出を扱う。

2025年eBookは96 PDFページ（表紙込み）で、原文の全コピーではなく実際の判断に使う観測・誤認しやすい点・検証条件に再構成した。

## ページから記事への対応

| eBook PDF頁 | 内容 | UnityKB |
| --- | --- | --- |
| 8–18 | フレーム時間・CPU/GPU・Profilerの原理 | [フレーム予算と律速判定](frame-budget-and-bottleneck.md) |
| 19–25 | 全体→詳細、測定のフロー | [測定ワークフロー](profiling-workflow.md) |
| 25–33 | Main/Render/Worker Thread・Jobs | [CPUスレッド診断](cpu-thread-diagnostics.md) |
| 33–35, 70–77 | GPU・描画負荷 | [GPU診断](gpu-profiling.md) |
| 35–44 | サーマル・メモリ/プラットフォーム予算 | [デバイス予算と熱](../device-budgets-and-thermal.md) |
| 39–44, 59–65 | メモリスナップショット・集計分類 | [Memory Profiler](memory-profiler.md) |
| 66–69 | GC.Alloc・リーク・GC | [マネージ割当とGC](managed-allocations-and-gc.md) |
| 45–51, 80–83 | マーカー・Call Stacks・Deep Profiling | [マーカーとDeep Profiling](markers-and-deep-profiling.md) |
| 52–58 | 複数フレーム統計・Compare | [Profile Analyzer](profile-analyzer.md) |
| 70–77 | Frame Debugger / Rendering Debugger | [描画デバッグツール](render-debugging-tools.md) |
| 78–80 | Project Auditor・Domain Reload | [Project Auditor](../project-auditor.md) |
| 84–90 | 定期計測・ProfilerRecorder・Performance Testing・外部GPUツール | [プロファイリング自動化](profiling-automation.md) |

## 最初の導線

1. **実機のフレーム時間**とMemory Budgetを記録し、予算超過か判定する。
2. Highlights / TimelineからCPU(Main・Render・Worker)／GPUの律速を切り分ける。
3. Profile Analyzerで中央値・長いフレーム・Before/Afterを比較。メモリは別途スナップショットを比較する。
4. 効いた施策のみ維持し、PlatformやQualityを変えて回帰を探す。

## 原典と現行仕様の扱い

- eBook p.22のフローチャートは大局→CPU Main / Worker / Render / GPU →調査→再計測の反復を示す。選択肢は**診断の入口**であり、特定マーカーだけで根因が確定するものではない。
- eBook p.36の「アイドル時間約35%」はモバイル熱余裕の**例**。Switch/コンソールへ定数として流用しない。
- eBook中のサンプル数値（33.33 ms、個々のマーカー時間、300フレーム）は例示であり、プロジェクト測定値ではない。
- Unity6の機能でもPackageバージョンによりUI/APIは異なる。Unity 6000.3で確認したURLを記事のsourcesに記載する。


## 検証状態

- Source: 添付eBookおよび上記公式ドキュメントを参照・照合。
- Unity Editor / Player / Device / Performance: **未実施**。実機効果・Profiler計測済みと解釈しない。
