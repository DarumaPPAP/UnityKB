---
title: "Unity 6 UI Toolkitの知識索引"
type: reference
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index/optimizing-performance"
tested_editor_versions: []
---

# UI Toolkit知識索引

> このeBookは2025年発行だが、公式のWeb版は**Unity 6.0で検証したガイド**と明記。Unity 6000.3版URLを別途参照しているが、全API・全サンプルの6.3実機検証を意味しない。原典PDF 148頁（内部表記147頁）。

## ジャンルと原典の対応

| PDFページ | 主題 | ノート |
| --- | --- | --- |
| 9–14, 24–41 | UXML、UI Builder、Flexbox、Template | [構造とレイアウト](structure-and-layout.md) |
| 42–59 | USS、Selector、Theme、命名、遷移 | [USSスタイル](styling-and-themes.md) |
| 15–23, 60–69 | Sprite、Atlas、RT、Font、Rich Text | [画像とテキスト](assets-and-text.md) |
| 70–95, 141–142 | Data Source、Binding、Converter、変更追跡 | [Runtime Binding](runtime-data-binding.md) |
| 96–119 | Locale、String/Asset Table、Smart Strings | [Localization](localization.md) |
| 120–129 | UxmlElement、UxmlAttribute、Custom Field | [カスタムControl](custom-controls.md) |
| 130–144 | Batch、Vertex Budget、Uber Shader、Mask、Atlas | [描画とPerformance](rendering-and-performance.md) |
| 94–95, 139–146 | Profiler、Layout、GC、UI更新の分析 | [計測とBenchmark](profiling-and-benchmark.md) |
| 10–12, 全体 | uGUI / IMGUI / UI Toolkitの適用判断 | [導入・移行判断](adoption-and-migration.md) |

## 正本と境界

UI ToolkitのPanel、VisualTree、UXML、USS、UI Builder、Bindingおよび独自のBatch/Atlasに関する知識はここに置く。一般的なCPU/GPU Profilerの測定手法は[Performance](../performance/profiler/index.md)、URPのRenderer Feature/Render Graph/SRP Batcherは[URP](../rendering/urp/index.md)を正本とし、長文複製しない。

**重要**：UI ToolkitのBatchと、uGUIのCanvas、URPのSRP Batcherは別の仕組み。描画Draw数だけではStyle/Layout/BindingのCPUコストを評価できない。既存IMGUI EditorWindowの一括移行も推奨事項ではない。

## 最初の導線

[Visual Treeの設計](structure-and-layout.md) → [Binding更新頻度](runtime-data-binding.md) → [描画とMask](rendering-and-performance.md) → [実機計測](profiling-and-benchmark.md)。

## 出典・検証状態

- 原典：Unity Technologies『Unity 上級開発者向けUI Toolkit（Unity 6エディション）』（©2025・添付PDF）。本文のp.は表紙を含むPDFのページ番号。
- Source：PDFと上記Unity 6000.3版公式資料を確認（2026-11-07）。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。status: reviewedはEditorや実機での動作・性能検証済みを意味しない。
