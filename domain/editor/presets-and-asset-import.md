---
title: "PresetとAssetPostprocessorの運用"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  - "https://docs.unity.com/en-us/engine/6000.0/manual/unity-editor/editor-settings-reference/comp-manager-group/class-preset-manager"
  - "https://docs.unity.com/en-us/engine/6000.0/script-reference/unityeditor/assetpostprocessor/onpreprocesstexture"
  - "https://docs.unity.com/en-us/engine/6000.6/manual/assets-and-media/import-assets/scripted-importers"
---

# PresetとAssetPostprocessorの運用

## 役割と選択

| 選択肢 | 役割 | 制約 |
| --- | --- | --- |
| Preset / Preset Manager | Component / Importerの初期値を再利用 | 既存Assetへの単純なReimportではDefault Presetが再適用されない |
| AssetPostprocessor | Import前後にパスや用途に応じた設定・検証を実行 | 再Importループ、非決定性、依存の取りこぼしを防ぐ |
| バッチ変更Tool | 既存多数Assetに対して差分をレビューして適用 | 再Import時間とArtifact再生成コストを測る |

原典p.11–12はPreset保存・型別Default・Filterを紹介。p.60は大量Assetの手動設定をやめてAssetPostprocessorで自動化することを提案している。

## 実施順

1. まず命名、フォルダー、Texture用途、Platformという入力条件と、期待するImporter設定を定義。
2. Preset Filterで十分な場合はコードを増やさない。
3. 既存Assetの変更は明示的なApplyとBefore/Afterプレビューで追跡する。
4. Postprocessorが外部設定を読む場合はImport依存を登録し、処理Version変更による再Importを考慮する。
5. 新規Import、既存再Import、Platform切替、ルール更新の4条件で同じ結果になるかテストする。

## 失敗条件

ユーザー手動Overrideの破壊、命名誤判定、Import中の無限再Import、圧縮設定による画質劣化、Build Targetによる挙動差。大量適用前に差分件数、Import時間、Artifact Sizeを記録する。

原典：提供PDF p.11–12、59–60。公式URLの版は出典の追跡用であり、この技術全体のVersion固定ではない。
