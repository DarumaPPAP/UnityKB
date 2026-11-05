---
title: "C#書式・命名・日本語コメント（UnityAgent移植案）"
type: standard
status: draft
source_checked: 2026-11-05
sources:
  - https://github.com/DarumaPPAP/UnityAgent/blob/eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd/docs/standards/CODE_FORMATTING_STANDARDS.md
  - https://github.com/DarumaPPAP/UnityAgent/blob/eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd/docs/standards/JAPANESE_CODE_COMMENT_STANDARDS.md
  - https://github.com/DarumaPPAP/UnityAgent/blob/eb055f1df06dfeafecdc1e1538e3bf8b1ec397bd/docs/standards/TYPE_NAMING_STANDARDS.md
---

# C#書式・命名・日本語コメント（移植案）

> 個人向けUnity規約の移植候補。`status: draft`は内容をUnityKBで採否確認する前の状態を表す。

## 書式

- 波括弧はAllman、インデントはTabを原則とする。ただし、既存プロジェクトの明示Formatter・Styleを優先。
- 読みやすい代入・条件式・関数宣言・短い呼出しは1行。`=`、`&&`、`||`、`?`、`.`で機械的に折り返さない。
- Enumの要素は**1行につき1要素**。既存Enumの順序、数値、公開契約は変えない。
- 変換のための変換をせず、既存コードの無関係な整形・Renameを避ける。

```csharp
public enum E_SAMPLE_STATE
{
    Pending,
    Running,
    Complete
}
```

## 命名

- 新しいTypeの必要性・責務・粒度を決めてから名前を付ける。
- Class / Function / Variableで意味のある名前を選択。NamespaceやTypeとの重複、Role suffix連結、未定義の略語を避ける。
- 既存のPublic/Serialized Contract、Unity Callbackの名前は命名改善だけのために変更しない。
- `Manager`/`Controller`/`Service`/`System`は実際の責務を根拠に選ぶ。

## 日本語コメント

- 自明な代入・判定の逐語訳は書かず、意図・制約・破綻条件・Ownership・寿命・実行順・副作用を中心にする。
- ProductionとLearningのコメント密度を区別する。学習の長い解説は必要ならMarkdownへ移す。
- Serializable Data/DTO/ScriptableObjectのField/Propertyには、意味・単位・値域などデータ契約を説明する日本語コメントを付ける（値名の言い換えは禁止）。
- 未計測の性能効果や、確かめていないUnity内部実装を断定しない。

## 例外と導入判断

上記はUnityAgentの現行規約に由来する。UnityKBでレビュー後に正式規約化し、他のプロジェクトには自動で強制しない。細かい規定の完全な正本は[出典](../meta/provenance/unityagent-policy-import.md)から参照する。
