---
title: "UnityKB 開発規約索引"
type: reference
status: reviewed
---

# UnityKB 開発規約索引

UnityAgentの`docs/standards/`を、外部リンクだけに依存せず`development/`以下へ**実ファイルとして配置**しています。移植元: [移植記録](../meta/provenance/unityagent-policy-import.md)。ファイル名はkebab-case、フォルダ名`ShaderPerformance`は`shader-performance`へ変更しました。

**運用状態：** 移植文書は原則`status: draft`です。単に配置されたという理由だけでUnityKBの正式な規約に自動採用しません。採用後に必要な文書をレビューして`reviewed`へ変更してください。原文中のUnityAgent固有名や未移植のSkill/Runtime参照は、UnityKBでは実行命令になりません。

**採用済み（2026-12-09、ユーザー指示）：** [日本語コメント規約](japanese-code-comment-standards.md)と[コメントReview Checklist](comment-review-checklist.md)はChatLLMを含むUnityKB参照時の実装・レビュー規約として適用する。他の移植文書の採用状態は変更しない。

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
