---
title: "Unity C#開発ワークフローの索引"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# Unity C#開発ワークフローの索引

提供PDF『Unity 6 で生産性を高めるためのヒント』p.75–92、93–96から、開発者に必要なAPIとEditor Iterationの要点を分離する。既存のC#個人規約（development）とは異なり、このフォルダは**Unity APIの機構・適用条件・注意点の知識**を記録する。

| 主題 | PDF | 正本 |
| --- | --- | --- |
| Awaitable、Play Mode最適化 | 75、80–81 | [AwaitableとReload](awaitable-and-play-mode.md) |
| ScriptableObject、asmdef、Scripting Defines | 82–87 | [データ・アセンブリ設計](scriptableobject-and-assemblies.md) |
| Addressables、Object Pool | 81–82、92 | [ロードとプール](asset-loading-and-pooling.md) |
| Inspector属性、Custom Menu、Script Template | 76–81 | [Editor用コード作成](editor-scripting-and-templates.md) |
| Input System、AnimationCurve、Lerp | 88、91–92 | [入力とカーブ](input-and-curves.md) |
| IDE / Console / Assertions / Debug | 93–96 | [デバッグとログ](debugging-and-logging.md) |

[Profiler](../performance/profiler/index.md)、[Project Auditor](../performance/project-auditor.md)、[バッチ描画](../rendering/urp/performance/srp-batcher.md)は既存の正本を参照する。原典のガイドは**包括的なAPI仕様ではない**ため、実装前に対象のUnity/Package APIを確認する。

原典：提供PDF p.75–96。Compile/Editor/Player/Deviceは未検証。
