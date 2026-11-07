---
title: "Scene・Inspector・検索の標準ワークフロー"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  - "https://docs.unity3d.com/Manual/intro-to-scripting.html"
---

# Scene・Inspector・検索の標準ワークフロー

## 原典の技術

| 機能 | 目的 | PDF |
| --- | --- | --- |
| Shortcut Manager | キーボード操作の調整、Profile共有 | 8–9 |
| Properties専用Inspector | 選択を変えても対象のInspectorを保持し比較 | 10–11 |
| Scene Visibility / Scene Picking | Activeを変えずに見た目やScene View選択を制限 | 13–16 |
| Asset Preview | Prefab/Mesh/Textureを配置せず確認 | 17 |
| Search / Query Builder | 種別検索（t:scene等）と保存クエリ | 18–20 |
| Inspector Debug Mode | シリアライズされた通常非表示の情報を検査 | 20 |
| Gizmos / Handles | 非描画のTrigger、スポーン点、影響範囲を可視化 | 21–22 |

## 実務の使い分け

1. Scene編集を見やすくするだけならVisibility/Pickingを使用する。GameObjectのActive状態やRendererの有効状態を変更して代用しない。
2. 大量オブジェクトから目的のものを探すならSearchの型フィルターや保存クエリを優先する。
3. GizmoはEditorの調査用途。実機に常駐する診断Overlayや描画コストの削減機能とは区別する。
4. HelpURL、Tooltip、Header、Range、RequireComponentなどの属性を検討してからCustom Inspectorを作る（p.28、76–79）。
5. MenuItemによるカスタム操作はEditor専用の入口。変更操作ならUndo・複数選択・誤操作の保護を考える（p.80）。

## 誤解しやすい点

Debug InspectorはすべてのC# private状態やローカル変数を見せるものではない。Scene VisibilityはPlayerの描画カリングではない。Asset Previewの見栄えは実機画質・性能評価の代替にならない。

出典：提供PDF p.8–22、28–34、76–80。実機未検証。
