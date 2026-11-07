---
title: "制作バジェット・Trim Sheet・3D素材のインポート"
type: reference
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# 制作バジェット・Trim Sheet・3D素材のインポート

## 原典の範囲

Unity Technologies『Unity 6 で生産性を高めるためのヒント』（2025）p.59–65は、大型構造物、中型Prop、繰り返し使用する小型Objectを分け、制作工数・Polygon・Texture解像度のバジェットを早期に合意することを提案している。

| 原典項目 | 目的 | 留意点 |
| --- | --- | --- |
| 大型・中型・小型Asset分類 | 制作/配置/再利用方法の統一（p.59–60） | 「大型だから個別Texture禁止」などの絶対則にはしない |
| Trim Sheet | 反復する表面情報を共通Textureへ収める（p.63） | UVの制約、材質差、Atlas編集負担を考慮 |
| AR/VR用の正確なModel Scale | DCCとUnityの尺度の不整合を防ぐ（p.63–64） | DCC Unit、FBX設定、Transform Scale、Rigを実測 |
| Shader Graph | URP/HDRPで表現を再利用する入口（p.65） | グラフの全NodeやPassが全Pipelineで等価とは限らない |

## 実務判断

- Asset要件は対象Platformとカメラ距離から決める。ポリゴン上限やTexture Sizeを資料だけで固定しない。
- Trim SheetでMaterialやTexture数を減らせても、描画Batchingが成立するかはRenderer・Shader・Material構成による。
- 3D Modelのスケールは「1 unit = 1 m」をプロジェクトの仮定として採用する場合でも、同じModelをDCCとUnityの両方で再Importした結果を確認する。
- Switch等ではTexture MemoryとBandwidth、Batching、Streaming、Rendererの配置頻度を同時に評価。事前にBaselineを取る。

関連：[Prefab Variant](../../editor/prefab-and-spline-workflows.md)、[Asset Import](../../editor/presets-and-asset-import.md)、[URP Shader](../urp/shaders/custom-shaders.md)。

原典：提供PDF p.59–65。実装・Build・実機測定未実施。
