---
title: "Sprite Atlas・Tile Bleeding・透明Overdraw"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  - "https://docs.unity3d.com/6000.2/Documentation/Manual/sprite/atlas/sprite-atlas-reference.html"
---

# Sprite Atlas・Tile Bleeding・透明Overdraw

## 元資料で扱う課題

- 複数TextureをSprite Atlasに統合し、同じMaterial/Textureを使えるようにする（p.35）。
- 2D URPのSpriteに付けたNormal/Mask Mapは、それぞれの関連Atlasへ自動生成され得る。通常のAtlasのパック対象へ補助Textureを二重追加しない（p.35–36）。
- Tileの継ぎ目から隣の色が滲む場合はPadding、Allow Rotation、Alpha Dilation、Filter Mode、Mip Map、Compressionを確認する（p.40–41）。
- 透明ピクセルが多いSpriteはTight MeshやSprite EditorのCustom Outlineで空の領域を減らす（p.47–48）。

## トレードオフ

| 操作 | 減らす対象 | 逆効果・制約 |
| --- | --- | --- |
| Atlas共有 | Texture切替、Drawの分割要因 | 全てのSpriteが同時ロードされMemory増加 |
| Tight Mesh | 透明な三角形内ピクセル、Overdraw | Vertex数増加、UI/特殊Meshとの互換条件 |
| Alpha DilationとPadding | Texture Bleeding | Atlas面積・圧縮率に影響 |
| 補助Normal/Mask Atlas | 重複、形式の整理 | Render Pipeline/Importerが対応していることが前提 |

Unityの公式Sprite AtlasリファレンスではAllow Rotation、Tight Packing、Paddingなどを設定できる。Read/Writeは別のCPUコピーを必要とする点も注意。

## 検証

Frame Debuggerで描画順・Material/Atlas切替を確認し、実機でDraw、SetPass、GPU Time、Overdraw、Texture MemoryをBefore/After比較。Tile Bleedingはズーム率、Camera移動、Mip、Compressionの組合せをスクリーンショットで検証する。AtlasがFPSを必ず改善すると決めつけない。

原典：提供PDF p.35–36、40–41、47–48。
