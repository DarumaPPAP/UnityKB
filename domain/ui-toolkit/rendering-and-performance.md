---
title: "UI ToolkitのBatch・Atlas・Stencil・Vertex Budget"
type: explanation
status: reviewed
unity_versions:
  - "6000.3"
source_checked: 2026-11-07
sources:
  - "https://docs.unity.com/en-us/engine/6000.3/manual/best-practice-guides/bpg-uiad-index/optimizing-performance"
  - "https://docs.unity.com/en-us/engine/6000.3/manual/uitoolkits/uielements/uie-support-for-runtime-ui/uie-performance-consideration-runtime"
tested_editor_versions: []
---

# UI Toolkit描画とパフォーマンス

PDF p.130–144。CPUのStyle/Layout/Geometry更新と、GPUのBatch/Overdrawを**別に**切り分ける。

| UI変更 | 主コスト候補 | 調べるもの |
| --- | --- | --- |
| Class・USS Styleの変更 | Style resolution | 変更要素と影響階層 |
| `width/height/left/top` | Layout | Layout CPU処理 |
| Corner/Border等のGeometry | Vertex Buffer | Mesh/Buffer更新 |
| Texture / Mask / RenderState | Batch break | Frame Debugger |
| 重なる透明UI | Pixel/Blend/帯域幅 | GPU実測、Resolution差 |

## BatchとUber Shader

Unity公式ガイドはUber Shaderによる**同一Batchの最大8 Texture**を説明（p.134–136）。8以下なら必ず1 Drawになるわけではない。Stencil、Buffer、状態が異なればBatchが分断する。Dynamic BranchingのGPU負荷も無料ではない。

## Texture Atlas

- 静的Sprite群はSprite Atlas、動的なPanel参照はDynamic Atlasを比較。
- `PanelSettings`のDynamic Atlas Settings、Texture Filter、ViewerでAtlasへの実際の取り込みを確認。
- 入替が多いUIではAtlas Fragmentationを警戒。`RuntimePanelUtils.ResetDynamicAtlas`は復旧手段の一つだが呼出コストも評価（p.137）。

## Vertex Budget

初期`Vertex Budget = 0`はUnityの自動設定。**20,000頂点**の例はp.133のサンプルで2 Draw→1 Drawになった事例であり推奨固定値ではない。増やすとMemory増の可能性がある。Draw・CPU・Memoryで比較。

## Clip / Stencil

矩形ClipはShaderベースでStencil不要。角丸・複雑なMaskはStencil状態を要し、ネストでBatch分割やGPU費用が増える。原典の7段ネスト上限（p.138）は出典上の条件として保持。`UsageHints.MaskContainer`で必ずBatchが維持されるとは限らない。

## Animationと非表示

`translate/scale/rotate`はLayout属性Animationより有利になり得る。頻繁な変換に`UsageHints.DynamicTransform`、親のGroup変換には`GroupTransform`を検討（p.139–140）。`opacity=0`は更新コスト削減策ではない。`display=DisplayStyle.None`はLayoutから除外するが再表示時再計算が必要。`RemoveFromHierarchy`は長期間非表示で有効だが再生成Spikeに注意。

## URP等との境界

UI Toolkit BatchとURP SRP Batcherは別。RenderTextureを使うUIは裏側のCamera費用も含む。特にSwitch等ではCPU Render ThreadだけでなくPixel/Memory予算で再評価する。

関連：[Benchmark](profiling-and-benchmark.md) / [GPU全般](../performance/profiler/gpu-profiling.md)。

## 出典・検証状態

- 原典：Unity Technologies『Unity 上級開発者向けUI Toolkit（Unity 6エディション）』（©2025・添付PDF）。本文のp.は表紙を含むPDFのページ番号。
- Source：PDFと上記Unity 6000.3版公式資料を確認（2026-11-07）。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。status: reviewedはEditorや実機での動作・性能検証済みを意味しない。
