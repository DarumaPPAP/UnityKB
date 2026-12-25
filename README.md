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
| [unitydb-srp-batcher-refactor](.agents/skills/unitydb-srp-batcher-refactor/SKILL.md) | Unity 6以降のSRP Batcher互換性を診断し、既存のRenderer・Material更新処理を改修 |
| [unitydb-urp-render-graph-creation](.agents/skills/unitydb-urp-render-graph-creation/SKILL.md) | Unity 6以降のURPでRender Graph対応のRenderer Feature・Passを新規設計・実装 |
| [unitydb-urp-render-graph-migration](.agents/skills/unitydb-urp-render-graph-migration/SKILL.md) | URPのRenderer FeatureとPassをUnity 6以降のRender Graphへ移行し、旧版の関数を条件コンパイルで保持 |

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

## Codex Plugin（規約Context供給）

UnityKBが規約・参照経路・供給処理を所有する。[開発規約索引](development/README.md)を正本とし、[Plugin内の選択台帳](plugins/unitykb/rule-context-index.json)は入口と選択するリンク名だけを管理する。[Plugin manifest](plugins/unitykb/plugin.json)と[Marketplace](.agents/plugins/marketplace.json)もUnityKB内に置く。GlobalSkills、Project別設定、独自MCPは使用しない。

HookはUnity Project（Assets、Packages/manifest.json、ProjectSettings/ProjectVersion.txtが揃う作業ディレクトリまたは祖先）の新規セッションに限定する。通常時はGitHub APIのmain commitを一度確定し、そのSHAの台帳・既存索引・規約原文を取得する。取得対象はAGENTS.md、開発規約索引、設計原則・Architecture判断・共通レビューChecklist。SessionStartは依頼内容を判定できないため共通開始資料とし、詳細なCoding・Domain資料は既存の作業別参照手順に従う。適用範囲・採用状態・優先順位・権限は変更しない。

Pythonと認証済みGitHub CLI（gh）だけを使用し、Vault全体のClone、Git作業ツリー、MCP接続を必要としない。通信先はgithub.comのDarumaPPAP/UnityKBの読取APIのみ。本文をBase64から復元しGit blob SHA・サイズを照合したうえで、各文書と全体のSHA-256を付けてHook JSONに格納する。取得不能・索引不一致時には部分Contextを出力しない。Unity外ではGitHubへアクセスしない。Pluginは既存のgh認証を利用し、Tokenを取得・保存・表示しない。CodexのGitHub Connectorの認証がそのままghで使用できるとは限らない。

### 初回導入（ユーザー共通）

Codex Desktopの手動Plugin導入を使用する。公開Plugin Directoryへの提出は行わない。Python 3とGitHub CLIを用意し、対象Private Repositoryの読取権限を持つアカウントでGitHub CLIを認証する。

```powershell
python --version
gh auth status --hostname github.com
gh api --hostname github.com --method GET repos/DarumaPPAP/UnityKB/commits/main --jq .sha
```

未認証なら `gh auth login --hostname github.com` で利用者自身が認証する。既存の権限を緩和しない。Marketplaceの追加は、既存Git認証でPrivate Repositoryにアクセスできる場合、マージ済みmainから行える。

```powershell
codex plugin marketplace add DarumaPPAP/UnityKB --ref main --sparse .agents/plugins --sparse plugins/unitykb
```

あるいは配布用Marketplace ZIPを任意の場所へ展開し、展開ルートを `codex plugin marketplace add "<展開ルート>"` に指定する。後者ではRepositoryのCloneは不要。ZIP内のMarketplace相対Pathを変更しない。Desktopを再起動し、Plugins DirectoryでUnityKBのMarketplaceを選びUnityKB Pluginをユーザー単位でインストール・有効化する。`Loading UnityKB rules` のHook定義を確認し、信頼を利用者自身が承認する。旧Project別・CODEX_HOME共通のRule Context Hookを導入していた場合は該当Hookだけ無効化し、二重供給を避ける。

