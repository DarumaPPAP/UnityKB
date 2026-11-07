---
title: "2Dライト・Sprite描画順・Custom Lit"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# 2Dライト・Sprite描画順・Custom Lit

## 原典で扱う表現

- 2D IKとは別に、2D Lightは色・Intensity・Falloff・Blendを使って照明を表現する（p.43）。
- IES風の配光は、**Spriteタイプの2D LightにカスタムのLight用Spriteを指定して減衰表現を調整する例**として紹介する。Sprite Shapeとは別の機能であり、**IESファイルの直接サポートを保証する話ではない**。
- 2D RendererのTransparency Sort ModeでCustom Axisを設定し、重なりの前後関係をコントロールする（p.45）。
- Custom Sprite Lit ShaderによってSprite単位の照明表現を差別化する（p.45–46）。

## 検証

同じSorting Layer/Orderの対象でCustom Axisを変え、手前と奥の判定が要件に一致するか確認。TransparentはDepth設定、Camera位置、Sorting条件で結果が変わり得る。2D Lightの見た目は品質設定・Blend・Scene構成によって変わるので画面撮影で比較し、GPU Overdraw/Draw/Light数のコストも確認する。

## 境界

URPの一般的なLighting/Rendering Layersは[URP Lighting](../rendering/urp/lighting/lighting-and-shadows.md)を正本にする。ここでは2D Renderer固有の編集・表現だけ扱う。

原典：提供PDF p.43–46。Sourceレビューのみ。
