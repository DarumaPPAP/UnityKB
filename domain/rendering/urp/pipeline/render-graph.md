---
title: "URP Render Graphのリソース契約とパス設計"
type: explanation
status: reviewed
render_pipelines:
  - urp
source_checked: 2026-12-23
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/write-render-pass"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/blit"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/view"
  - "https://blog.sge-coretech.com/entry/2024/06/04/171757"
  - "https://blog.sge-coretech.com/entry/2024/09/11/105032"
  - "https://blog.sge-coretech.com/entry/2024/10/16/183856"
  - "https://blog.sge-coretech.com/entry/2025/02/21/165851"
  - "https://blog.sge-coretech.com/entry/2025/05/07/142406"
  - "https://cyberagentgameentertainment.github.io/UnityPerformanceTuningTips2026/ja/kiyohara-takayuki-1.html"
  - "https://cyberagentgameentertainment.github.io/UnityPerformanceTuningTips2026/ja/zhang-yubing-1.html"
  - "https://docs.unity3d.com/Packages/com.unity.render-pipelines.core@17.0/api/UnityEngine.Rendering.RenderGraphModule.AccessFlags.html"
  - "https://docs.unity3d.com/Packages/com.unity.render-pipelines.core@17.3/api/UnityEngine.Rendering.ContextContainer.html"
  - "https://docs.unity3d.com/Packages/com.unity.render-pipelines.core@17.3/api/UnityEngine.Rendering.RenderGraphModule.IRasterRenderGraphBuilder.html"
  - "https://docs.unity3d.com/Packages/com.unity.render-pipelines.core@17.3/api/UnityEngine.Rendering.RenderGraphModule.IBaseRenderGraphBuilder.html"
  - "https://docs.unity3d.com/6000.3/Documentation/Manual/urp/render-graph-unsafe-pass.html"
  - "https://docs.unity3d.com/6000.3/Documentation/Manual/urp/render-graph-optimize.html"
tested_editor_versions: []
---

# URP Render Graphのリソース契約とパス設計

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.109–120。参照時点のUnity公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 結論

Render Graphは単なるCommandBufferの置き換えではない。**各パスのRead/Write・Attachment・寿命を宣言することで、不要パスのカリング、リソース再利用、パスマージを可能にする仕組み**。Render Graph対応経路では`RecordRenderGraph`でリソースとパスを宣言し、実行コールバック内で描画コマンドを記録する。

## データの流れ

1. **Record（設定）**: RenderGraphにRaster/Compute等のPassを登録。入力と出力をTextureHandle等で宣言する。
2. **Compile（最適化）**: 参照されないPassの除去、Resource Lifetime計算、依存関係・実行順の確定。
3. **Execute（実行）**: 実際のGraphics Commandを録画・実行する。

TextureHandleは**現在のGraph/Frameに限って有効**。フィールドに保持して次フレームへ使い回さない。

## APIの役割

| 要素 | 役割 |
| --- | --- |
| ScriptableRenderPass.RecordRenderGraph | Passと依存Resourcesの登録 |
| ContextContainer / UniversalResourceData | 当該Camera FrameのColor/Depth等を取得 |
| builder.UseTexture(handle, ...) | テクスチャをRead等の用途で宣言 |
| builder.SetRenderAttachment(handle, 0) | Raster Passの書込先Attachmentを宣言 |
| builder.SetRenderFunc | Pass実行時のコマンド生成を登録 |
| RenderGraph.AddBlitPass | Source→DestinationのBlit Passを簡潔に追加 |

## Pass間で値を渡す場所と依存宣言

Record時には描画結果がまだない。後続のPassに渡すのは、どのリソースを使うかを表すハンドル。**値を渡す処理と、Graphに読み書きを知らせる処理は両方必要**。例えばマスク生成後に合成するなら、マスクを出力Attachmentとして登録し、合成側でも入力として宣言する。これでGraphが寿命と実行順を追える。

| 利用範囲 | 受け渡し方 | 失敗を避ける確認 |
| --- | --- | --- |
| 1つのPassの記録から実行まで | PassDataにハンドル、設定値、描画対象を格納 | 共有Materialへの参照だけでは値が固定されない。複数回記録したときの上書きを点検 |
| 同じ記録処理内の複数Pass | ローカルのハンドルを次のPassへ渡す | 使用側でもUseTexture等を宣言。単純な直列処理に共有コンテナは不要 |
| 同じCameraの独立したPass間 | Frame DataのContextItemに格納。Resetで前回の値を無効化 | 同じ型の重複Createを避ける。生成側が条件付きなら、消費側で項目の有無と今回の出力の有効性を確認 |
| 後続の複数Shaderが既存のGlobal名で参照 | SetGlobalTextureAfterPassで公開し、利用側は対象版のUseGlobalTexture等で依存を宣言 | 公開前には読めない。全Globalの一括指定は不要な依存や寿命延長を招き得る |
| Cameraやフレームをまたぐ履歴 | 所有者が維持する外部RTHandle等を各GraphへImport | サイズ変更、初回無効化、解放を所有者が管理。Graph内の一時ハンドルを保持しない |