公式契約: [PluginのパッケージとLifecycle Hook](https://developers.openai.com/plugins/build/plugins)、[Hook設定](https://developers.openai.com/docs/config-file/config-reference)。Codex CLI 0.177.1のSourceでもSessionStart・command hookのadditionalContextLimit=0（プレビュー化無効）・onFailure=blockとPLUGIN_ROOT/PLUGIN_DATAを確認した。未信頼・無効・未発火の場合は供給を保証しない。

### 固定Revisionの再実験

インストール後、通常時はmain、比較時はPluginの書込用データディレクトリ（PLUGIN_DATA）に `experiment-revision.txt` を置き、固定SHAを指定する。Hook・Global AGENTS.md・Unity Projectには変更を加えない。比較時はPlugin内の選択台帳から、前回と同じ4資料（開発規約索引・設計原則・Architecture判断・共通レビューChecklist）の原文を固定SHAで取得する。

Codex CLI 0.177.1、Marketplace名unitykb、Plugin名unitykb、portable manifestの場合のデータディレクトリは[固定Sourceのstore.rs](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/core-plugins/src/store.rs)から算出した次のPath。VersionやMarketplace名が異なる場合は実際のPLUGIN_DATAを確認し、推測でフォルダを作成しない。

```powershell
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$dataDir = Join-Path $codexHome 'plugins/data/agent-plugins/d718ebd213d982ffd95ed26896c1cde96b72f2178c5b859bf99d53c07f9aa2d7'
if (!(Test-Path $dataDir -PathType Container)) { throw 'UnityKB Plugin data directory not found. Verify installation and PLUGIN_DATA.' }
$pin = Join-Path $dataDir 'experiment-revision.txt'
Set-Content -LiteralPath $pin -Value '0aae3689a319194145e6d76d20d9939500ef570b' -Encoding utf8
```

実験の前に対象ProjectルートからPlugin packageの `hooks/session_start.py` を `python "<PluginのPath>/hooks/session_start.py" --plain --experiment-revision 0aae3689a319194145e6d76d20d9939500ef570b` で実行し、4文書の原文を確認できる。Desktopでは新規セッションのRolloutを照合する。Hookを無効にした対照試行と有効にした改善試行のModel、Reasoning Effort、Codex Version、初期Project、Asset、プロンプト、規約Revision、その他のHarnessを固定。Documents: 4、Revision、各文書のBEGIN/END境界と全体SHA-256が一致することを確認する。本文が欠落した試行を有効な改善群としない。設計判断・最終Sourceの規約適合・機能品質・Token・時間を比較する。実験終了後は `Remove-Item -LiteralPath $pin` でこの実験設定だけを除去し通常モードへ戻す。

Pluginの回帰テストは `python -m pytest -q tests/test_unitykb_plugin.py` を実行する。Vault検証のテスト（`meta/tools/tests`）とは分け、既存CIで両方を実行する。API応答の模擬検証と実GitHub認証・Codex Desktopでの実Context注入を区別する。後者と実Agent比較は未実施。本文を供給したことはモデルの理解・遵守・Goal完了制御を保証しない。

## Muse Code 1.4（Windows）

UnityKB内では、信頼した作業ツリーの [AGENTS.md](AGENTS.md) と `.agents/skills/` をCodexと共有する。`muse skills list` で確認する。別のUnity Projectへ規約を供給する場合はUnityKBルートで以下を実行する。親フォルダのCodex用manifestと競合しないよう、hooksをMuse Pluginのルートにする。SkillsはPluginに複製しない。

```powershell
python --version
gh auth status --hostname github.com
muse plugins validate ./plugins/unitykb/hooks
muse plugins install ./plugins/unitykb/hooks --scope user
muse plugins inspect unitykb
```

[共通Python](plugins/unitykb/hooks/session_start.py) と [設定](plugins/unitykb/hooks/.muse-plugin/plugin.json) を確認し、非公開規約を扱える環境でのみ `muse plugins approve unitykb:hook:session-start` を実行する。PATH上のPython 3と認証済みghを使用する。Pluginを更新した場合は承認が無効になるため、内容を再確認してapproveを再実行する。

Museのhook環境には `APPDATA` 等が渡らないため、通常シェルでの `gh auth status` 成功だけではhook内の認証を保証しない。hookはWindowsのRoaming AppDataからghの既定設定先（`GitHub CLI`）を再構成する。カスタムの `GH_CONFIG_DIR` はhookへ引き継がれない。実機確認は `muse plugins hook test` か実セッションで行う。

Unity Projectで新規セッションを開始すると、mainの同一SHAから取得・検証した5文書を `MUSE_PLUGIN_DATA_DIR` 内に全文のSHA-256別に保存する。`resume` では取得せず、`clear` / `compact` / `fork` ではポインタを再提示する。標準出力の16 KiB制限に合わせて読取指示・パス・ハッシュを返す。初回は規約のRevisionと文書数を回答させ、ファイルの先頭と照合する。読取不可・取得失敗時は、モデルへ規約適用が未確認であることを伝える。Muse側は常にmain最新を取得し、Codex用のexperiment pinは適用しない。過去のファイルは自動削除しない。使用中のセッション終了後に不要な `unitykb-*` を削除できる。

参照（2026-12-25） [Muse Plugin Hooks](https://meta-models.github.io/muse-code-sdk/1.4/guides/plugins/concepts/hooks/)

## Validator

- S1〜S9: Vault構成、YAML、リンク、Git Index/Commit。
- S10: GitHub `origin`の正しいURL。`--verify-remote`でPrivate/Default Branch/remote SHAの実確認。
- `--pre-commit`: 初回セットアップ専用の例外。最終受け入れには使用不可。
- テスト: `temp/.venv/Scripts/python.exe -m pytest -q meta/tools/tests`。
- 出典・Unity APIの技術的正確性、リンクのアンカー完全一致、外部URLの生存は自動PASSを保証しません。

関連: [仕様](meta/unity-spec.md)、[導入計画](meta/rollout-plan.md)、[GitHub必須ADR](meta/decisions/0003-github-required.md)、[AIルール](AGENTS.md)。

## 未適用項目

本実装はGitHubのPull Requestでレビュー後に`main`へMergeし、その状態をWindowsへCloneして利用します。WindowsのObsidian設定とGitHub認証はローカルで行います。配布物に`.git/`、個人のトークンや秘密鍵は含めません。
