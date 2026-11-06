---
title: "SRP Batcherの仕組みとDraw Callとの違い"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - srp
  - urp
  - hdrp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity3d.com/6000.3/Documentation/Manual/SRPBatcher.html"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/analysis/graphics-performance-profiling/reduce-draw-calls/optimizing-draw-calls-choose-method"
tested_editor_versions: []
---

# SRP Batcherの仕組みとDraw Callとの違い

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.12, 170–171。Unity 6000.3 公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 結論

本ノートはURPでの利用と最適化を対象として`domain/rendering/urp/performance/`に配置する。SRP Batcherの仕組み自体はURP専用ではなく、HDRPなどのSRPでも利用可能。

SRP Batcherの主要な利点は**描画前のCPUによるRender State/Material Property設定コストを削減すること**。Meshや複数Drawを自動的に1 Draw Callへ結合するGPU Instancing／Mesh Batchingと混同しない。

## 仕組み（Unity 6000.3公式）

- 同じShader Variantを使うマテリアルを連続して処理するとき、Material情報をGPU側Constant Bufferに保持し、再設定を減らす。
- UnityPerMaterial等のCBUFFERのレイアウトが適合し、対応Shader Variantを維持できることが重要。
- **Draw Callsの件数があまり変わらなくてもCPU RenderThread時間が減る**ことがある。
- Variantが頻繁に切り替わるとSRP Batchが分断され、効果が弱まる。

## 他の方式との違い

| 方式 | 主に削減するもの | 注意 |
| --- | --- | --- |
| SRP Batcher | CPUの描画ステート準備 | Draw Call件数は直接の主目的ではない |
| GPU Instancing | 同一Mesh/Material等のDraw発行数 | 対象資産の一致とShader対応が必要 |
| Static/Mesh Batching | 描画するMeshの分離数 | メモリやCulling粒度などが変わる |
| BRG / GPU Resident Drawer | 大量インスタンスの描画発行コスト | 機能・Platform・Shaderの制約 |

## 診断

Material InspectorのSRP Batcher Compatibility、Frame DebuggerのSRP Batch、SetPass、CPU RenderThread時間、Shader Variant切替を比較。Static/Dynamic BatchingとSRP Batcherの併用時の優先経路も確かめる。

## 原典の補正

2024年eBookには「SRP BatcherがDraw Callsを減らす」と読める表現がある。Unity 6000.3公式のより厳密な説明は「Render State更新を減らす」であり、ここを正本とする。

## 関連

[URP性能診断](urp-performance-profiling.md) / [カスタムシェーダー](../shaders/custom-shaders.md)

## 確認範囲

- Source: 上記eBook該当ページ、およびPropertiesに列挙したUnity公式マニュアルを参照。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
