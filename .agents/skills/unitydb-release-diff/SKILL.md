---
name: unitydb-release-diff
description: Unity Editor、URP、DOTS等のPackageのVersion変更、Breaking Change、既知IssueやUpgrade影響を一次資料から比較し、UnityKBのversionノートと関連Domain記事への反映候補を作るときに使う。一般的な記事登録や実測の記録には使わない。
---

# UnityKB Release Diff

## 適用範囲

- **担当**: 明示されたUnity Editorのリリース系統間、または指定Package Version間の**差分**を調査する。既存ノートへの影響を示す。
- **非担当**: 技術の全般説明（`unitydb-entry`）、証拠監査だけの依頼（`unitydb-evidence-review`）、実験数値登録（`unitydb-result-record`）。
- Versionノートは機能紹介のコピー先ではなく、Versionで変わった事実の置き場所。

## 入力

比較対象`from`/`to`のUnity Editorリリース系統またはPackage名と正確なVersion、対象分野・Platform（任意）。片方だけの指定なら「新しい版で何が変わったか」を明確に定め、対象が現在実在することを一次資料で確認してから進む。

## 手順

1. `AGENTS.md`、`meta/unity-spec.md` 3章、`meta/folder-rules.md`、既存の`domain/version/`と関連`domain/`記事を確認する。同一差分が記録済みなら追記・修正を優先する。
2. **Version識別**: EditorのRelease Line（例: `"<release-line>"`）と完全なEditor Version（例: `"<full-editor-version>"`）、Package Versionを別の軸として扱う。URLで指定されたマニュアル版だけからAPIの導入Versionを断定しない。
3. **一次資料を比較**: 公式Release Notes、Upgrade Guide、Package Changelog、API Reference、公式Source・Issueを調べ、変更の発生した正確な区間を記録する。資料が不明・未公開・アクセス不能なら未確認として報告する。
4. 変更を`new`（新機能）、`changed`（挙動変更）、`deprecated`、`removed`、`fixed`（不具合修正）、`migration`（移行対応）、`known_issue`に整理し、直接観測できた事実と推定を区別する。
5. 各変更に「影響するAPI/Package/設定」「導入・廃止・修正されたVersion」「Pipeline・Platform条件」「既存UnityKB記事」「移行時の対策」「根拠」を紐付ける。適用Versionが確認できない事項は広く断定しない。
6. Unity Editorに固有の差分ノートが必要な場合だけ`domain/version/<release-line>/`に作る。`meta/templates/release-note.md`、`meta/templates/known-issue.md`に従い`release_line`（ダブルクォート）、`release_stage`、`source_checked`、`sources`を記録する。Alpha/Beta/正式版は混ぜない。確認しないVersionの空フォルダを作らない。
7. Package単独のVersion差分は自動的にEditorリリース系統へ割り当てず、**主題に対応するDomain正本へVersion条件付きで記録**する。特定Releaseに含まれたことを公式資料で確認した場合だけVersionノートにリンクする。
8. 一般的な技術説明は既存のDomainノートへリンクするだけにし、長文を複製しない。リンク修正・既存記事への影響を`unitydb-overlapping-check`で見直せる形に整理する。
9. 文書更新が認可された場合のみ最小差分をCommit/PRにする。`python meta/tools/check_vault.py`、`python -m pytest -q meta/tools/tests`、`git diff --check`で静的検証する。Unity実機での後方互換性は実測無しに保証しない。

## 差分レポート形式

| 項目 | 出力 |
| --- | --- |
| 比較 | from → to、EditorとPackageの区別 |
| 種類 | new / changed / deprecated / removed / fixed / migration / known_issue |
| 影響 | API・Pipeline・Platform・対象記事 |
| 原典 | 公式URL、具体的な記載箇所、確認日 |
| 移行 | 必要な変更、代替APIや回避策（確認できたもののみ） |
| 状態 | 確認済み / 推定 / 未確認 / 実機未検証 |

## 完了報告

比較Versionと公式根拠、重要なBreaking Change、既存ノートへの影響、追加したVersion差分ノート、未確認事項、検証結果、PR・Merge状態を報告する。
