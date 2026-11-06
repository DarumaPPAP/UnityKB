---
title: "URP Render Graphのリソース契約とパス設計"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - urp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/write-render-pass"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/blit"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/render-pipelines/universal-render-pipeline/customizing-urp/render-graph/view"
tested_editor_versions: []
---

# URP Render Graphのリソース契約とパス設計

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.109–120。Unity 6000.3 公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 結論

Render Graphは単なるCommandBufferの置き換えではない。**各パスのRead/Write・Attachment・寿命を宣言することで、不要パスのカリング、リソース再利用、パスマージを可能にする仕組み**。Unity 6.3ではRecordRenderGraphで宣言し、Execute関数内で描画コマンドを記録する。

## データの流れ

1. **Record（設定）**: RenderGraphにRaster/Compute等のPassを登録。入力と出力をTextureHandle等で宣言する。
2. **Compile（最適化）**: 参照されないPassの除去、Resource Lifetime計算、依存関係・実行順の確定。
3. **Execute（実行）**: 実際のGraphics Commandを録画・実行する。

TextureHandleは**現在のGraph/Frameに限って有効**。フィールドに保持して次フレームへ使い回さない。

## APIの役割（Unity 6000.3確認）

| 要素 | 役割 |
| --- | --- |
| ScriptableRenderPass.RecordRenderGraph | Passと依存Resourcesの登録 |
| ContextContainer / UniversalResourceData | 当該Camera FrameのColor/Depth等を取得 |
| builder.UseTexture(handle, ...) | テクスチャをRead等の用途で宣言 |
| builder.SetRenderAttachment(handle, 0) | Raster Passの書込先Attachmentを宣言 |
| builder.SetRenderFunc | Pass実行時のコマンド生成を登録 |
| RenderGraph.AddBlitPass | Source→DestinationのBlit Passを簡潔に追加 |

## 失敗条件

- 同一テクスチャを同時にRead/Writeしようとしない。必要なら中間RTまたは適切なAPI・Pass分割を使用。
- Output未使用のPassは最適化で削除され得る。**AllowPassCulling(false)を常用して隠さない**。
- 注入タイミングでDepth/Normalsなどが存在する保証はない。ConfigureInput等とFrame Resourceを照合する。
- 無条件のColor→Intermediate→Color Blitは帯域幅増となり得る。6.3のドキュメントはFrame Dataの参照先を出力へ更新して**Blit-backを省く**方法も示す。
- Unsafe Passは使えるが、通常の依存解析・パスマージ最適化を妨げ得るため限定する。

## 具体的な検証

Render Graph ViewerでPass数、カリング、Merge、CopyColor/CopyDepth、Resource Lifetimeを確認。Frame Debuggerで実行されたDrawと結果を照合し、GPUプロファイラで帯域幅・フレーム時間を比較。

## 関連

[Renderer Feature](renderer-features.md) / [URP性能診断](../performance/urp-performance-profiling.md)

## 確認範囲

- Source: 上記eBook該当ページ、およびPropertiesに列挙したUnity公式マニュアルを参照。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
