---
title: "USSのスタイリング・Theme・状態遷移"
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

# USSとTheme

PDF p.42–59, 139–140。UXMLで構造、USSで見た目、C#で振る舞いを分離する。

## 実務での判断

| 手段 | 適用 | トレードオフ |
| --- | --- | --- |
| USS Class | ボタン・状態などの再利用 | 多数のClassを頻繁に切替するとStyle再解決 |
| USS Variable / Theme | 色・Spacing・Skinの共通化 | 大きな階層を更新すると再計算 |
| Inline Style | 少数の要素の局所的な値更新 | USSのOverrideと責務混在 |
| USS Transition | 短い状態演出 | Layout属性のAnimationは費用が大きい場合あり |

- `AddToClassList` / `RemoveFromClassList`は状態表現に使えるが、毎フレーム大量に切り替えない。
- 位置やScaleのアニメーションは`translate/scale/rotate`を検討。`width/height/left/top`はLayout invalidationを引き起こし得る。
- Selectorの優先順位とInline overrideを整理。UI Builderで見た目が正しくてもRuntimeの実際のスタイルをDebuggerで確認する。
- Title/Classes/IDsは用途を表す命名を使う。命名ルールを理由なく全面的に独自化しない。

関連：[構造](structure-and-layout.md) / [更新診断](profiling-and-benchmark.md)。

## 出典・検証状態

- 原典：Unity Technologies『Unity 上級開発者向けUI Toolkit（Unity 6エディション）』（©2025・添付PDF）。本文のp.は表紙を含むPDFのページ番号。
- Source：PDFと上記Unity 6000.3版公式資料を確認（2026-11-07）。
- Static / Compile / Editor / Player / Device / Performance：**未実施**。status: reviewedはEditorや実機での動作・性能検証済みを意味しない。
