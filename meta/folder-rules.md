---
title: "UnityKB分類ルール"
type: standard
status: reviewed
---

# UnityKB分類ルール

正本の詳細は[システム仕様 2章](unity-spec.md)。本文は短い判定表として使う。

| 判断 | 正本の場所 |
| --- | --- |
| 個人が守るC#・設計・テスト・Renderingの規約 | `development/` |
| Vault自身の構造/書式/設定/決定 | `meta/` |
| 未整理・根拠未確認・疑問 | `inbox/` |
| Blender等とUnityとの入出力、外部連携境界 | `external-pipeline/` |
| 特定Task中の短期作業メモ | `temp/`（Git除外） |
| Unity Release間の差分・Upgrade・Issue | `domain/version/<release-line>/` |
| 上記以外の技術の仕組み・評価・実験 | `domain/<subject>/` |

**1テーマにつき正本1件**を原則とする。同じ技術が複数分野にまたがる場合は別ファイルへコピーせず相対Markdownリンクを張る。

Versionを主題とする記事は、系統名を`6000.3`、完全Editor Versionを`6000.3.12f1`のように書き分ける。全般的なRenderGraph解説は`rendering/urp/`、そのRelease固有の変更点だけ`version/`に置く。各系統の空フォルダ・ダミーノートは作らない。

技術記事は`title`、`type`、`status`などのPropertiesを持ち、`reviewed`と実機検証を混同しない。命名はファイル・フォルダともkebab-case、例外は固定名`README.md`、`AGENTS.md`、Version系統フォルダ。
