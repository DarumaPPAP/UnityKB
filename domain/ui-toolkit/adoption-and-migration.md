---
title: "UI Toolkit・uGUI・IMGUI採用判断"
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

# UI Toolkitの採用判断

PDF p.10–13および全体。以下は**UnityKBとしての条件付き判断**であり、公式の一律移行指示ではない。

| UI技術 | 合いやすい条件 | 費用・リスク |
| --- | --- | --- |
| UI Toolkit | テーマ、UXML/USS再利用、複数画面、データ中心のUI | Binding評価・Atlas・Mask・特殊なRuntime UI要件 |
| uGUI | 既存Canvas/Prefab、大規模な継続運用、World Space要件 | Canvas再構築や個別Graphicコスト |
| IMGUI | 小〜中規模の既存EditorWindow、Debug UI | 複雑な再利用UI・テーマで生産性に限界 |

**既存IMGUI Editorダッシュボードを理由なく全面移行しない**。UI Toolkitの「現代的」「高性能」という一般紹介は、その案件の導入費用や実測の証拠ではない。

## Decision順

1. Editor UI / Runtime UI / World Space / 入力方式を特定。
2. 画面数、共通部品、言語、デザイン差分と現行の保守上の問題を列挙。
3. 現状UIのCPU/GPU/Memory/制作工数をBaseline測定。
4. 一画面だけ縦スライスでUI Toolkit化し、実装期間・操作品質・描画・Memoryを比較。
5. 利益が導入/移行/学習/運用費用を上回る箇所のみ移行。

## 教材の位置付け

`Dragon Crashers`はメニュー/Inventory/テーマ/Localization、`QuizU`はイベント/Custom Control/Bindingの実装例（PDF p.10–11）。**実機性能の根拠**ではない。

関連：[UI構造](structure-and-layout.md) / [性能測定](profiling-and-benchmark.md)。

## 出典・検証状態

- 原典：Unity Technologies『Unity 上級開発者向けUI Toolkit（Unity 6エディション）』（©2025・添付PDF）。本文のp.は表紙を含むPDFのページ番号。
- Source：PDFと上記Unity 6000.3版公式資料を確認（2026-11-07）。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。status: reviewedはEditorや実機での動作・性能検証済みを意味しない。
