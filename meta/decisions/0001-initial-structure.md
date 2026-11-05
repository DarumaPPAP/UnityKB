---
title: "ADR 0001: UnityKB初期構成"
type: decision
status: draft
---

# ADR 0001: UnityKB初期構成

> 本ADRは提供された仕様書から起こした**記録案**。作成時点の原ADRそのものではなく、独立した承認があったと解釈しない。

## Context

Unityの知識・Versionごとの変更・個人開発規約・実機検証と既存のResource Centerを混ぜず、継続更新できる形式が必要。

## Decision Drivers

内容の重複抑制、通常Markdownによる可搬性、出典と実測の分離、少ない初期運用負荷、既存UnityAgentからの独立性。

## Alternatives

| 案 | 評価 |
| --- | --- |
| Obsidian Vault + Git + Markdown/YAML | 採用。独自DB不要で編集・差分管理が容易 |
| Versionごとに技術情報を全複製 | 不採用。重複と陳腐化が起きやすい |
| 専用RAG/MCP/ベクトルDBを最初から構築 | 不採用。初期要件に対して過剰 |
| UnityAgentやResource Centerへ知識を直接合流 | 不採用。正本の責務が曖昧になる |

## Decision

正本はローカルVault兼Git Working Tree。フォルダは主題/責務、YAMLはVersionと検証状態。`domain/version/`には差分のみ。初期同期・GitHub接続は手動、Agentへの自動書込はしない。Obsidianは編集UIとして利用する。

## Consequences

Obsidian設定とGit初期化、バックアップ、静的Validatorの運用が必要。相対リンクの移動時にはS3検査を行う。Git履歴は唯一のバックアップではない。

## Evidence

- [UnityKBシステム仕様v1.0](../unity-spec.md)（2026-11-05付、提示済み仕様に基づく）
- Unity公式Version資料・Obsidian/Git資料は[仕様書13章](../unity-spec.md)に記載。

## 起草時に参照したRelease段階（後から更新する情報）

2026-11-05付の[提供仕様13章](../unity-spec.md)には、`6000.7`はBeta、`7000.0`はAlphaとして記録されている。将来の段階変更は公式資料で再確認する。これは検証済みVersionノートを生成する指示ではない。

## Reconsideration

記事が増えて検索性に問題が生じた、手動同期が過大になった、Version重複が拡大した時点。最初から拡張しない。
