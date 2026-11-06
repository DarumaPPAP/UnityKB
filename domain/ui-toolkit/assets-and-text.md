---
title: "UI Toolkitの画像・Sprite・Font・RenderTexture"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index/optimizing-performance"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/uitoolkits/uielements/uie-support-for-runtime-ui/uie-performance-consideration-runtime"
tested_editor_versions: []
---

# 画像・フォントとアセットの生存期間

PDF p.15–23, 60–69, 144–145。

| アセット | 用途 | リスク |
| --- | --- | --- |
| Texture2D / Sprite | アイコン・9-slice・装飾 | 解像度、Alpha、Format、Memory |
| Sprite Atlas | 固定されたアイコン群 | ビルド時のAtlas配置・サイズ |
| Dynamic Atlas | Panel内で参照するTextureの集約 | Filter、取り込み失敗、Fragmentation |
| RenderTexture | 3Dプレビュー・ミニマップ・3D面上のUI | Camera・RTの追加描画/Memory |
| Font / Font Asset | 文字、Fallback、Rich Text | Glyph・Atlas、言語別Memoryと表示欠落 |

PSDのレイヤー取り込みは2D PSD Importer（p.18–19）。Vector Graphics/SVGについてのPreview記述（p.20）は**eBook執筆当時の状態**であり、現行Packageに無確認で適用しない。

## 注意点

- Sprite PPUや9-sliceの設定はUIのサイズ・歪みを左右する（p.16）。Textは日本語・長文・絵文字・Font Fallbackを確認。
- RenderTextureをUIに出すときは`UI Batch`だけでなく対応CameraのGPU描画とRT更新費用を合算（p.17）。
- UXML/USSから参照されたTexture/Fontは表示していない画面でもメモリに保持され得る。AddressablesやAssetBundleを使う場合、UI階層と参照・Releaseのライフサイクルを合わせる（p.144–145）。
- Dynamic AtlasへのTexture取り込み有無とMemoryを実際のPanelで確認する。

関連：[描画最適化](rendering-and-performance.md) / [Localization](localization.md) / [Memory Profiler](../performance/profiler/memory-profiler.md)。

## 出典・検証状態

- 原典：Unity Technologies『Unity 上級開発者向けUI Toolkit（Unity 6エディション）』（©2025・添付PDF）。本文のp.は表紙を含むPDFのページ番号。
- Source：PDFと上記Unity 6000.3版公式資料を確認（2026-11-07）。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。status: reviewedはEditorや実機での動作・性能検証済みを意味しない。
