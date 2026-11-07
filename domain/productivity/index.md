---
title: "Unity生産性eBookの知識マップ"
type: reference
status: reviewed
source_checked: 2026-11-08
sources:
  - "https://docs.unity3d.com/Manual/async-awaitable-introduction.html"
  - "https://docs.unity3d.com/6000.2/Documentation/Manual/configurable-enter-play-mode.html"
  - "https://docs.unity3d.com/6000.2/Documentation/Manual/sprite/atlas/sprite-atlas-reference.html"
---

# Unity生産性eBookの知識マップ

## 原典と位置づけ

- 資料：Unity Technologies『Unity 6 で生産性を高めるためのヒント』（©2025、ユーザー提供PDF、112 PDFページ）。
- Unity 6.0/6.1の新機能と既存Editorの効率化操作を合わせて紹介するガイドであり、**API Reference、Benchmark、全Versionにおける互換性表ではない**。
- 各ノートは主題別のDomainへ配置する。Version付きの公式資料URLは出典を追跡するためのもので、知識の適用Versionを固定しない。

## PDF全体の分類

| 原典章・PDFページ | 知識正本 |
| --- | --- |
| Editor workflows p.8–34 | [Editor](../editor/index.md) |
| 2D p.35–51 | [2D制作](../2d/index.md) |
| Graphics / art assets p.52–65 | [URP照明・Shader](../rendering/urp/index.md)、[Shader・Material Variant](../rendering/common/shader-and-material-variants.md)、[Asset制作バジェット](../rendering/common/asset-budgets-and-trim-sheets.md)、[Prefab](../editor/prefab-and-spline-workflows.md) |
| UI Toolkit p.66–74 | [UI Builder制作効率](../ui-toolkit/authoring-productivity.md)、[既存UI Toolkit正本](../ui-toolkit/index.md) |
| Developer workflows p.75–92 | [Scripting](../scripting/index.md)、[既存Profiler](../performance/profiler/index.md) |
| IDE / Debugging p.93–96 | [Debugging / Logging](../scripting/debugging-and-logging.md) |
| DevOps p.97–110 | [GitとUnity DevOpsの比較](../devops/index.md) |
| Samples / Resources p.110–111 | 各正本の参照資料として記録。サンプルの環境整合を検証してから使用 |

## 原典からそのまま採用しない項目

| 原典の説明 | 記録すべき制約 |
| --- | --- |
| Awaitableによる性能改善（p.75） | 例示コードはTask.Delay。Awaitable再awaitは未定義動作になる |
| Play ModeのReload無効化（p.80–81） | 静的状態とEventがリセットされず、Player再現性を損ね得る |
| Addressablesは小さなBundleへ（p.82） | 小さすぎると管理・依存・IOのOverheadが増える |
| Debug.Assertの例（p.93） | 上限値ちょうどのケースが不一致。条件式をレビュー |
| shader_featureへの切替（p.58） | Runtime Keywordが使うVariantをStripする危険を検証 |
| 新機能のVersion記述 | 原典で明示された変更のみVersion差分候補。一般知識にVersionタグを付けない |

## 出典と検証レベル

PDF本文を項目とページの一次資料として採録。公式マニュアルによる補足は各ノートのsourcesへ記載した。**Sourceレビューは実施、Compile/Editor/Player/Device/Performanceは未実施**。成功した実測値や導入実績を推測して補完しない。

このガイドの収集だけでUnityAgentのルール、Unityプロジェクト、GitHub CIなどの運用設定は変更しない。
