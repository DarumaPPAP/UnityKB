---
title: "URP描画最適化の診断順序"
type: howto
status: reviewed
render_pipelines:
  - urp
source_checked: 2026-12-23
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/graphics-performance-profiling/in-urp/understand-performance/analyze-your-project"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/graphics-performance-profiling/reduce-draw-calls/optimizing-draw-calls-choose-method"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/view"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/urp-reference/universalrp-asset"
  - "https://zenn.dev/applibot_tech/articles/rendergraph-memory-bandwidth"
  - "https://cyberagentgameentertainment.github.io/UnityPerformanceTuningTips2026/ja/kiyohara-takayuki-1.html"
  - "https://cyberagentgameentertainment.github.io/UnityPerformanceTuningTips2026/ja/zhang-yubing-1.html"
  - "https://docs.unity3d.com/6000.3/Documentation/Manual/urp/render-graph-optimize.html"
tested_editor_versions: []
---

# URP描画最適化の診断順序

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.163–173, 185–187。参照時点のUnity公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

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

## Render Graphの帯域とGPU時間を切り分ける

1. 同じ描画結果を保ったまま、対象版にある場合はRendering Debuggerの `Disable Pass Merging` をオン（マージなし）とオフ（マージ許可）で比較する。これはマージの差を見る比較で、AccessFlags自体の変更効果は別に測る。
2. Render Graph Viewerで意図した境界のマージ、Load / Store、Resolve、Memorylessを確認。Frame Debuggerで実行順を照合し、端末キャプチャで実際のRender PassやEncoderの分割を確認する。Viewerの表示だけで物理転送量は確定しない。
3. 転送量の概算は幅 × 高さ × 画素当たりバイト数 × 転送回数。例えば1920×1080のRGBA8・単一サンプルで全域を1回保存し1回読むと約15.8 MiB。圧縮、タイル内保持、MSAA、Resolveを含まない仮定値。MiB/フレームとGiB/秒を混同しない。
4. 実機でRead / Write帯域、GPU時間、メモリと演算の負荷指標を併記する。CPU側のPass登録コストは別に測る。転送が減っても時間差が試行間のばらつきに収まれば、高速化は未確認とする。

### 公開実測例（UnityKBでの追試なし）

[Applibot・中田氏の計測（2026-09-30）](https://zenn.dev/applibot_tech/articles/rendergraph-memory-bandwidth)。Unity 6000.3.6f1、URP 17.3.0、iPhone 11 Pro Max、Metal、Development Build、GardenのDeferred、出力2054×949、内部1643×759での比較。

| フレーム全体の指標 | マージなし | マージあり |
| --- | ---: | ---: |
| GPU書込帯域 | 5.9312 GiB/s | 4.2861 GiB/s |
| GPU読込帯域 | 6.7162 GiB/s | 5.0329 GiB/s |
| GPU時間 | 10.40 ms | 10.52 ms |

マージありの再取得では10.27 ms。著者はこの条件で時間差を識別できないと報告した。帯域の低下を同率のフレーム時間短縮に換算しない。Forwardや別GPUでの効果は未確認。

[タイルメモリの解説](https://cyberagentgameentertainment.github.io/UnityPerformanceTuningTips2026/ja/kiyohara-takayuki-1.html)と[UnsafePassのEditor比較](https://cyberagentgameentertainment.github.io/UnityPerformanceTuningTips2026/ja/zhang-yubing-1.html)は評価軸が異なる。後者のように反復Blurをまとめる評価では、Graph登録のCPU時間とGPU側の転送・描画を分けて記録する。

## 関連

[横断的なプロファイリング知識](../../../performance/profiler/index.md) / [CPUスレッド診断](../../../performance/profiler/cpu-thread-diagnostics.md) / [GPU解析](../../../performance/profiler/gpu-profiling.md) / [Profile Analyzer](../../../performance/profiler/profile-analyzer.md)

[品質設定](../core/overview-and-quality.md) / [Render Graph](../pipeline/render-graph.md) / [SRP Batcher](srp-batcher.md)

## 確認範囲

- 上記eBookとUnity公式資料を参照。追加の技術記事とAPI資料は2026-12-23に確認。記事の測定は著者によるもので、UnityKBでの追試は行っていない。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
