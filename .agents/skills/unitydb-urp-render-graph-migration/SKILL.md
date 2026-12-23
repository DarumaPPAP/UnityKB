---
name: unitydb-urp-render-graph-migration
description: Unity URPの既存RenderFeature（ScriptableRendererFeature）とScriptableRenderPassをUnity 6以降のRenderGraph（Render Graph）に移行するときに使う。Execute、OnCameraSetup、CommandBuffer、Blit、DrawRenderers等の旧実装を残し、UNITY_6000_0_OR_NEWERでRecordRenderGraphと旧版処理を切り替える。移行済みコードの互換性レビューにも使う。
---

# URPの旧描画パスをRender Graphへ移行する

同じRenderer FeatureとPassのまま、Unity 6以降ではRender Graph、旧版では既存処理を使う。改修依頼では対象Sourceを変更して検証する。調査・Reviewのみなら差分案と確認結果までに留める。

[UnityKB編集ガイド](../../../AGENTS.md)と[開発規約索引](../../../development/README.md)に従い、対象Projectの規約、既存Source、該当するC#規約・Checklistを読む。[Rendering規約](../../../development/rendering-standards.md)、[URP規約](../../../development/shader-performance/unity-urp-policy.md)、[Renderer Feature](../../../domain/rendering/urp/pipeline/renderer-features.md)、[Render Graph](../../../domain/rendering/urp/pipeline/render-graph.md)を判断に使う。

## 1. 旧処理の入出力を確定する

- ProjectVersion.txt、Packagesのmanifest・lock、実際のURP / Core RPのSourceから対象版と利用可能なAPIを確認する。旧版は元の対応範囲を維持する。Graphics API、Renderer Data、使用中のRP Asset、Render Graphの有効状態を確認する。
- Featureの生成・登録・破棄からPass、参照Shader、後続の利用箇所まで追う。Passごとに実行条件、renderPassEvent、登録順、入力、出力と消費先、Clear・Load・Store、作成者と解放者を対応付ける。Camera種別、Base / Overlay、Volume判定、MaterialのPass番号を保持する。
- 既存の条件コンパイルと部分移行を調べる。既に対応済みの箇所を二重化しない。独立ファイルや共通基底にある旧APIの参照元も確認する。

## 2. 版ごとに実装を分離する

対応する処理は次の順で囲む。下記は配置例。納品時は実際の新旧実装を入れる。

```csharp
#if UNITY_6000_0_OR_NEWER
// Unity 6以降で使うRecordRenderGraphと専用処理を配置する。
#else
// 既存のExecuteなど、旧版で使う関数を本体ごと残す。
#endif
```

- 旧関数は宣言、属性、コメント、本体を保ったまま `#else` 側へ置く。削除、空実装化、コメントアウト、別名への変更を行わない。既存のさらに古い版向け分岐はその中に残す。
- `using UnityEngine.Rendering.RenderGraphModule;` など片側専用の参照も該当側に限定する。片側しか必要ない宣言に空の分岐は作らない。型、フィールド、引数、生成、呼出元、解放まで各版で参照が閉じるようにする。
- Featureの設定、シリアライズ名、型名、既存Asset参照、共通の `Create`・`AddRenderPasses`・`EnqueuePass`・`Dispose` は維持する。共通関数内でAPIが変わる場合は差がある処理だけ分岐する。旧版の `SetupRenderPasses` 等でカメラターゲットを渡す処理を新経路から切り離す。登録は元の条件・回数を守る。
- このシンボルはEditor版で決まる。Unity 6のCompatibility Modeでも新側がコンパイルされる。旧経路への自動切替はない。Render Graph無効時は影響を報告し、設定を無断変更しない。Unity 6.3ではCompatibility Modeのコードが既定で除外される。

## 3. 旧関数の役割を新経路で再現する

Passで `RecordRenderGraph(RenderGraph renderGraph, ContextContainer frameData)` をoverrideする。記録時に必要なFrame Dataを取得し、依存関係を宣言する。実行時のコマンドは専用のヘルパーまたは `SetRenderFunc` のコールバックで発行する。旧 `Execute` の直接呼出やコマンドバッファの二重実行を避ける。

| 旧処理 | 新経路での対応 |
| --- | --- |
| OnCameraSetup / Configure / ConfigureTarget / ConfigureClear | UniversalResourceData等からそのCameraのリソースを取得。出力の形式、サイズ、MSAA、深度、クリア値、既存内容の保持を再現する。 |
| カメラカラーを加工するBlit | Shaderの入力名、UV、Material、Passが合えば別出力へのAddBlitPassを使う。出力を後続が参照するcameraColor等へ接続する。元のターゲットへ戻す必要がある場合だけ書き戻す。 |
| DrawRenderers | 既存のCulling結果、ShaderTagId、Layer、Queue、Sorting、Override Material、RenderStateを引き継ぎ、RendererListを生成。UseRendererListで宣言しDrawRendererListで描画する。 |
| 独自の描画・Compute | AddRasterRenderPassまたはAddComputePassを選ぶ。サンプル入力はUseTexture、BufferはUseBuffer、Rasterの出力はSetRenderAttachmentと必要なSetRenderAttachmentDepthで実際のアクセスを宣言する。 |
| 一時RT / OnCameraCleanup | フレーム内の一時出力はGraph管理に移す。履歴など外部所有のリソースは必要時にImportし、元の所有者が解放する。旧版の確保・解放は対で残す。 |

