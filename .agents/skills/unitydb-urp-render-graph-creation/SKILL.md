---
name: unitydb-urp-render-graph-creation
description: Unity 6以降のURPで、Render Graph（RenderGraph）対応のRenderFeature（ScriptableRendererFeature）やScriptableRenderPassを新規設計・実装するときに使う。新しいポストエフェクト、画面合成、特定Layerの描画、マスク生成、独自のRaster・Compute処理、既存Featureへの新規Pass追加が対象。旧Execute等の移行はunitydb-urp-render-graph-migrationを使う。
---

# URPのRender Graph対応機能を新規作成する

新規作成では描画結果と消費先から必要なPassを決める。実装依頼なら実際に使えるSourceと組込方法まで用意する。設計・調査のみなら実装に進まない。

[UnityKB編集ガイド](../../../AGENTS.md)と[開発規約索引](../../../development/README.md)から新規設計、C#、コメント、Shader、Reviewに該当する本文を読み、Project規約と既存Sourceを確認する。[Rendering規約](../../../development/rendering-standards.md)、[URP規約](../../../development/shader-performance/unity-urp-policy.md)、[Renderer Feature](../../../domain/rendering/urp/pipeline/renderer-features.md)、[Render Graph](../../../domain/rendering/urp/pipeline/render-graph.md)を判断に使う。

## 1. 作成範囲と描画結果を決める

- ProjectVersion.txt、Packagesのmanifest・lockと実PackageからUnity、URP、Core RPの版と利用可能なAPIを確認。対象のGraphics API・端末、Quality、RP Asset、Renderer Data、描画方式、Render Graphの有効状態を確認する。設定を無断で変更しない。
- Unity 6以降の新規実装ではRecordRenderGraphを使う。旧版対応の要求がなければ旧Execute、Compatibility Mode用の処理、空のバージョン分岐を生成しない。既存処理を移植する部分だけは[移行手順](../unitydb-urp-render-graph-migration/SKILL.md)に従う。既存FeatureにPassを足すだけなら所有者を増やさない。
- 何を、どのCameraで、どの段階の画像に、どの順で反映するかを決める。Base / Overlay別かStack全体で一度か、Scene ViewやPreviewも対象かを要求から判断する。無効時の出力と、正しく描画されたと判断できる比較条件を決める。
- 実装前に、必要な型、責務、配置、依存と所有者を簡潔に整理する。各Passの注入位置、入力元、書込先、次の読取先を追う。既存のDepth・Normals等を再利用できるか確認する。

## 2. 描画方式を選ぶ

独自実装の指定がなければ、標準のFull Screen PassやRender Objectsで要件を満たすか確認する。専用Featureの作成を依頼された場合はその範囲で実装する。

| やりたいこと | 選択と確認事項 |
| --- | --- |
| 元の色を読まずに上描きする | Raster Passで対象Attachmentに描く。合成に既存色が必要なら保持する。無条件にColorコピーを挟まない。 |
| 現在の画面を加工する | Shaderの入力、UV、Material、Pass番号が合えば別出力へのAddBlitPassを検討。独自の依存や描画状態が必要ならRaster Passを使う。 |
| 特定のオブジェクトを描く | CameraのCulling結果、ShaderTagId、Layer、Queue、Sorting、深度条件からRendererListを作る。UseRendererListで宣言し、DrawRendererListで描く。 |
| マスク等の中間結果を合成する | 生成先と合成側の読取りを接続する。別Passが必要な理由を確認し、結果を使わないときは生成も省く。 |
| Computeで処理する | AddComputePassでTexture・Buffer依存を宣言。書込形式、ランダム書込対応、カーネルのグループサイズ、端数領域の境界処理を確認する。 |

例として、深度の近傍差だけで輪郭を求めて固定色をBlendするなら、深度をサンプルしColorへ直接合成できるか調べる。近傍の画面色も読むなら入力Colorと出力を分ける。どちらも近傍参照を同一画素専用のInput Attachmentに置き換えない。

## 3. FeatureとPassを実装する

