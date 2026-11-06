---
title: "UXML・VisualTree・UI Builder・Flexbox"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index/optimizing-performance"
tested_editor_versions: []
---

# UI Toolkitの構造とレイアウト

PDF p.9–14, 24–41。Unity 6ではUI Toolkit本体はコアプラットフォームに統合される。Localizationなど**別Package**とは区別。

| 層 | 責務 |
| --- | --- |
| `UXML` | 階層と要素、Template |
| `USS` | Selector、Theme、見た目 |
| `C#` | 動作、入力、データソース、Event |
| `UIDocument / PanelSettings` | ランタイムPanelの構築・設定 |

`UI Builder`では視覚的にUXML/USSを作成できる。`VisualElement`を中心に階層を作り、Flexboxの`flex-direction`、`flex-grow`、`flex-shrink`、`align-items`、`justify-content`等でレスポンシブな配置を構成する。固定Pixel位置の乱用は解像度・多言語で問題化しやすい。

## 実装の注意

- 位置変更に`left/top`や`width/height`を常用するとLayout再計算が生じ得る。演出は`translate / scale / rotate`との比較を優先（p.139）。
- UXML Templateは共通部品に使う。ただし大量のItemをすべてCloneすると要素生成費が増える。大きなInventory/表は`ListView`のVirtualizationを候補にする。
- VisualTreeを毎フレーム作り直さず、必要なデータや表示状態を更新する構造にする。
- Runtime`UIDocument`とEditorWindowの`rootVisualElement`では生成経路が異なる。用途を混同しない。

## 検証

UI Builderの画面比、長いText、日本語・英語、Safe Area、入力を確認。ProfilerでStyle解決・Layout・UI生成時Spikeを測る。

関連：[スタイリング](styling-and-themes.md) / [Binding](runtime-data-binding.md)。

## 出典・検証状態

- 原典：Unity Technologies『Unity 上級開発者向けUI Toolkit（Unity 6エディション）』（©2025・添付PDF）。本文のp.は表紙を含むPDFのページ番号。
- Source：PDFと上記Unity 6000.3版公式資料を確認（2026-11-07）。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。status: reviewedはEditorや実機での動作・性能検証済みを意味しない。