### 誤変換を防ぐ確認

- **入力の意味**　現在のColorとOpaque Texture、深度Attachmentとサンプル用Depthを区別する。必要なDepth・Normals等はURPへの入力要求とGraph内の読み取り宣言を両方確認する。注入時点で取得できるか確かめる。
- **画面の読み書き**　同じテクスチャを通常のサンプル入力と描画出力に同時指定しない。Back Bufferをサンプルする構成なら、対象版で読める中間Colorを用意する。単純な早期returnで効果を欠落させない。読み取り不要の上描きには余計なコピーを加えない。
- **遅延実行**　Camera・Passごとの値をPassData等に渡す。記録後の共有Materialやフィールドの変更で先に登録した描画の値が上書きされないようにする。TextureHandleを次フレームへ持ち越さない。
- **外部への出力**　Global Textureを公開する場合は、対象版で利用できる公開APIと後続の読取宣言を確認する。未接続の出力を一律の `AllowPassCulling(false)` で隠さない。Unsafe Passやグローバル状態変更は採用理由と影響を示す。
- **互換性**　Shaderの入力名、Keyword、LightMode、Blend、Depth / Stencilの契約を維持する。旧Blitの入力と新APIが一致しない場合は既存Shaderへの受け渡しを確認し、移行だけを理由に公開契約を変えない。

### 変換結果を旧処理と照合する

下表は該当する処理にだけ適用する。まず等価な経路を成立させる。移行依頼だけで最終出力の置換やShader変更を追加しない。

| 旧処理の特徴 | 新経路で確認すること |
| --- | --- |
| マスク生成と合成など複数Pass | 同じ記録内ならローカルのハンドル、独立したPass間なら必要に応じFrame DataのContextItemを使う。Resetと生成側が実行されない場合を確認。コンテナに渡しただけで済ませず消費側のReadも宣言する。Global名の契約がある場合は公開と使用を両方追う。 |
| 部分描画・Blend・深度判定 | 未描画領域と既存値への依存を調べる。全画面描画でもclip、Viewport、ColorMask等で旧内容が必要ならWriteAllを使わない。Clearと保持の違いを維持する。 |
| 直前の色を読む | 現在画素だけで入力番号・解像度・MSAAとShader契約が合う場合に限りInput Attachmentを検討。近傍参照、Blur、拡縮では通常のサンプル入力を維持する。 |
| 戻しBlitを省く | cameraColor差替え後の読み手を追う。Stack途中でPost-processingなし、またはその後に注入する場合は特に次Cameraへの引継ぎを確認。元のRTが必要なら書戻しを残す。 |
| 最終画面出力 | 戻しBlitとFinalBlitを別々に扱う。最終Camera、後続のColor・Depth利用、Y反転、sRGB、Viewport、HDR・UIを確認。直接出力する場合のみ、描画を記録してから対応版のSwitchActiveTexturesToBackbufferを使う。 |
| Unsafeが必要な区間 | SetRenderTargetだけでは依存が伝わらない。出力を含むTexture・Bufferのアクセスと切替ごとのLoad / Store・Resolveを確認。反復処理の一括化はCPU測定を根拠とし、GPU側の退行も調べる。 |

対象版のAPIは[出力先の判断](../../../domain/rendering/urp/pipeline/renderer-features.md)とPackage実体で確認する。URP / Core RP 17.3で利用できるBack Buffer切替やreturnBuilderを、Unity 6全体の分岐内で無条件に呼ばない。6.0も対象なら両方で成立する実装を選ぶ。旧版用の `#else` をUnity 6内のAPI差の吸収に流用しない。

## 4. 両経路を検証する

1. 変更前と旧版側の関数を対比し、欠落・挙動差を確認する。各分岐を展開し、専用名前空間や型の漏れ、未定義参照、二重登録、確保と解放の不一致を調べる。
2. 利用できる旧版とUnity 6以降の各Editor・対応PackageでCompileと既存Testを行う。新側はRender Graph有効で実行する。手動でシンボルを切り替えた静的確認と実際の各版でのCompileを区別する。
3. 同じScene、Camera、解像度、Qualityで移行前後の見た目とFeature無効時を比較する。Frame Debuggerで対象・順序・回数、Render Graph Viewerで依存、出力、カリング、余分なCopy・Resolveを確認する。該当する場合はCamera Stack、XR、MSAA、動的解像度、Playerも確認する。
4. 複数Passなら生成側の有効・無効、StackならBaseとOverlayの境界、部分描画なら未描画領域を比較する。マージが切れたらViewerのPass Break ReasoningとLoad / Storeを確認。最適化の評価は[帯域とGPU時間の切り分け](../../../domain/rendering/urp/performance/urp-performance-profiling.md)に従う。
5. 変更箇所、残した旧関数、旧処理と新Passの対応、版別の検証結果と未検証事項を報告する。実測なしに性能改善を断定しない。

## Unity公式資料（2026-12-23確認）

[バージョンシンボル](https://docs.unity3d.com/6000.0/Documentation/Manual/scripting-symbol-reference.html) / [URP 17のScriptableRenderPass](https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@17.0/api/UnityEngine.Rendering.Universal.ScriptableRenderPass.html) / [Pass登録](https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/write-render-pass) / [Blit](https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/blit) / [RendererList](https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/draw-objects-in-a-pass) / [Unity 6.3移行ガイド](https://docs.unity.com/en-us/engine/6000.3/manual/upgrade-guides/upgrade-guide-unity63)
