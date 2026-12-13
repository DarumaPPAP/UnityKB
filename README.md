# UnityKB

Unity開発の知識を、調査 → 検証 → 採用判断 → 維持まで管理するMarkdown Vaultです。

**必須：GitHub Private Repository (`DarumaPPAP/UnityKB`) + ローカルGit + Obsidian + Python。** ローカルGitだけでは導入完了としません。

- GitHubは正規リモート（履歴共有・復旧経路）。ローカルVaultは執筆・編集するWorking Treeです。
- `main`は統合用。導入後の規範変更は原則`feature/*` / `chore/*`等のBranchとPull Requestでレビュー。
- 自動Commit / Push / Merge、Force Push、既存リポジトリへの上書きは禁止。
- GitHub ActionsはPRと`main`へのPushでS1〜S10・テストを読み取り専用で実行します。

## Windows導入（GitHub Web作成済み）

`DarumaPPAP/UnityKB` はGitHubのWeb画面で作成済みです。**新たにRepositoryを作成したり、`git init`で別履歴を作る必要はありません。** `main`へ初期実装のPull RequestがMergeされた後、以下の手順で導入します。

### 1. GitHubからClone（最優先）

[Git for Windows](https://git-scm.com/downloads/win)、Python 3.10以上、[Obsidian](https://obsidian.md/)を用意します。Private RepositoryへのGit認証をWindowsで済ませておいてください。Git Credential Manager等、GitHubが案内する認証手段を利用します。

```powershell
New-Item -ItemType Directory -Force -Path D:\Knowledge | Out-Null
cd D:\Knowledge
git clone https://github.com/DarumaPPAP/UnityKB.git
cd .\UnityKB
git remote -v
git status --short
```

すでに`D:\Knowledge\UnityKB`が存在する場合はCloneで上書きしません。退避・差分確認の後、既存Worktreeの移行方法を判断してください。**ZIPの単純展開からの`git init`は、Web上の既存`main`と履歴が分岐するため推奨しません。**

### 2. 検証環境とローカルチェック

```powershell
py -3 -m venv temp\.venv
.\temp\.venv\Scripts\python.exe -m pip install -r meta\tools\requirements-test.txt
.\temp\.venv\Scripts\python.exe -m pytest -q meta\tools\tests
.\meta\tools\check-vault.cmd
```

S1〜S10のエラー0を確認します。GitHubのPrivate設定はGitHubのWeb画面で再確認してください。到達性・Default Branch・remote SHAを同時に検証する場合だけ、[GitHub CLI](https://cli.github.com/)で認証した上で`check-vault.cmd --verify-remote`を実行します。

### 3. Obsidianを開く

Obsidianで **Open folder as vault** を選択し、`D:\Knowledge\UnityKB`を開きます。`Use Wikilinks`をOFF、相対Markdownリンク、リンク自動更新ON、添付フォルダ`attachments/`、除外`temp/`を確認します。

Obsidian Gitは任意です。初期はAuto commit/sync、Auto pull、空Stage時の全StageをOFFにします。

### 4. GitHub側のCIを確認

GitHubのActionsタブで`UnityKB Validation`が成功していることを確認します。CIは読み取り専用の静的検証とPython回帰テストであり、Unity Editorや実機テストは行いません。

## 運用

新しい技術知識は`inbox/`→`domain/`、共通の個人規約は[`development/`](development/README.md)へ整理。UnityAgentの規約は外部リンクだけでなく本文をローカル配置しており、参照用文書と採用候補を区別します。Version固有の変更・不具合だけ`domain/version/<major.minor>/`に分類します。汎用知識には`unity_versions`を付けません。Version付き公式ドキュメントURLはあくまで出典の追跡用です。正本は重複させません。

## Agent Skills

`.agents/skills/<skill-name>/SKILL.md` に作業手順を配置しています。SkillはAgent向けの指示であり、スクリプトによる自動収集・自動同期・編集権限の付与ではありません。

| Skill | 担当 |
| --- | --- |
| [unitydb-entry](.agents/skills/unitydb-entry/SKILL.md) | 技術資料から知識ノートを新規登録・更新 |
| [unitydb-evidence-review](.agents/skills/unitydb-evidence-review/SKILL.md) | 技術的主張の根拠と検証状態を監査（原則読み取り） |
| [unitydb-overlapping-check](.agents/skills/unitydb-overlapping-check/SKILL.md) | ノート間の重複・矛盾・陳腐化候補を検出（原則読み取り） |
| [unitydb-release-diff](.agents/skills/unitydb-release-diff/SKILL.md) | Editor/PackageのVersion差分と移行影響を調査 |
| [unitydb-result-record](.agents/skills/unitydb-result-record/SKILL.md) | 実験・Profiler・Benchmarkの条件と結果を記録 |
| [unitydb-tech-source](.agents/skills/unitydb-tech-source/SKILL.md) | `domain/**/tech/<技術名>/source/` の外部Reference Source取込 |

資料の解説は`entry`、元コードの複製は`tech-source`で分離し、測定されていない性能値は`result-record`で作成しません。レビューSkillの結果を自動的に`status: reviewed`や実機検証済みへ昇格させません。変更時は対象ファイルの差分とValidator/CIを確認し、**明示された承認なくMergeしません**。

```powershell
# 通常はまず差分と検査
git status --short
.\meta\tools\check-vault.cmd
# 規範・構造変更はBranch/PRでレビュー。対象ファイルだけStage
# git switch -c chore/<task-name>
# git add -- <対象ファイル>
# git diff --cached
# git commit -m "..."
# git push -u origin chore/<task-name>
# gh pr create --base main --head chore/<task-name>
```

PRのMergeはユーザーが内容・CIを確認した後に明示的に行います。Force PushとAuto Mergeは行いません。GitHub Branch保護/Rulesetはプラン条件を確認して可能な場合に設定します（未設定なら手動の運用ルールを維持）。

## Codex共通の規約Context供給

UnityKBが規約参照経路と供給処理を所有する。[開発規約索引](development/README.md)を正本とし、[セッション選択台帳](meta/tools/rule-context-index.json)には入口と選択するリンク名だけを記録する。各規約のPath・本文・採用状態を別Repositoryへ複製しない。

[規約供給ツール](meta/tools/rule_context_index.py)はUnity Project（Assets、Packages/manifest.json、ProjectSettings/ProjectVersion.txtが揃う作業ディレクトリまたは祖先）の新規セッションだけを対象にする。通常時はorigin/mainを完全SHAに固定し、そのRevisionの台帳・索引・規約原文を読む。必要なGit objectのみ取得し、Pull・Checkout・Pushは行わない。既存の認証・権限を維持する。取得不能・索引不一致では失敗を明示する。Unity外ではGitにアクセスしない。

供給対象はAGENTS.md、開発規約索引、索引にある設計原則・Architecture判断・共通レビューChecklist。SessionStartでは依頼内容を判定できないため、これらは共通の開始資料とし、詳細なCoding・Domain資料は既存の作業別参照手順に従う。局所変更に新しい設計Gateを追加しない。規約の採用状態、権限、優先順位、Review要件は変更しない。

### 初回導入

Codex CLI 0.177.1の[SessionStart](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/hooks/src/events/session_start.rs)・[Hook設定](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/protocol/src/hooks.rs)の契約を利用する。PythonがPATHにあり、UnityKBの正規リモートへアクセスできる環境で、Codexを終了してUnityKBルートから実行する。

```powershell
python meta/tools/rule_context_index.py --install
```

実効CODEX_HOME（未設定時はホームの .codex、必要なら `--codex-home` を指定）のhooks.jsonに `Rule Context (global)` を登録する。既存の同名単独Hookは置換し、他のHook・AGENTS.mdを維持する。初回変更前のhooks.jsonを `hooks.json.rule-context.bak` に保存する。UnityKBのScriptを直接呼ぶため、CODEX_HOMEや各ProjectにLoader・台帳をコピーしない。Codex側で定義と信頼状態を確認し、ユーザー自身が承認する。以前のProject別Hookは二重供給を避けるため無効化する。旧共通版のコピーは使用しなくなるが、自動削除しない。

`additionalContextLimit: 0` はcommand hookの追加Contextのプレビュー化を無効にし、`onFailure: block` は実行失敗時の続行を抑止する。未信頼・未発火の場合まで保証しない。起動時の供給と規約の理解・遵守は別の検証対象である。

### 固定Revisionの比較実験

以前のSTARFALL実験と同じ4資料（開発規約索引・設計原則・Architecture判断・共通レビューChecklist）を供給するには、同じ共通Hookを実験モードに切り替える。対象Revisionは手元に取得済みであること。台帳は現在のUnityKBから読み、文書のリンク解決と原文は指定Revisionから取得する。

```powershell
python meta/tools/rule_context_index.py --install --experiment-revision 0aae3689a319194145e6d76d20d9939500ef570b
```

対象Unity Projectで新規セッションを開始し、前回と同じ初期状態・プロンプト・Model・Reasoning Effort・Codex Version・他のHarnessを維持する。比較終了後は通常の `--install` で戻す。HookのRolloutに含まれるRevision、Documents: 4、各文書のBEGIN/END境界、原文、SHA-256、END RULE CONTEXTを照合する。固定Revisionの原文を直接表示して照合する場合は、Projectルートから次を実行する（UnityKBの配置先が異なれば置き換える）。

```powershell
python D:/Knowledge/UnityKB/meta/tools/rule_context_index.py --experiment-revision 0aae3689a319194145e6d76d20d9939500ef570b
```

供給が欠落した試行を有効な改善群としない。設計判断、Source Review、設計欠陥、機能品質、Token、時間を比較する。機能検証と規約適合を独立評価する。Windows/Codex Desktopでの実Hook発火・Context注入・実Agent比較は未検証。モデルの規約遵守、Compaction後の保持、Goal完了制御は保証しない。

回帰検証は既存の `python -m pytest -q meta/tools/tests` に統合する。

## Validator

- S1〜S9: Vault構成、YAML、リンク、Git Index/Commit。
- S10: GitHub `origin`の正しいURL。`--verify-remote`でPrivate/Default Branch/remote SHAの実確認。
- `--pre-commit`: 初回セットアップ専用の例外。最終受け入れには使用不可。
- テスト: `temp/.venv/Scripts/python.exe -m pytest -q meta/tools/tests`。
- 出典・Unity APIの技術的正確性、リンクのアンカー完全一致、外部URLの生存は自動PASSを保証しません。

関連: [仕様](meta/unity-spec.md)、[導入計画](meta/rollout-plan.md)、[GitHub必須ADR](meta/decisions/0003-github-required.md)、[AIルール](AGENTS.md)。

## 未適用項目

本実装はGitHubのPull Requestでレビュー後に`main`へMergeし、その状態をWindowsへCloneして利用します。WindowsのObsidian設定とGitHub認証はローカルで行います。配布物に`.git/`、個人のトークンや秘密鍵は含めません。
