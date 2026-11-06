---
title: "GPU Resident Drawer・GPU Occlusion Culling"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - urp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/graphics-performance-profiling/in-urp/reduce-draw-calls-urp/reduce-rendering-work-on-cpu/gpu-resident-drawer"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/graphics-performance-profiling/reduce-draw-calls/optimizing-draw-calls-choose-method"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/choose-a-render-pipeline/feature-comparison"
tested_editor_versions: []
---

# GPU Resident Drawer・GPU Occlusion Culling

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.31–32, 168–170。Unity 6000.3 公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 結論

GPU Resident DrawerはMeshRendererのGPU InstancingをBatchRendererGroup（BRG）で自動化し、**CPUの描画発行コスト削減**を狙う機能。ParticleSystem、SkinnedMeshRenderer、VFX Graphの一括最適化手段ではない。

## 必須条件（Unity 6000.3公式）

- 公式の**有効化手順**ではForward+のRendererを指定する。
- SRP Batcherを有効化する。
- BatchRendererGroup VariantsをKeep Allにする。
- GPU Resident Drawerは対応Graphics APIとCompute Shader対応が必要。OpenGL ESは例外とされる。
- 対象はMeshRenderer。非対応オブジェクトは別経路で描画される。

## 公式資料間の表記差（Deferred+）

Unity 6000.3の**GPU Resident Drawer個別有効化手順**ではForward+が必須と記載される一方、同Versionの**Render Pipeline Feature Comparison**ではForward+とDeferred+を対応経路として掲載している。資料間に差があるため、Deferred+でのGPU Resident Drawer利用をこのノートでは確証済みとしない。対象Editor/Graphics API/実機で有効化・Hybrid Batch Group・CPU Renderingを確認すること。

## GPU Occlusion Cullingとの関係

GPU Resident Drawerで扱う対象に対してGPU側のOcclusion処理を活用できる。ただしCPU/GPU負荷、深度依存、視点移動、Memory/Streamingのコストを考慮する。静的Occlusion Cullingや独自Cell Cullingと**同一の仕組みではない**。

## 比較の留意点

eBook p.31は特定のURP 3D Sampleでバッチが3569→506となった例を示すが、これは**そのサンプル条件での数値**であり、FPSや別シーンへの改善率を保証しない。効果はインスタンス数、Mesh/Material構成、透明物体の比率等に依存する。

また、BRG APIそのもののプラットフォーム対応と、**GPU Resident Drawerの機能要件**は別に確認する。BRGが使えるだけで対象ゲームでのDrawer採用可否を判断しない。

## 検証

ベースライン：GPU Resident Drawer無効。同じBuild・Quality・Cameraで有効化して、CPU Rendering、RenderThread、SetPass、Batches、GPU Frame Time、Memory、Build時間/Variant数を比較。Frame DebuggerのHybrid Batch Group表示を確認する。

## 関連

[SRP Batcher](srp-batcher.md) / [URP性能診断](urp-performance-profiling.md) / [Entities Graphics（別のBRG利用経路）](../../../dots/graphics/entities-graphics.md)

## 確認範囲

- Source: 上記eBook該当ページ、およびPropertiesに列挙したUnity公式マニュアルを参照。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
