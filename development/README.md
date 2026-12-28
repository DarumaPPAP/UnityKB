---
title: "UnityKB 開発規約索引"
type: reference
status: reviewed
---

# UnityKB 開発規約索引

UnityAgentの`docs/standards/`を、外部リンクだけに依存せず`development/`以下へ**実ファイルとして配置**しています。移植元: [移植記録](../meta/provenance/unityagent-policy-import.md)。ファイル名はkebab-case、フォルダ名`ShaderPerformance`は`shader-performance`へ変更しました。

**運用状態：** 移植文書は原則`status: draft`です。単に配置されたという理由だけでUnityKBの正式な規約に自動採用しません。採用後に必要な文書をレビューして`reviewed`へ変更してください。原文中のUnityAgent固有名や未移植のSkill/Runtime参照は、UnityKBでは実行命令になりません。

**採用済み（2026-12-09、ユーザー指示）：** [日本語コメント規約](japanese-code-comment-standards.md)と[コメントReview Checklist](comment-review-checklist.md)はChatLLMを含むUnityKB参照時の実装・レビュー規約として適用する。他の移植文書の採用状態は変更しない。

## 作業別の参照と適用

規約の取得・適用は現在の依頼に必要な範囲で行う。UnityKB自身の編集手順と、参照先Projectの開発規約を区別する。

### 参照先の選択

| 作業 | 参照する資料 |
| --- | --- |
| C#の実装・改修・Sample・Review | [Coding](coding-standards.md)・[日本語コメント](japanese-code-comment-standards.md)・[コメントChecklist](comment-review-checklist.md)の該当箇所 |
| 新規Feature/Systemの設計・責務や状態所有の変更・主要な技術選定 | [設計原則](engineering-design-principles.md)・[Architecture判断](architecture-decision-policy.md)・[Architecture規約](architecture-standards.md)の該当箇所 |
| 新規C#の書式・命名、既存コードの該当箇所の改修・Review | [Formatting](code-formatting-standards.md)・[Type Naming](type-naming-standards.md)の適用対象。既存契約とProject規約を優先する |
| 実装後のSource Review・設計Review | [共通レビューChecklist](review-checklist.md)・[Antipattern Policy](csharp-antipattern-policy.md)・[Antipattern Rules](csharp-antipattern-rules.md)の該当項目 |
| Rendering・UI・大量処理・その他の技術判断 | 下記のRendering規約または[Domain索引](../topics.md)から対象Version・機能に関連する資料 |

該当する複数の行を組み合わせる。局所的な修正や短いSampleでは、変更に関係しないArchitecture資料やDomain資料を一律に要求しない。

### 参照完了の条件

- 索引・見出し・検索結果は資料選択の入口とする。選択した規約は、判断に必要な本文、条件、例外、関連する参照先まで読む。見出しだけ、キーワード一致行だけ、固定件数の抜粋だけで適用済みとしない。出力が途中で切れた場合は必要箇所を追加取得する。
- 採用状態を確認する。明示指示・AGENTS.mdが要求する参照と適用は行い、draft資料も関連する設計・Reviewの判断資料として使用する。ただし、draft全体を正式採用済みと扱わず、明示指示で適用される規約と参考判断を区別する。取得不能・規約の競合・適用上の不明点は明示する。

Good Code / Bad Codeは該当規約の適用例として、前提・差分・理由・例外を合わせて参照する。例の型名、数値、構造、APIを別の要求にそのまま固定しない。Bad Codeは特定の問題を示す教材であり、Good Codeは示された条件での選択例である。コード断片では説明対象外の宣言・using・呼出元を省略することがある。既存契約・適用条件・実測の確認を例だけで代替しない。

### 実装前の判断

局所改修では、期待する挙動と実際の差が生じる箇所を、対象の設定・参照先から値を読み書きする既存処理まで追う。既に要件を満たす場合は変更を加えない。許可範囲内の設定や参照の修正で解決する場合は、共有Assetの他の利用先への影響を確認し、同じ値を強制するコードを重ねない。実行時に値が上書きされる場合は、書き込み元と本来の所有者を確認して修正箇所を選ぶ。

