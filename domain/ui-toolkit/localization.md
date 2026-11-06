---
title: "UI Toolkit・Localization・Smart Strings"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index/localization"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index"
tested_editor_versions: []
---

# Localization

PDF p.96–119。UI Toolkit本体とLocalization Packageは別。利用するPackage Versionの機能を確認する。

## 情報の役割

| 型・表 | 役割 |
| --- | --- |
| `Locale` | 言語と地域 |
| `String Table` | 翻訳文字列 |
| `Asset Table` | 地域別Sprite/Texture等 |
| `LocalizedString / LocalizedAsset` | 各Tableの参照 |
| Smart Strings | 数値・条件・複数形・Placeholder |
| UI BuilderのBinding | Label/Text/Image等への反映 |

## 導入手順

1. Localization Package導入、LocalesとString/Asset Tables作成。
2. UXML/UI BuilderへLocalizedString等をBinding。KeyやIDを翻訳ワークフローに合わせて管理。
3. ロケール変更の購読と動的生成UIの反映を確認。
4. CSV/Google Sheets同期を使う場合、Key・IDを安易に破壊せず差分をレビュー。
5. Stringの長さ、改行、Font Fallback、RTL、画像内文字、Assetのロード時間を検証。

## 失敗条件

Smart Stringの引数不足、変更通知漏れ、言語切替時の非同期Asset Load/GC、Font Atlas Memory、Flexbox溢れ。最長訳文を含む複数言語と実機で検証。

関連：[FontとTexture](assets-and-text.md) / [Binding](runtime-data-binding.md)。

## 出典・検証状態

- 原典：Unity Technologies『Unity 上級開発者向けUI Toolkit（Unity 6エディション）』（©2025・添付PDF）。本文のp.は表紙を含むPDFのページ番号。
- Source：PDFと上記Unity 6000.3版公式資料を確認（2026-11-07）。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。status: reviewedはEditorや実機での動作・性能検証済みを意味しない。
