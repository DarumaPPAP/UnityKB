---
title: "URP Volume・Post-processing・Camera Stacking"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
render_pipelines:
  - urp
source_checked: 2026-11-06
sources:
  - "https://unity3d.jp/game/introduction-to-urp-advanced-creators-unity-6-jp/"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/cameras/urp/multiple"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/cameras/urp/camera-types-and-render-type/introduction"
tested_editor_versions: []
---

# URP Volume・Post-processing・Camera Stacking

> 原典: Unity Technologies『上級 Unity クリエイター向け URP 入門 — Unity 6 版』（2024年）、PDF p.122–137。Unity 6000.3 公式文書を2026-11-06に照合。書籍の実験値・画面名は発行時点のもの。

## 結論

URPの画面効果はVolume（Global/Local）、Camera設定、Renderer Featureを使い分ける。**Cameraを増やすと描画ループそのものが増える**ため、Camera Stackingは見た目の要件があるときだけ採用する。

## Volumeとポストプロセス

- Global Volumeは広域のBloom、Color Adjustments、Vignette等の設定に使用する。
- Local VolumeはCameraと境界の位置関係で効果が変わる。Blend DistanceとPriority等で意図しない競合を避ける。
- Motion Blurなどの負荷・アーティファクトは移動速度、描画解像度、対象デバイスで検証する。
- Volume Profileをコードから編集する場合、共有アセットを不用意に書き換えないよう、編集対象インスタンスの寿命を設計する。

## Camera Stacking

- Base Cameraが描画先を持ち、Overlay CameraはBaseの結果へ重ねる。
- Unity 6000.3ではOverlay CameraとCamera StackingはUniversal Renderer用。Overlay単体では描画されない。
- Overlay Cameraの一部パラメータはBase/Stackで決まる。Camera固有のPost-processingが**そのCameraだけに閉じない**場合がある。
- 複数CameraがあるだけでCulling・Render Loop・RT・Post-processが追加される可能性がある。

## SubmitRenderRequestと代替

eBook p.135–137では画面外キャプチャ向けにRenderPipeline.SubmitRenderRequestを紹介している。単にプレビュー用RenderTextureが必要な場合も、Requestのサポート判定・Camera状態・GPU→CPU転送を検証し、画面キャプチャの毎フレームReadbackを避ける。

## 比較実験

Camera 1台、Base+Overlay、Camera2台それぞれで同一画質を構成し、RenderSingleCameraInternal、CullScriptable、追加Pass、GPU時間、RT Memoryを比較する。

## 関連

[Renderer Feature](../pipeline/renderer-features.md) / [URP性能診断](../performance/urp-performance-profiling.md)

## 確認範囲

- Source: 上記eBook該当ページ、およびPropertiesに列挙したUnity公式マニュアルを参照。
- Static / Compile / Editor / Player / Device / Performance / Visual: **未実施**。この記事はUnity Editor・実機での動作保証ではない。
