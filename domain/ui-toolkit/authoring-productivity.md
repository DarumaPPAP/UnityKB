---
title: "UI Toolkit UI Builderの制作効率化"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# UI Toolkit UI Builderの制作効率化

提供PDF『Unity 6 で生産性を高めるためのヒント』（2025）p.66–74に紹介された**UI制作時の作業手順**を集約する。UI Toolkitの構造・Batch性能の詳細は既存正本を参照する。

## UI Builderの作業効率

- Canvas BackgroundにColor、Image、Cameraなどを設定して実際の表示環境に近い背景でプレビューする（p.66）。
- PSD Importerによる繰り返しImportを利用し、UIのプレースホルダーから本素材への変更を反映する（p.67）。
- Hierarchyの要素Type、Name Selector、Class Selectorを表示して、スタイルの衝突を確認する（p.70）。
- Rich TextのGradientはGradient Color AssetとText Settingsの設定を伴う。タグ・リソース名・文字表示を確認する（p.71）。
- USS Transitionはhover/active/disabled等の状態変化によりStyleを補間できる。ただしアニメーション中のLayout/再描画コストは別途計測する（p.72）。
- UI Toolkit DebuggerのPick Element / Show Layoutで解決済みのレイアウト境界を視覚化する（p.72–73）。
- 繰り返し使用するUIはUXML Templateで構成し、共通部品の更新を一箇所で行う（p.73–74）。

## OS Emojiの扱い

原典p.68はDynamic OS Fontを利用する方法を紹介する。OSフォント依存はグリフの見え方・Fallback・配布先Platformで変わるため、主要対象Platformで文字が欠けないことを確認する。

## 正本

[構造・UXML](structure-and-layout.md)、[USS・Theme](styling-and-themes.md)、[Font・画像](assets-and-text.md)、[UI性能診断](profiling-and-benchmark.md)。既存IMGUIのEditorWindowを一律にUI Toolkitへ移す判断はしない。

原典：提供PDF p.66–74。UI Builder実操作・実機表示未検証。
