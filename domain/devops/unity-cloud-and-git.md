---
title: "UVCS・Asset Manager・Build Automationの採否判断"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  []
---

# UVCS・Asset Manager・Build Automationの採否判断

## 原典に記載された各サービス

| 製品・機能 | 原典における用途 | PDF |
| --- | --- | --- |
| Unity Version Control（UVCS） | Shelve/Branch Switch、Smart Locks、Manual Checkoutなど | p.97–102 |
| Unity Asset Manager | 共有Assetのタグ・履歴・依存関係表示・Editor連携 | p.102–105 |
| Unity Build Automation | リポジトリ連動Build、Build History、ログ・Artifact取得 | p.105–109 |
| Unity Build Server | 自社Build Machine向け浮動Licenseの管理 | p.109–110 |

## GitHub運用との境界

現行のUnityKBと開発リポジトリはGitHubを使用。PDFのUVCS機能は**導入候補の比較材料**に留める。GitHubをUVCSへ移行する操作、Cloudへのアセットアップロード、Service購入・認証設定は行わない。

## 実務採用の検討

- UVCS Smart Locksは非Merge可能なBinary Assetの衝突対策。ただしGit LFSや既存ロック運用との重複を比較する。p.97のパッケージ2.7.1以降の説明はUVCS Package固有でありUnity Editorの一般仕様ではない。
- Asset ManagerはDCC素材の共有・検索・重複排除に使えるが、既存Git/Resource Centerとの責務が重なる可能性がある。Storage権限とアクセス境界を評価する。
- Build AutomationはCIの代替または補完。Platform SDK・License・Secret・コスト・Build再現性を比較。原典p.105の「Unity 6.1からのEditor統合」は資料時点のVersion固有の記載であり、別Versionまで推測して拡張しない。
- Build Serverはライセンス管理構成が前提。単一開発機や小規模CIでは導入コストを超える便益があるか検討する。

## PoC

GitHub Actionsによる既存BuildをBaselineとし、同じCommit/Profile/TargetでBuild時間、待機時間、失敗率、Artifact再現性、CI運用コストを比較。採用前にConsole SDK・契約・使用許諾の対応を公式情報で確認する。

原典：提供PDF p.97–110。サービスの現行価格・Console対応・稼働テストは未検証。