## タイルメモリへの転送を減らす条件

タイル方式のGPUでは、同一Native Render Pass内で結果を消費できれば、外部メモリへの退避と再読込を省ける場合がある。次の順で調べる。

1. **古い内容が必要か**。Rasterの `Write` は部分書込みも含む。`WriteAll` は旧内容を捨てて対象全体を更新できる場合だけ使う。全画面三角形でも、部分Viewport、Scissor、clip、深度テスト、ColorMask、宛先依存Blendがあれば保持が必要になり得る。必要な読取りを宣言し、未描画領域の初期値が必要ならClearを維持する。フラグは利用の申告であり、実際のLoad / Storeは後続利用やImport条件にも依存する。
2. **どの画素を読むか**。同じ位置の色変換なら別出力と `SetInputAttachment` を検討。Shaderのフレームバッファ入力番号をC#と合わせ、解像度・MSAAとサンプルの扱いを照合する。隣接画素を読む輪郭抽出やBlur、拡縮、任意UV参照は通常のサンプリングを使う。非対応環境で表示できても、タイル内で読めた証拠にはならない。
3. **どこでマージが切れるか**。ViewerのPass Break Reasoningから、Rasterの隣接、途中のCompute / Unsafe、Attachmentの寸法・スライス・サンプル数、Depthの同一性、MRT構成と上限、前段出力の通常サンプリングを確認。制約は版とAPIに依存する。マージ目的で解像度や合成順を変えない。
4. **結果をどこまで保持するか**。以前の内容が不要で、利用が1つのNative Render Pass内で終わり、外に保存不要な一時AttachmentはMemoryless候補。後段の通常サンプル、履歴、Readbackがあれば再評価する。MSAAではResolve結果の利用とマルチサンプル本体の保存を区別する。

## Unsafe Passを選ぶ判断

通常はRaster / Computeを使う。生のCommandBufferを必要とする既存APIや、相互にマージできない反復処理でGraph登録のCPU負荷が実測された場合は、対象区間に限りUnsafeと比較する。後者の例は2枚のRTを交互に読むBlur。登録数を減らしてもGPUでの描画回数は自動的には減らない。

Unsafeでも出力を含むTexture・Buffer依存を宣言する。実行時のSetRenderTargetだけではGraphに伝わらない。各切替でLoad / Store・Resolveを決め、次の反復で読む結果を破棄しない。途中結果の可視性、カリング・マージ機会、GPU帯域とCPU時間を併せて比較する。

## 追加資料の適用範囲

- CORETECH連載の[基本機能](https://blog.sge-coretech.com/entry/2024/06/04/171757)・[Pass構築](https://blog.sge-coretech.com/entry/2024/09/11/105032)・[データ受け渡し](https://blog.sge-coretech.com/entry/2024/10/16/183856)は順に6000.0.4f1、9f1、19f1の事例。旧版の設定手順やWindowsのMSAAに関する当時の観測を全版の制約にしない。
- [FrameBufferFetch](https://blog.sge-coretech.com/entry/2025/02/21/165851)は6000.0.38f1、[Native Render Pass](https://blog.sge-coretech.com/entry/2025/05/07/142406)は6000.0.44f1での解説。2026年版の[タイルメモリ](https://cyberagentgameentertainment.github.io/UnityPerformanceTuningTips2026/ja/kiyohara-takayuki-1.html)と[UnsafePass](https://cyberagentgameentertainment.github.io/UnityPerformanceTuningTips2026/ja/zhang-yubing-1.html)も参照。記事中のEditorでのCPU測定値をPlayerの固定費として使わない。

## 失敗条件

- 通常のRaster Passで同じテクスチャをサンプル入力と描画出力に同時指定しない。必要なら中間RTまたは適切なAPI・Pass分割を使用。
- Output未使用のPassは最適化で削除され得る。**AllowPassCulling(false)を常用して隠さない**。
- 注入タイミングでDepth/Normalsなどが存在する保証はない。ConfigureInput等とFrame Resourceを照合する。
- 無条件のColor→Intermediate→Color Blitは帯域幅増となり得る。参照した公式ドキュメントはFrame Dataの参照先を出力へ更新して**Blit-backを省く**方法も示す。
- Unsafe Passは使えるが、通常の依存解析・パスマージ最適化を妨げ得るため限定する。

## 具体的な検証

Render Graph ViewerでPass数、カリング、Merge、CopyColor/CopyDepth、Resource Lifetimeを確認。Frame Debuggerで実行されたDrawと結果を照合し、GPUプロファイラで帯域幅・フレーム時間を比較。

## 関連

[Renderer Feature](renderer-features.md) / [URP性能診断](../performance/urp-performance-profiling.md)

## 確認範囲

- 上記eBookとUnity公式資料を参照。追加の技術記事とAPI資料は2026-12-23に確認。記事の測定は著者によるもので、UnityKBでの追試は行っていない。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
