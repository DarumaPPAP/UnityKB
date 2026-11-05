---
title: "ADR 0002: ローカルGitを必須とする"
type: decision
status: superseded
---

# ADR 0002: ローカルGitを必須とする（旧判断）

> **置換済み**：ローカルGitのみで導入完了としていた部分は、GitHub Private Remote必須の[ADR 0003](0003-github-required.md)に変更した。以下は当時の経緯として保持する。

## Context

Gitを後回しにしたObsidian Vault導入では、初回のノート・設定変更の履歴や差分確認が残らない。利用者からGitを最優先かつ必須とする指示があった。

## Decision Drivers

初回から履歴を確保し、規約やAI編集の追跡性を担保する。同期機能とローカル履歴は分離し、誤ってファイルを公開しない。

## Alternatives

| 案 | 判断 |
| --- | --- |
| Obsidian先行・Git任意 | 不採用。初期変更の履歴と差分確認が担保されない |
| Gitを必須にし、初回Commit後にObsidian | 採用。ローカル管理の基礎を先に確立する |
| GitHubへの自動Pushまで必須 | 現時点では採用しない。外部公開範囲とリモート認証は別の判断が必要 |

## Decision

- Git for Windowsを必須依存とし、Vault RootとGit Rootを一致させる。
- 必須の構成ファイルをGit Indexで追跡し、初回Commitを導入の合格条件とする。
- ValidatorのS9はGit無し・未初期化・Root不一致・必須ファイル未追跡・未CommitをERRORとする。
- `--pre-commit`は初回Commit前の検査に限定して未CommitをWARNに緩和するが、Git初期化とIndex追跡は必須。
- `init-git.ps1`は新規の場合のみ安全な初期化と明示Stageを行う。自動Commit・Push・Reset・Force Pushはしない。
- GitHub Private Repositoryは推奨し、接続は利用者が選択する。

## Consequences

Gitがない環境ではVault検証は成功しない。初回にGitとPythonのセットアップが必要になる代わりに履歴無しでの運用開始を防止できる。Windows実機での動作は別途受け入れ確認する。

## Evidence

- [仕様書](../unity-spec.md) 第9章・11章。
- [セットアップ](../../README.md)と[導入計画](../rollout-plan.md)。

## Reconsideration

Git利用が禁止された環境や、読み取り専用配布の用途が生じた場合に別の導入モードを検討する。現行の個人VaultではGit必須を維持する。
