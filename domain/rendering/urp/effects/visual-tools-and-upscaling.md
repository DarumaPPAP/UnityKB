---
title: "Shader Graph・VFX Graph・STP・URP追加表現機能"
type: reference
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - urp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/whats-new/unity6"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/urp-reference/universalrp-asset"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/cameras/urp/change-resolution-scale-urp/stp-upscaler"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/cameras/urp/change-resolution-scale-urp/stp-enable"
tested_editor_versions: []
---

# Shader Graph・VFX Graph・STP・URP追加表現機能

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.82–91, 138–159。Unity 6000.3 公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 対象と整理

eBookでは、技術実装以外のアーティスト向けツールと描画表現も扱う。以下は**検討入口**であり、すべてを有効化するためのチェックリストではない。

| 機能 | 主用途 | 主要な検証観点 |
| --- | --- | --- |
| Shader Graph | HLSLを直接書かずにMaterialや全画面効果を設計 | Shader Variant、GPUコスト、SRP Batcher互換 |
| Fullscreen Shader Graph | 画面全体のポストプロセス | Blit、Depth/Normal、追加Pass、Read/Write依存 |
| Six Way Shader Graph | 6方向のライティング情報を使うSmoke等のVFX表現 | テクスチャメモリ、ライト反応、ターゲットShader対応 |
| VFX Graph | GPU主体の大量Particle表現 | GPU/CPU、Overdraw、対応Platform、Simulation Memory |
| 2D Renderer | 2Dライト、影、スプライト表現 | Universal Rendererとの機能差 |
| SSAO/Decal | 接触感・面へのディテール投影 | Depth/Normalの生成、追加Pass/RT |
| STP | Render Scaleを下げた画像の時空間アップスケール | GPU時間、残像、輪郭、動きの速いオブジェクト |
| HDR Display Output | HDR対応画面への高輝度出力 | Display/API/Format、Tone Mapping、実機 |

## STPの原典と注意

eBook p.156–157はRender Scale 0.25の比較画像を示すが、これは特定シーンの画質比較であり全機種の「品質・性能優位性」を意味しない。時空間手法ではTemporal Historyに由来するゴースト等のアーティファクトも評価する。

## STPの対応条件（Unity 6000.3公式）

- STPはCompute Shaderを使用し、**Shader Model 5.0**が必要。OpenGL ESには対応しない。
- Spatial-Temporal処理にはTAAの前処理が必要で、未選択でもSTPが有効なときは暗黙に有効化される。
- URPでは**Dynamic Resolutionと併用できず**、Render Scaleと組み合わせる。
- Render Scaleが1.0でもSTPは有効で、TAAを適用する。Render Scaleだけで有効・無効を判断しない。

## 実務への落とし込み

- 最初に最終実機とRendering Pathを固定。Graphics API対応を公式マニュアルで別途確認する。
- Shader Graph/VFX Graphを採用しても、Draw Calls・Overdraw・RT Bandwidth・Variant・GPU時間は別途計測する。
- 全画面エフェクトはRenderer Feature/Render Graphの依存関係も計測する。
- 2D RendererはUniversal Rendererとは異なる機能・制約を持つため、3DのRenderer Featureの動作を無条件に転用しない。

## 関連

[Renderer Feature](../pipeline/renderer-features.md) / [Post-processing](post-processing-and-cameras.md) / [URP性能診断](../performance/urp-performance-profiling.md)

## 確認範囲

- Source: 上記eBook該当ページ、およびPropertiesに列挙したUnity公式マニュアルを参照。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
