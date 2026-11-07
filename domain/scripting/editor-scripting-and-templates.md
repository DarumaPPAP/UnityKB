---
title: "Inspector属性・Editor Menu・ScriptTemplate"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  - "https://docs.unity3d.com/Manual/intro-to-scripting.html"
---

# Inspector属性・Editor Menu・ScriptTemplate

## Editor拡張の最小構成

原典p.76–79はSerializeField、Range、Tooltip、Header、Space、RequireComponent、HelpURL等でInspectorの入力ミスを減らす方法を紹介。Custom Editor/Windowが必要ならUI ToolkitまたはIMGUIから既存環境・実装コストに応じて選択する。

原典p.80のMenuItemはEditorメニュー項目の簡単な入口。変更操作ではUndo対応・選択無し・複数選択を明示する。**静的メソッドが必要なAPIだからといってプロジェクト全体をstatic中心に設計しない**。

## スクリプトテンプレート（p.81）

繰り返す名前空間、using、Update関数などの初期形をScriptTemplateで統一できる。原典はAssets/ScriptTemplatesにプロジェクト固有のOverrideを置く方法を説明する。Editorインストール配下のテンプレートを直接変更するとUpdateで破棄・他プロジェクトへ波及するリスクがある。

## 判断・検証

- 標準Inspector属性で済む場合は独自描画コードを増やさない。
- ScriptTemplateはコード規約を補助するが、規約の正本は[development](../../development/README.md)に置く。
- 使用Editorで新規C# Scriptを作成し、ファイル名・namespace・改行形式・Unity Compileが期待どおりか検証する。
- MenuItemの誤実行を防ぐ必要があればConfirm/Validateを別途設計。

原典：提供PDF p.28、p.76–81。対象EditorでのScriptTemplate実験は未実施。
