---
title: "UnityKB導入・受け入れ計画"
type: standard
status: draft
---

# UnityKB導入計画（GitHub必須・v1.2）

GitHub Private Repositoryへの初回PushとActions成功まで導入完了としない。旧ローカルGitのみ完了とした判断は[ADR 0003](decisions/0003-github-required.md)で置換した。

## Phase A：GitHubでの初期実装（既存Private Repository）

- [x] `DarumaPPAP/UnityKB`をGitHub Webで作成。Private、Default Branch `main`を確認。
- [ ] 初期実装を`feature/unitykb-bootstrap` Branchへ反映してPull Requestを作成。
- [ ] PR差分とGitHub Actionsの`UnityKB Validation`を確認。
- [ ] **利用者が明示的に承認した後に限り**PRをMerge。

## Phase B：WindowsのVault・GitHub連携

- [ ] Git for Windows、Python、Obsidianを準備。
- [ ] `D:\Knowledge\UnityKB`にGitHubから`git clone`する（既存フォルダを上書きしない）。
- [ ] `git remote -v`で`DarumaPPAP/UnityKB`のoriginを確認。
- [ ] `check-vault.cmd`・回帰テストでERROR 0を確認。
- [ ] GitHubのWebでPrivate設定・main・CI成功を確認（必要ならCLI `--verify-remote`）。

## Phase C：Obsidian

- [ ] Vaultを開いてWikilinks OFF、相対リンク、添付先、temp除外を確認。
- [ ] `home.md`から`topics.md`と仕様へ移動できる。
- [ ] テストノートを`inbox/`に作成し、Branch/PR→CI確認→明示Mergeの運用を確認。
- [x] `docs/standards/`の原文を`development/`へローカル配置（命名規則変換・参照先更新）。
- [ ] `development/`の移植規約ドラフトをレビューし、UnityKBで採用する項目を判断する。

## Exit Criteria

`--pre-commit`のみのPASS・PR未Merge・GitHubからのClone未完了・Private/Default Branch未確認・Actions未成功の状態を導入完了としない。ローカルの静的PASSは実機・Rendering・Unity APIの正確性を保証しない。
