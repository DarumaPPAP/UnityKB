---
title: "ADR 0003: GitHub Private Remoteを必須にする"
type: decision
status: reviewed
---

# ADR 0003: GitHub Private Remoteを必須にする

## Context

[ADR 0002](0002-git-required.md)でローカルGitが必須となったが、利用者の運用ではGitHubがGitの共通基盤であり、ローカルGitだけでは要件を満たさないと明示された。

## Decision

- `DarumaPPAP/UnityKB`というGitHub Private Repositoryを必須のリモートとする。Publicは禁止。
- ローカルVaultはGit Working Tree、GitHubの`main`は共有・復旧の基準Branchとする。
- 初回Commit、GitHubへの明示Push、Private/Default Branch/main SHAの確認、Actions成功を導入完了条件とする。
- GitHub ActionsはPRとmain PushでValidator・回帰テストを読み取り専用実行する。自動Merge・自動Pushはしない。
- Validatorは通常オフラインでGitHub URL（S10）を確認。`--verify-remote`は明示的な導入受入テストとして実GitHubを確認する。
- UnityAgentとResource CenterのRepositoryは変更しない。

## Alternatives

| 案 | 判断 |
| --- | --- |
| ローカルGitだけ必須 | 不採用。共有基盤・リモート復旧が運用要件 |
| GitHub Public | 不採用。内部メモや未公開実験の漏えいリスク |
| GitHub Private + 手動Push / PR / 読み取りCI | 採用。誤変更を避けつつ履歴とCIを確保 |

## Risks & Boundaries

- GitHub接続・CLI認証・Privateの権限がないと導入完了しない。
- GitHubへの到達性・Private状態は通常のオフラインS10だけでは保証されず、`--verify-remote`による確認が必要。
- Commit/Push・PR Mergeはユーザーの明示操作で実行。GitHub Rulesetの実際の強制可否はプラン依存。
- GitHub Privateだけでは完全なバックアップではない。別媒体コピーと復旧テストを別途実施。

## Evidence

- [システム仕様](../unity-spec.md) 第9章・11章。
- [導入手順](../../README.md)、[Rollout](../rollout-plan.md)。
- [GitHub CLI公式](https://cli.github.com/manual/gh_repo_create)。

## Reconsideration

保存先の所有者・機密性・チーム運用の要件が変わった場合にのみ、GitHub移行手順を別途設計する。
