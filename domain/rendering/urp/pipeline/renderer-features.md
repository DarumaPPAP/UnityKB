---
title: "URP Renderer Featureとカスタム描画パス"
type: howto
status: reviewed
render_pipelines:
  - urp
source_checked: 2026-12-23
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/custom-rendering-pass-workflow-in-urp"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/write-render-pass"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/blit"
  - "https://blog.sge-coretech.com/entry/2025/09/12/122325"
  - "https://blog.sge-coretech.com/entry/2026/01/21/115330"
  - "https://cyberagentgameentertainment.github.io/UnityPerformanceTuningTips2026/ja/zhang-yubing-2.html"
  - "https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@17.3/api/UnityEngine.Rendering.Universal.UniversalResourceData.html"
  - "https://docs.unity3d.com/Packages/com.unity.render-pipelines.core@17.3/api/UnityEngine.Rendering.RenderGraphModule.Util.RenderGraphUtils.html"
tested_editor_versions: []
---

# URP Renderer Featureとカスタム描画パス

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.105–121。参照時点のUnity公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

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
4. 画面全体の単純な処理では、URPの`AddBlitPass`が利用できる構成なら優先的に比較する。汎用のRaster Passを増やす必要があるとは限らない。
5. 最終結果へ到達するOutputを定義し、カメラ/Stack別にPassが何回実行されるか確認する。

## どのBlitを省けるか

Colorを加工する場合、最初に「次に誰が、どのターゲットから読むか」を追う。次の2つは独立した判断になる。

| 省略候補 | 成立条件 | 成立しない場合 |
| --- | --- | --- |
| 効果適用後に元のColorへ戻すコピー | 別出力を `cameraColor` に設定し、後続がその更新先を使って必要な出力まで書く | 元のRTを読む処理や別Cameraへ渡す必要があれば、契約上の出力先に書き戻す |
| 中間Colorから画面へのFinalBlitPass | 最終CameraのカスタムPassが必要な最終処理をすべて行い、直接Back Bufferへ出力できる | URPの最終処理を維持する。途中のPassで出力先を切り替えない |

### Camera Stackで効果が消えるとき

[2025-09-12の事例](https://blog.sge-coretech.com/entry/2025/09/12/122325)では、Stack途中のCameraでPost-processingが無効、またはPost-processing後に処理すると、差し替えた一時出力が次のCameraへ届かない。Post-processing前なら後続のUberPostが共有先へ書く構成もある。対象版でBaseの最終書込先とOverlayの最初の読込先を照合する。単独Camera、Stack途中、最終Cameraを分け、Post-processingの有無と注入位置を変えて確認する。記事の分岐条件をそのまま全版に固定しない。

### 最終出力をカスタムPassが担うとき

[2026年版の最終出力解説](https://cyberagentgameentertainment.github.io/UnityPerformanceTuningTips2026/ja/zhang-yubing-2.html)に沿って、まずUberPost、FinalPost、FinalBlitPassのどれが出力しているかを確認する。FXAA、アップスケール、シャープニング等の処理が残る場合がある。既に最終出力が統合されていれば、削減対象の独立コピーはない。

URP 17.3の[公式API](https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@17.3/api/UnityEngine.Rendering.Universal.UniversalResourceData.html)では、入力を確保し、Back Bufferへの描画を記録した**後**に `SwitchActiveTexturesToBackbuffer()` を呼ぶ。これは参照先を切り替える操作で、コピー自体は実行しない。以後のactive ColorとDepthが両方変わる。後段のサンプリング、キャプチャ、Y反転、色空間変換、Viewport、HDR出力、Overlay UI合成を満たせない場合は省略しない。

### Unity 6.3のAPIを使う前に

[6000.3.2f1での報告](https://blog.sge-coretech.com/entry/2026/01/21/115330)と[Core RP 17.3のAPI](https://docs.unity3d.com/Packages/com.unity.render-pipelines.core@17.3/api/UnityEngine.Rendering.RenderGraphModule.Util.RenderGraphUtils.html)を照合。対応するAddBlitPass / AddCopyPassで `returnBuilder: true` を使う場合、追加の依存を宣言してBuilderを閉じる。記事では等倍・オフセットなし・単一スライス／Mipの単純転送で、寸法・MSAA等が適合するとCopy経路へ変わる例がある。Materialによる加工まで同じ扱いにしない。古いAndroid端末での表示異常の報告は、対象端末で通常Rasterとの比較が必要な事例として扱う。

`UNITY_6000_0_OR_NEWER` だけではこれらのAPIの存在を判定できない。6.0を含む共通実装では、対応範囲の全Packageで使える経路を優先する。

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

- 上記eBookとUnity公式資料を参照。追加の技術記事とAPI資料は2026-12-23に確認。記事の測定は著者によるもので、UnityKBでの追試は行っていない。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
