---
title: "URP描画最適化の診断順序"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - urp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/graphics-performance-profiling/in-urp/understand-performance/analyze-your-project"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/graphics-performance-profiling/reduce-draw-calls/optimizing-draw-calls-choose-method"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/view"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/urp-reference/universalrp-asset"
tested_editor_versions: []
---

# URP描画最適化の診断順序

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.163–173, 185–187。Unity 6000.3 公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 結論

「Draw Callsが多い」「GPUが重い」だけでは施策を決めない。**CPU RenderThread、Camera/Culling、State Change、GPUのPixel/Pass/帯域幅、Memory**を区別して測る。eBook p.164もプロジェクト固有の計測を前提としている。

## 診断の順番

| 症状 | 見る場所 | 最初の仮説 |
| --- | --- | --- |
| Main/Render Threadが長い | Profiler Rendering、RenderSingleCameraInternal、CullScriptable | Camera数、Renderer数、Culling |
| SetPass Callsが多い | Rendering Statistics、Frame Debugger | Material/Shader Variant切替 |
| Draw Callsが多い | Frame Debugger、Profiler | 同一Mesh/MaterialのInstancing、Submesh、描画パス数 |
| GPUが重い | GPU Profiler、RenderDoc等 | Overdraw、Shadow、PostProcess、帯域幅、Render Scale |
| CopyColor/CopyDepthが多い | Render Graph Viewer、Profiler | Opaque/Depth Texture要求、Renderer Featureの依存 |
| Frameの一部が止まる | CPU Profiler、Graphics API Trace | Shader/PSO初回作成、ストリーミング、メモリ割当 |

## 具体的な調整候補

1. 不要なカメラやCulling Layerを削減。Camera Stackingにより描画ループが増えていないか確認。
2. Main/Additional ShadowのDistance、Cascade、Atlas、ShadowCasterを調整。
3. 使用していないDepth/Opaque Texture・Post-processing・Renderer Featureを無効化し、Pass数とCopy数を確認。
4. SRP Batcherと互換Shader/Variant構成を点検。Draw Call統計だけで効果を判断しない。
5. GPU InstancingやGPU Resident Drawerは対象Mesh/MaterialとPlatform制約が合う場合に比較。
6. Render Scale、HDR Color Format、RT解像度は画質への影響を定量・視覚両方で比較する。

## 実験条件

- Unity完全Version・URP Package・Graphics API・実機モデル・解像度・VSync・Qualityを固定。
- ウォームアップ後、同じカメラ経路で複数フレーム測定し中央値と最大/分位を記録。
- Before/AfterはCPU Main/Render Thread、GPU、SetPass/Draw、RT Memory、Visualの各軸で比較。
- 失敗条件：Visual劣化、Stencil/Shader Variant不一致、ロード時スパイク、別デバイスの退行。

## 関連

[横断的なプロファイリング知識](../../../performance/profiler/index.md) / [CPUスレッド診断](../../../performance/profiler/cpu-thread-diagnostics.md) / [GPU解析](../../../performance/profiler/gpu-profiling.md) / [Profile Analyzer](../../../performance/profiler/profile-analyzer.md)

[品質設定](../core/overview-and-quality.md) / [Render Graph](../pipeline/render-graph.md) / [SRP Batcher](srp-batcher.md)

## 確認範囲

- Source: 上記eBook該当ページ、およびPropertiesに列挙したUnity公式マニュアルを参照。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
