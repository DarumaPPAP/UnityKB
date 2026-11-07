---
title: "Unity 2D制作・最適化の索引"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# Unity 2D制作・最適化の索引

提供PDF『Unity 6 で生産性を高めるためのヒント』（Unity Technologies、2025）p.35–51の2D制作技術を主題別に配置する。原典で明示されるUnity 6.1 AutoTileなどの変更点を、その他の一般知識へ拡大しない。

| 内容 | PDF | 正本 |
| --- | --- | --- |
| Sprite Atlas、補助テクスチャ、透明Overdraw | p.35–36、40–41、47–48 | [AtlasとOverdraw](sprite-atlas-and-overdraw.md) |
| Aseprite、PSD、Animation、Sprite Library | p.36–39、42、48–50 | [2Dインポートとアニメーション](dcc-import-and-animation.md) |
| Tilemap、Rule Tile、Sprite Shape | p.39–44、49–50 | [TilemapとShape](tilemaps-and-sprite-shapes.md) |
| 2D RendererのLight・Sort・Custom Lit | p.43–46 | [2Dライトと描画順](lighting-and-sorting.md) |

## 評価

Editor作業短縮はImport/Iteration時間で評価。実行時の改善はDraw/SetPass、GPU Overdraw、Atlas Memory、Texture Bandwidthで判断する。Sprite AtlasによるBatch効果はMaterial・Sorting・Renderer条件に依存する。

原典：提供PDF p.35–51。実機・Player測定未実施。
