---
title: "Unity Performance ドメイン知識索引"
type: reference
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/ultimate-guide-to-profiling-unity-games-unity-6/"
tested_editor_versions: []
---

# Unity Performance ドメイン知識索引

本フォルダは**Unityのレンダーパイプラインに依存しない性能分析・予算管理**の入口。分野横断的な測定手順・Profiler/解析ツールの詳細は `profiler/` に集約し、URP特有のGPU・Renderer Feature・Render Graphの診断は既存のURPドメインへリンクする。調査結果は2025年版Unity公式プロファイリングeBookとUnity 6000.3の公式資料に基づくが、**実機テスト済みではない**。

## 分類

| 分類 | 責務 | 正本 |
| --- | --- | --- |
| `profiler/` | Profiler、計測ワークフロー、CPU/GPU/Memory診断、Profile Analyzer、マーカー、測定の自動化 | [Profiler / 計測ノートの索引](profiler/index.md) |
| `performance/` 直下 | デバイスの性能予算や熱設計、実行前の静的監査など | [デバイス別予算・熱](device-budgets-and-thermal.md) / [Project Auditor](project-auditor.md) |
| URP固有 | SetPass、Shader Variant、Render Graph、Renderer Feature等の描画診断 | [URP描画性能診断](../rendering/urp/performance/urp-performance-profiling.md) |

## 最初の導線

[フレーム予算・CPU/GPU律速](profiler/frame-budget-and-bottleneck.md) → [測定ワークフロー](profiler/profiling-workflow.md) → [Before/After比較](profiler/profile-analyzer.md)。

## 運用上の注意

- 横断知識をURP側に複製せずリンクで参照し、1テーマ1正本を維持する。
- `status: reviewed` は原典レビュー済みを意味し、Unity Editor・Player・実機での性能検証済みを意味しない。
