---
title: "開発規約をUnityKB内にローカル配置する"
type: decision
status: reviewed
---

# ADR 0004: UnityAgent規約のローカル配置

## Context

従来の`development/`には4件の短縮版があり、規約の詳細を読むにはUnityAgentの外部リンクが必要だった。UnityKBを独立したMarkdown知識基盤として利用するため、規約の本文をVault内に保持する。

## Decision

- UnityAgent`docs/standards/`の原文24文書を、`development/`へ実ファイルとして配置する。
- ファイル名をkebab-caseへ変換し、`ShaderPerformance/`を`shader-performance/`へ変換する。関連するPath参照もローカルパスへ変更する。
- 旧4件の要約ノートは重複のため削除し、索引は実ファイルを直接指す。
- UnityAgent固有の3件は参照用として保持し、UnityKBの強制規約やエージェント実行命令にはしない。
- 移植元のCommit・ファイルをProvenanceに残す。自動同期は行わず、採用判断を伴う変更はPRでレビューする。

## Consequences

- UnityKBから元の規約全文を読める。外部Repositoryの変更で内容が無断変更されない。
- 重複した規約の改訂ズレを避けるため、UnityKBで利用する正本はローカルファイルとする。元は出典/比較対象に限定。
- 移植直後は`draft`であり、各規約のUnityKBにおける採用レビューが別途必要。

## Evidence

- [移植記録](../provenance/unityagent-policy-import.md)
- [規約索引](../../development/README.md)