新規Feature/Systemや主要な技術選定では、構造の決定・実装より前に上記の関連設計資料を確認し、[Architecture判断](architecture-decision-policy.md)のScopeと出力に従って必要な深さで設計する。設計のみの依頼も対象とする。SessionStart等による原文供給や資料取得自体を設計規約適用の証拠とは扱わない。

- 現在の要求と既存契約から責務・Ownership・変更軸・依存方向を決め、その境界を満たすProjectの既存実装・Asset・Unity標準Component/APIを利用する。管理・制御の責務が必要なら採用する。新規TypeやFile数を削減することを目的にしない。
- 主要な独自実装や標準方式の置き換えは、代替候補、必要性、保守・Authoring・性能上の代償を採用前に整理する。責務、状態の所有者、Lifetime、型の意味、依存方向を明確にし、ファイル数やコード量を減らすためだけに異なる責務・データ契約を統合しない。
- 性能を理由に方式を採用する場合は、関連Domainの計測指針に従い、比較条件と検証方法を定める。未計測の効果は仮説とし、重要な採用判断や改善効果の比較は既存のdevelopment-verification Skillを利用する。

Feature / Systemの設計では、実装前に型・責務・File / Folder配置・主要依存・重要な分割と統合の判断を確定し、既存の設計資料や作業記録に簡潔に残す。設計のみの依頼はその成果物の提出で完了し、実装へ進まない。事後の説明を事前の判断証跡と扱わない。Local BehaviorはArchitecture判断のFast Pathを維持し、許可済みの実装に追加の承認待ちを設けない。

### 提出前の確認

- 最終Source（新規ファイルは全体、既存改修は変更箇所と関連契約）を読み直し、要求、採用した設計、適用規約と照合する。上記の該当Checklistを使い、責務・状態所有・型の意味、標準機能の再利用、命名・Formatting・コメントを確認する。参照済み規約の不遵守は依頼範囲内で修正する。
- 機械的に検証できる項目は利用可能な既存のCompiler・Analyzer・Formatter・Test・CI等で確認する。機能テスト・Build成功やsummaryの存在確認だけで設計・規約Reviewを完了扱いしない。性能を含む実測と静的判断を区別する。
- 設計・実装・Reviewの報告では必要な範囲で参照した資料・Revision・適用箇所、重要な採用理由、確認結果、未確認事項を示す。既存の設計資料・報告へ統合し、形式のためだけに追加ファイルや検証基盤を作らない。

## 設計とC#

- [設計原則](engineering-design-principles.md) / [Architecture判断](architecture-decision-policy.md) / [Architecture規約](architecture-standards.md)
- [Coding](coding-standards.md) / [Formatting](code-formatting-standards.md) / [Type Naming](type-naming-standards.md)
- [日本語コメント](japanese-code-comment-standards.md) / [コメントChecklist](comment-review-checklist.md)
- [C# Antipattern Policy](csharp-antipattern-policy.md) / [C# Antipattern Rules](csharp-antipattern-rules.md) / [共通レビューChecklist](review-checklist.md)

## Rendering・Shader

- [Rendering Standards](rendering-standards.md) / [Shader Performance Standards](shader-performance-standards.md)
- [Shader Branching Policy](shader-performance/branching-policy.md) / [Variant Policy](shader-performance/variant-policy.md) / [URP Policy](shader-performance/unity-urp-policy.md)
- [Shader Review Gate](shader-performance/shader-review-gate.md) / [Rule Catalog](shader-performance/rule-catalog.md) / [Architecture Matrix](shader-performance/architecture-matrix.md)
- [Severity Model](shader-performance/severity-model.md) / [Refactor Policy](shader-performance/refactor-policy.md)

## UnityAgent固有の参考文書（UnityKBの規範ではない）

- [Context Engineering](context-engineering.md)
- [Skill Authoring Standard](unity-skill-authoring-standard.md)
- [Beautiful Definition Integration](beautiful-definition-integration.md)

各資料の本文にある元Repositoryのパスは出典識別用です。UnityKBではローカルに配置した文書を参照してください。自動同期は行いません。
