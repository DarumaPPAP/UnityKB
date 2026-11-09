---
title: "Variable Rate Shading（VRS）"
type: explanation
status: draft
source_checked: 2026-11-09
tags:
  - rendering
  - variable-rate-shading
  - urp
sources:
  - https://github.com/Unity-Technologies/shading-rate-demo
  - https://docs.unity.cn/6000.7/Documentation/Manual/urp/variable-rate-shading-implementation.html
  - https://docs.unity.cn/6000.5/Documentation/Manual/urp/variable-rate-shading-introduction.html
---

# Variable Rate Shading（VRS）

## 概要

Variable Rate Shading（Fragment Shading Rate）は、画面領域ごとのFragment/Pixel Shaderの評価頻度を変える仕組み。全ピクセルで常に同じ頻度でシェーディングする代わりに、対応するGPU・Graphics APIで特定領域のシェーディング計算回数を減らせる。**Rasterizationの解像度やGeometryの描画回数が直接減るわけではない。**

アルゴリズム・API・プラットフォームの一般的な説明と、同梱するUnity公式Demoの**実装条件**は分けて扱う。

## 仕組み（Unity URPの実装例）

1. 対象デバイスでImage-based VRSが使えるか確認する（例：`ShadingRateInfo.supportsPerImageTile`）。
2. 領域ごとのShading Rateを色で表現するColor Maskを作る。例えば1×1、2×2、4×4にそれぞれ異なる色を割り当てる。対応する実際のRateはLookup Tableとハードウェア条件による。
3. デバイスごとのTile Sizeに合わせてMaskとShading Rate Image（SRI）を確保し、`Vrs.ColorMaskTextureToShadingRateImage`で変換する。
4. 対象Render Graph Passで`SetShadingRateImageAttachment`を使用し、必要に応じて`SetShadingRateCombiner`を指定する。
5. Frame DebuggerやGPU計測で適用結果・描画品質・負荷を確認する。

対象APIの詳細は[Unity公式実装ガイド](https://docs.unity.cn/6000.7/Documentation/Manual/urp/variable-rate-shading-implementation.html)を参照する。Unity 6のリリース系統ごとに実装API・サポート状況を再確認すること。

## 参考Source Code

- **原典**：[Unity-Technologies/shading-rate-demo](https://github.com/Unity-Technologies/shading-rate-demo)
- **固定Revision**：[`ebde504c328f7cf4668f10460c19d9aab82ce8da`](https://github.com/Unity-Technologies/shading-rate-demo/tree/ebde504c328f7cf4668f10460c19d9aab82ce8da)
- **原典の実行環境**：Unity **6000.1.4f1**、URP Package **17.1.0**（`ProjectVersion.txt`と`manifest.json`で確認）
- **収録目的**：VRS生成とRender Passへの適用方法を学ぶためのReference Source。**単独で実行できるUnity Projectではない。**
- **詳細な依存・ライセンス・検証状態**：`source/shading-rate-demo/source-info.yaml`

| ファイル | 役割 |
| --- | --- |
| [ShadingRateFeature.cs](source/shading-rate-demo/Assets/ShadingRate/ShadingRateFeature.cs) | Render GraphでColor MaskとSRIを生成し、`ContextItem`で公開する |
| [GenerateVRS.shadergraph](source/shading-rate-demo/Assets/Resources/Shaders/GenerateVRS.shadergraph) | Motion VectorとUI Textureなどを用いたShading Rate Color Mask生成の参考 |
| [DebugVRS.shader](source/shading-rate-demo/Assets/Resources/Shaders/DebugVRS.shader) | Mask表示用デバッグShader |
| [VolumetricFogRendererFeature.cs](source/shading-rate-demo/Assets/ShadingRate/Volumetrics/VolumetricFogRendererFeature.cs) | Volumetric PassへSRIを設定する側の実装 |

上記4ファイルと対応する`.meta`を**上流の内容のまま**保持する。GPU上の実行可能な最小セットではない。オリジナルのScene、Renderer Asset、Volume Component、Material、Texture、Fog Shader Graph等は含まれていない。C#をUnityへ直接コピーしても、欠けている依存のためそのままCompile・動作できるとは限らない。

## 適用条件・注意点

- **Platform**：Unityの公式解説ではDX12対応Windows、VulkanのFragment Shading Rate対応Android、PS5、Xbox Series X|Sなどが挙げられる。その他の機種での動作を類推しない。特にSwitch、Switch 2、PS4への適用は個別確認が必要。
- **Pipeline**：登録コードはURP Render Graphを前提とする。汎用VRSの知識と、本DemoのRenderer Feature固有の実装を混同しない。
- **GPU負荷**：シェーディング計算が支配的な場合に効果が期待できる。一方、CPUのDraw/SetPass、Geometry、Bandwidthなど別のボトルネックが主因なら改善は限定的。
- **画像品質**：細線、輪郭、文字、低速域の中心被写体では粗いShading Rateが目立つ可能性がある。
- **出典の測定値**：上流READMEにはRTX 3080 Ti Laptopで、Volumetrics GPU Timeが1×1時約6.3ms、4×4時約0.5ms、Motion-based時約2.7msと記載されている。ただし計測条件の網羅性や別GPUへの再現性は未確認であり、UnityKB側の実測ではない。

既存の関連知識：[URP Render Graph](../../urp/pipeline/render-graph.md)、[Renderer Feature](../../urp/pipeline/renderer-features.md)。

## 検証・採用判断

| 検証項目 | 状態 |
| --- | --- |
| 上流Source Revision特定 | 確認済み（Git Commit固定） |
| 上流Sourceの静的確認 | 対象実装の存在と参照関係を確認 |
| ファイル内容と上流Git Blobの一致 | 取込後に確認 |
| Unity Compile / Editor / Player | 未実施 |
| 対象実機でのVRS対応確認 | 未実施 |
| Frame Debugger / GPU Profiler比較 | 未実施 |
| あなたによる正式採用 | 未承認（draft） |

評価時は、対象Render Passで**GPU Time、Frame GPU Time、画像品質、VRS生成/変換Passの追加コスト**を同一条件で比較する。全Frameの改善量と、VRSを適用したPass単体の改善量を分ける。
