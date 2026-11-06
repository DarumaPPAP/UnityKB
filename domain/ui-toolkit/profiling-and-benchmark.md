---
title: "UI ToolkitのProfiler診断と小規模Benchmark"
type: howto
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index/optimizing-performance"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index/data-binding"
tested_editor_versions: []
---

# UI Toolkitの計測

PDF p.94–95, 130–146。Batch数だけでなく**Frame Time全体と入力応答**で比較する。

| 症状 | 仮説 | 観測 |
| --- | --- | --- |
| UI入力でCPU Spike | Style/Layout/Tree再生成 | CPU Profiler Timeline |
| Scroll時のGC | Item生成・文字列・Binding | GC Alloc、ListView行再利用 |
| Draw Call多発 | Texture/Stencil/Vertex Buffer | Frame Debugger、Atlas Viewer |
| GPU上昇 | Overdraw/Blend/RT | 実機GPU解析 |
| 最初の表示だけ遅い | PropertyBag/Font/Asset初期化 | Cold/Warm比較 |
| 隠した後もMemoryが戻らない | UXML/USS参照先、RT、Font | Memory Profiler Snapshot |

## 調査フロー

1. Unity完全Version、Platform、Build、Resolution、Frame Cap、UI表示内容と操作を固定してBaseline測定。
2. CPUとGPUのどちらが律速か確認。Style/Layout/Geometry/Bindingの仮説を分ける。
3. Frame Debuggerは描画イベント・State確認に使用。**GPU実行時間の代用にはしない**。
4. Atlas/Mask/Vertex Budget/Binding/Virtualizationを**1条件ずつ**変更。
5. 中央値とP95/長いFrame、CPU Main/Render、GPU、Draw、GC、Peak Memory、画質・操作遅延でBefore/Afterを評価。

原典p.145–146の`PanelSettings.SetPanelChangeReceiver` / `IDebugPanelChangeReceiver`はEditor・Development Build向け変更追跡。大量Debug.Logや本番組込みで測定を汚染しない。

## Benchmark案

- 500行のInventory：全要素生成 vs `ListView`仮想化
- 100アイコン：個別Texture vs Sprite/Dynamic Atlas
- 毎フレーム変わるStatus：Binding vs Notify/直接イベント
- 深いRounded Mask：Stencil Clip vs 矩形・浅い階層
- Animation：`left/top` vs `translate`＋UsageHints

**成功**：同じ表示・操作品質を保ち、Frame Time/特定Markerが計測誤差を超えて改善。**失敗**：Drawだけ減ってFrame不変、Memory悪化、初回ロードSpike、Platform不具合。

一般的な測定方法は[Performance Profiler](../performance/profiler/profiling-workflow.md)。

## 出典・検証状態

- 原典：Unity Technologies『Unity 上級開発者向けUI Toolkit（Unity 6エディション）』（©2025・添付PDF）。本文のp.は表紙を含むPDFのページ番号。
- Source：PDFと上記Unity 6000.3版公式資料を確認（2026-11-07）。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。status: reviewedはEditorや実機での動作・性能検証済みを意味しない。