1. **Featureの寿命**　必要な設定と参照を保持し、CreateでPassと所有リソースを初期化する。再シリアライズによる再呼出で重複生成やリークが起きないようにする。Disposeでは自分が生成したMaterialや外部確保したBuffer等を解放し、割り当てられた共有Assetは破棄しない。
2. **登録**　AddRenderPassesでCamera・有効条件を評価し、決めたrenderPassEventで必要なPassだけをEnqueueする。毎Cameraの登録処理で永続リソースを作り直さない。Depth・Normals等は対象版のConfigureInput等で必要な入力だけ要求し、注入時点で取得できるか確認する。
3. **記録**　RecordRenderGraphで当該CameraのUniversalResourceData等を取得する。現在のColorとOpaque Texture、Depth Attachmentとサンプル用Depthを区別する。Back Bufferを直接サンプルせず、必要なら対象版で読み取れる中間Colorを確保する。処理を黙ってスキップしない。
4. **依存**　RasterではUseTexture、UseBuffer、SetRenderAttachment、SetRenderAttachmentDepth等で実際のアクセスを宣言する。部分描画、clip、Viewport、ColorMask、Blend、深度テストで旧内容が必要ならWriteAllを使わない。出力の寸法、形式、MSAA、XRスライス、動的解像度、ClearとResolveを用途に合わせる。
5. **実行**　独自PassではPassDataに必要な値を渡し、SetRenderFuncの実行時にコマンドを発行する。記録後の共有Materialやフィールド変更で先の描画が変わらないようにする。Shaderが必要なら既存の入力契約を確認し、不足するShader処理も実装する。不要なVolume、Manager、デバッグ用Passは追加しない。
6. **出力と寿命**　Graph内の一時TextureHandleを次のCameraやフレームへ保持しない。複数PassではローカルのハンドルやFrame Dataを使い、消費側の依存も宣言する。履歴が必要な場合だけ外部所有リソースをImportし、再確保と解放を管理する。

## 4. 出力の欠落と不要な転送を点検する

- 後続が新出力を参照するならcameraColorの差し替えを検討する。Stack途中などで次Cameraが元のRTを読む場合は必要な書戻しを残す。最終画面へのFinalBlitは別に判断し、色変換やUI合成を無断で省かない。
- 同一画素の読取りだけなら、Shaderと対象APIが対応するときにSetInputAttachmentを比較する。Unsafeやカリング無効化で未接続の出力を隠さない。外部への副作用が必要なら依存宣言と採用理由を確認する。
- 特定のURP / Core RP版でしか使えないAPIをUnity 6全体に仮定しない。対象外の版への互換処理を予防的に増やさない。

## 5. 組み込みと検証

- 許可された範囲で対象Renderer Dataに組み込み、重複登録を避ける。Sourceのみの依頼やProjectにアクセスできない場合は、追加先、Feature名、参照するShader / Material、必要な設定と確認手順を示す。
- 既存ChecklistでSourceを見直し、利用可能なCompile・Testを実施する。効果の有効・無効、対象外Camera、必要に応じStack、解像度変更、MSAA、XR、Playerで比較する。
- Frame Debuggerで対象・順序・回数・描画結果、Render Graph Viewerで消費先、カリング、マージ分断理由、Load / Store、追加のCopy・Resolveを点検する。[性能診断](../../../domain/rendering/urp/performance/urp-performance-profiling.md)に沿ってCPU、GPU時間、帯域を分けて評価する。
- 作成物、方式の理由、組込状態、確認結果、未検証事項を返す。静的確認だけで描画成功や高速化を断定しない。

## Unity公式資料（2026-12-23確認）

[Featureのライフサイクル](https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@17.0/api/UnityEngine.Rendering.Universal.ScriptableRendererFeature.html) / [Full Screen Pass](https://docs.unity3d.com/6000.0/Documentation/Manual/urp/renderer-features/renderer-feature-full-screen-pass.html) / [Passの記録](https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/write-render-pass) / [描画対象の選択](https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/draw-objects-in-a-pass) / [最適化](https://docs.unity3d.com/6000.3/Documentation/Manual/urp/render-graph-optimize.html)
