---
title: "URP Renderer Featureとカスタム描画パス"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - urp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/custom-rendering-pass-workflow-in-urp"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/write-render-pass"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/blit"
tested_editor_versions: []
---

# URP Renderer Featureとカスタム描画パス

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.105–121。Unity 6000.3 公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 結論

Renderer FeatureはUniversal Rendererへ描画処理を注入する拡張点。通常のC# UpdateやCamera.onRenderImageの代替ではない。**Renderer FeatureでPassを所有し、ScriptableRenderPassで対象フレームのResourcesを宣言**する。

## 実装責務

| 部分 | 責務 |
| --- | --- |
| ScriptableRendererFeature | Inspector設定の保持、Pass生成・廃棄、カメラごとのEnqueue |
| ScriptableRenderPass | Injection Pointの指定、RecordRenderGraph内でのResources宣言 |
| Shader / Material | 各Passの画素計算・ステンシル・ブレンドなど |
| Render Graph Viewer | 注入・マージ・削除されたPassを可視化 |

## 最小手順

1. Built-inのRender Objects Featureで目的が満たせないか先に検討する。
2. Renderer FeatureとPassを作り、AddRenderPassesでEnqueueする。URPはカメラごとにこの処理を呼ぶ。
3. RecordRenderGraphでCameraのResourceを取得し、ReadとWriteを明示してPassを登録する。
4. 画面全体の単純な処理ならUnity 6000.3のAddBlitPassを優先的に比較する。汎用のRaster Passを増やす必要があるとは限らない。
5. 最終結果へ到達するOutputを定義し、カメラ/Stack別にPassが何回実行されるか確認する。

## 設計上の失敗例

- 同じColor Bufferを読みながら同時に書き込む。
- Camera Depth / Opaque Textureを要求していないのに利用する。
- 全CameraでPassを無条件に実行して不要な二重処理を作る。
- Previewのためだけに常時AllowPassCulling(false)を指定する。
- 同じ効果を大量のFeatureで実装してRTコピー・Shader Variantを増やす。

## 検証

Frame Debuggerで対象のLightMode/Material/Pass順、Render Graph Viewerでパスマージ、ProfilerでRenderThreadとGPU時間、GPUキャプチャでBandwidth/Overdrawを比較。

## 関連

[Render Graph](render-graph.md) / [カスタムシェーダー](../shaders/custom-shaders.md) / [Post-processing](../effects/post-processing-and-cameras.md)

## 確認範囲

- Source: 上記eBook該当ページ、およびPropertiesに列挙したUnity公式マニュアルを参照。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
