---
title: "Unity Editor制作ワークフロー"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# Unity Editor制作ワークフロー

Unity Technologies『Unity 6 で生産性を高めるためのヒント』（2025年、提供PDF）p.8–34、p.59–61、p.76–81から、Editorでの反復作業を短縮する標準機能と採用条件を整理する。**原典の対象Versionはこの一般知識の適用Versionを意味しない**。

## ジャンル別ノート

| 主題 | 原典PDF | 正本 |
| --- | --- | --- |
| Scene Visibility / Picking、Inspector、Search、Gizmo | p.8–10、13–21、28–34 | [シーン操作・検査・検索](scene-inspection-and-search.md) |
| Preset Manager、AssetPostprocessor | p.11–12、p.60 | [Presetとアセットインポート](presets-and-asset-import.md) |
| Nested Prefab、Prefab Variant、Splines | p.22–25、p.61 | [PrefabとSpline](prefab-and-spline-workflows.md) |
| Build Profiles、Recorder | p.26–27 | [ビルド設定・Recorder](build-profiles-and-recorder.md) |
| Awaitable、Enter Play Mode、asmdef | p.75、80–87 | [Scripting知識](../scripting/index.md) |

## 判断の優先順位

既存のShortcuts、検索、Prefab、Presetなどで手数を減らせるかを先に確認。独自Editor拡張は標準機能で足りない部分だけ実装する。**Editorの生産性向上とPlayerのFPS向上は別の評価**である。

原典：提供PDF p.8–34、59–61、75–81。Editor・Player・実機での実験は未実施。
