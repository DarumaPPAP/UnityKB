---
name: unitydb-evidence-review
description: UnityKBの記事や技術主張について、根拠の正確性、再現性、UnityやPackageのVersion依存、性能数値、事実と推論の混同をレビューしたいときに使う。新規資料の登録やSourceファイルの取込は担当しない。
---

# UnityKB Evidence Review

## 適用範囲

- **担当**: 既存記事または提示された主張の証拠強度・条件・誤解を監査する。**初期状態は読み取り専用**。
- **非担当**: 資料をノートへ新規登録する`unitydb-entry`、ノート間の重複/矛盾を横断的に調べる`unitydb-overlapping-check`、Release差分を網羅収集する`unitydb-release-diff`。
- 「根拠が正しいか」と「実務で採用すべきか」は別判断とする。

## 入力

対象ノート、主張または技術資料、必要なら対象Unity Editor・Package・Render Pipeline・Platform・計測条件。情報が不足するときは確認可能な事実だけ評価し、環境不明による限界を明示する。

## 手順

1. `AGENTS.md`、`meta/unity-spec.md`と対象記事を読む。主張を短い検証可能な単位に分解し、重要度の高い結論・API・性能値を優先する。
2. 各主張の根拠を原典にたどる。原典記述と引用範囲が一致するか、Source Codeなら該当Commitと実装行を確認する。Webの二次解説だけではAPIの存在や内部実装を確定しない。
3. **証拠の種類**を明示する: `confirmed_by_source`（原典記載）、`static_inspection`（コード確認）、`measured`（条件付き実測）、`inference`（推論）、`unsupported`（根拠不足）、`not_checked`（確認不能）。この語彙はレビュー内の表示用であり、Vaultの`status`列挙値へ追加しない。
4. 対象Version・Package・Pipeline・Graphics API・Hardware・機能フラグを見直す。資料のURLが特定版でも、その知識全般のサポートVersionを意味するとは扱わない。異なるVersionの事実を無条件に混ぜない。
5. 性能値はBaseline、変更条件、測定対象（CPU/GPU/Memory）、Hardware、測定回数・統計、画質・副作用を確認する。著者のベンチマーク値とUnityKBでの実測は明確に分ける。
6. 競合する原典や反例があれば、主張の範囲が違うのか、仕様変更・測定条件差なのかを調べる。確認できない場合は双方の主張と未解決点を残す。
7. 結果を**問題がある主張だけ中心に**報告する。問題のない行を長々と再掲しない。修正案には正確な文面と出典を添え、対象ノートの無断上書きはしない。
8. ノート更新が明示された場合のみ該当箇所を最小変更し、必要なValidator/CIを実行する。レビューだけで`status: reviewed`へ昇格させない。Compile、実機、性能検証の実施を仮定しない。

## レビュー出力

| 項目 | 記載すること |
| --- | --- |
| 対象 | ノートのパス・主張 |
| 判定 | confirmed_by_source / static_inspection / measured / inference / unsupported / not_checked |
| 原典 | URL・ページ/該当箇所・Commit・確認日（確認できたもののみ） |
| 適用範囲 | Version / Pipeline / Platform / 条件 |
| 問題 | 誤引用、条件漏れ、推論の断定、測定の不公平さなど |
| 修正提案 | 差し替え文、根拠、必要な追加検証 |

## 完了報告

採用に影響する重大な誤り、未解決・未検証項目、確度、修正候補、実施した変更があれば差分とPRを報告する。根拠の不足を「誤りと証明済み」と短絡しない。
