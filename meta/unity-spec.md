---
title: "UnityKB システム仕様"
document_version: "1.2.2"
type: standard
status: reviewed
created: 2026-11-05
updated: 2026-11-09
project_root: "D:\\Knowledge\\UnityKB"
tags:
  - unitykb
  - specification
---

# UnityKB システム仕様 v1.2.2

UnityKBの構造・分類・運用の規範。決定の経緯は [ADR 0001](decisions/0001-initial-structure.md)、導入手順と受け入れ確認は [rollout-plan](rollout-plan.md) を参照する。仕様の本文には継続的に有効なルールを記し、特定日付のリリース状況・一次資料は履歴および参考資料として分離する。

> **文書の状態**：本書は設計仕様の改訂版（v1.2.2）。`status: reviewed`は文書を見直したことを表し、Vaultへの実配置、GitHub接続、Obsidian設定、検証ツールの実装・実行が完了したことを意味しない。実環境への適用はRollout Planで判定する。

## 1. 目的・成果物・基本方針

### 1.1 目的

Unity開発の知識を、**調査 → 理解 → 実装・実験 → 検証 → 採用判断 → 維持**できる個人用の技術資産として継続管理する。主な対象はUnity/C#、設計（OOD）、DOTS（ECS / Jobs / Burst）、Editor拡張、Profiler/最適化、Rendering（Built-in / SRP / URP / HDRP）、Animation、Unity Version間の変更点、外部制作/接続パイプラインである。

### 1.2 システムの責務

| 構成要素 | 役割 | 正本として扱う情報 |
| --- | --- | --- |
| `D:\Knowledge\UnityKB` | **Vault兼Git Working Tree（Git必須）** | Markdown・YAML・添付資料の現在の内容 |
| Obsidian | 執筆、リンク、検索、Properties、Bases、Graph | 内容の正本を独自DBへ別保存しない |
| Git（必須） | ローカル履歴、差分、復元 | 過去の変更履歴 |
| GitHub（必須・Private） | Gitリモート、バックアップ経路、PRレビュー、読み取りCI | リモートブランチの履歴 |
| Obsidian Git | ObsidianからのGit操作 | 正本ではない。初期は手動同期 |
| `AGENTS.md` | AIに対する分類・根拠・編集ポリシー | 内容管理のガイドライン。ツールの認可機構ではない |
| UnityAgent | Unityの実装・検証を担う別プロジェクト | UnityKBとは独立。初期は自動同期・自動編集連携なし |
| Resource Center（既存） | 外部Web/GitHub/論文の収集・発見 | 原典への索引。UnityKBの考察を複製しない |

### 1.3 設計原則

1. **一つの知識に一つの正本**：同じ主張の複製を分野別・Version別に増やさない。
2. **分類軸を分離**：フォルダは主題/責務、Propertiesは文書種別・適用環境・検証状態。
3. **知識と規約を分離**：「Unityの仕様」や「観測した事実」は `domain/`、「自分が守る実装規約」は `development/`。
4. **検証と意見を分離**：公式ドキュメントに書かれたこと、静的分析、Editor確認、実機測定、設計判断を混同しない。
5. **浅い階層を維持**：分ける必要が実際に生じるまでは下位フォルダを作らない。
6. **最小導入**：初期に独自MCP、RAG、ベクトルDB、専用管理アプリ、Unity実プロジェクト複製を作らない。
7. **異なる実行権限を混ぜない**：資料を読むことと、Git/Unityプロジェクトを変更する権限は別途確認する。

## 2. ディレクトリ構造

以下は**論理構造**。`domain/`直下の未使用分類や、Versionフォルダをすべて物理作成する必要はない。Gitは空フォルダを保持しない。

```text
D:\Knowledge\UnityKB\
│
├── .git/                          # Git必須（GitHubからClone）
├── .obsidian/                     # Obsidianのローカル設定（app.json のみGit追跡）
├── .gitignore
├── home.md                       # Obsidianホーム
├── topics.md                     # 知識の索引・入口
├── README.md                     # リポジトリ説明・導入手順
├── AGENTS.md                     # AI向けの分類・更新規約
│
├── development/                  # 個人の開発規約・設計/実装ポリシー
│
├── domain/                       # 技術分野ごとの知識
│   ├── version/                  # Unity Editorのリリース系統差分（必要になった系統だけ作成）
│   │   ├── 6000.0/
│   │   ├── 6000.1/
│   │   ├── 6000.2/
│   │   ├── 6000.3/
│   │   ├── 6000.4/
│   │   ├── 6000.5/
│   │   ├── 6000.6/
│   │   ├── 6000.7/
│   │   └── 7000.0/
│   ├── ood/                      # OOD / 設計理論・判断原理
│   ├── dots/                     # ECS / Jobs / Burst / DOTS知識
│   │   ├── fundamentals/         # DOD・Cache・Threading
│   │   ├── jobs/                 # C# Job System・Burst・Collections
│   │   ├── ecs/                  # Archetype/Chunk・System・Baking・Structural Change
│   │   ├── graphics/             # Entities Graphicsと描画境界
│   │   ├── integrations/         # Physics・Netcode・Character Controller
│   │   └── adoption/             # 採用判断・Benchmark・公式事例
│   ├── editor/                   # Editor拡張・Editor API
│   ├── performance/              # 横断的な性能知識（予算管理・監査等）
│   │   └── profiler/             # Profiler・CPU/GPU/Memory計測・解析手法
│   ├── rendering/
│   │   ├── common/               # Graphics・GPU・Shaderの共通理論
│   │   ├── brp/                  # Built-in Render Pipeline固有
│   │   ├── urp/                  # Universal Render Pipeline固有
│   │   │   ├── core/             # 基本設定・レンダリング経路
│   │   │   ├── lighting/         # 光源・影・Light Probe・APV
│   │   │   ├── shaders/          # HLSL・Shader・PSO
│   │   │   ├── pipeline/         # Render Graph・Renderer Feature
│   │   │   ├── effects/          # Camera・Volume・Post-processing・VFX
│   │   │   └── performance/      # SRP Batcher・GPU Resident Drawer・性能診断
│   │   └── hdrp/                 # High Definition Render Pipeline固有
│   └── animation/                # Animator / Skinning / VAT等
│
├── external-pipeline/            # Blender/DCC・Asset取り込み・外部サービス接続
├── inbox/                        # 未整理のメモ・疑問・資料候補
│
├── meta/                         # UnityKB自身の構成/運用資料
│   ├── unity-spec.md             # 本書
│   ├── folder-rules.md           # 分類判定ルールの短い正本
│   ├── rollout-plan.md           # 導入計画・受け入れテスト（導入完了後はアーカイブ）
│   ├── decisions/                # 設計判断記録（ADR）
│   ├── templates/                # ノート雛形（必要に応じて追加）
│   ├── provenance/               # UnityAgent等からの規約移植元
│   └── tools/                    # Vault検証スクリプト（check-vault）
│
├── plugins/                     # 配布・導入するAgent Plugin
│   └── unitykb/                 # UnityKB規約Context供給パッケージ
├── tests/                       # 配布物に含めないPluginの回帰テスト
├── attachments/                 # 小容量画像・図表・スクリーンショット
└── temp/                        # 実装支援用一時ワークスペース（Git除外）
```

### 2.1 最上位フォルダの責務

| フォルダ | 置くもの | 置かないもの |
| --- | --- | --- |
| `development/` | C#命名、フォーマット、コメント、Architecture、Testing、Shaderレビューなど**守るべき個人規約** | Unity公式APIの解説、公式の事実、単発実験 |
| `domain/` | 技術の仕組み、制約、調査、実験、検証、採用判断 | UnityKB自体の設定、共通の強制規約 |
| `external-pipeline/` | Unityと外部DCC、Asset制作/取り込み、MCP/API等の**接続境界**にある知識 | Unity内部の描画技術やC#設計理論 |
| `inbox/` | 未分類の新着資料、疑問、仮説、調査メモ | 検証済み正本・長期的な決定 |
| `meta/` | Vault仕様、構造ルール、設計判断記録、導入計画、テンプレート、移植元、検証スクリプト | 一般のUnity技術解説 |
| `plugins/` | Codex等へ配布・導入するUnityKB所有のAgent Plugin（manifest、Hook、実行処理、選択台帳） | 規約本文の複製、Vault検証ツール、実験データ |
| `tests/` | Pluginの回帰テスト | 配布パッケージ、Vault検証ツールのテスト（`meta/tools/tests/`） |
| `attachments/` | 説明を支える画像や図表 | Unityプロジェクト一式、Build、巨大Profiler Capture |
| `temp/` | 技術知識を使った**実装支援中**の作業メモ・試行用出力 | 恒久的な根拠、採用済み規約、重要な設計判断 |

### 2.2 ディレクトリ分類の決定手順

**配布・導入するAgent Pluginの実装**は `plugins/<plugin-name>/`、その配布対象外の回帰テストは `tests/` に置く。Marketplace定義はCodexの契約に従い `.agents/plugins/marketplace.json` とする。Vault自体の検証スクリプトとそのテストは従来どおり `meta/tools/` に置く。

1. **内容は個人に対して守るべき規則か？** → `development/`。
2. **Vaultの構成・書式・運用そのものか？** → `meta/`。
3. **未整理で主題を確定できないか？** → `inbox/`。
4. **Unityと外部ツールとの入出力・接続が主題か？** → `external-pipeline/`。
5. **一時的な実装支援資料か？** → `temp/`。永続的な技術的発見は昇格させる。
6. **Unityの特定リリースによる差分そのものが主題か？** → `domain/version/`。
7. **上記以外の技術理解・実験・採用判断か？** → 主題に合う `domain/<分野>/`。

### 2.3 分野別の境界

- `domain/ood/` は設計原理・適用条件・アンチパターン等の**説明**。`development/` は個人開発で**採用したルール**。同じ原理を別ファイルで長文複製しない。
- `domain/dots/` はDOD・ECS・Jobs・Burst・Entities Graphics固有の仕組みと導入判断を扱う。`fundamentals/` / `jobs/` / `ecs/` / `graphics/` / `integrations/` / `adoption/`で整理する。URP固有のSetPass・Render Graph・GPU Resident Drawer等は引き続き `rendering/urp/` を正本とし、DOTS側からリンクする。
- `domain/performance/` はパイプライン横断の性能予算・熱設計・静的診断を扱う。Profiler・CPU/GPU/Memory計測・解析ワークフローの正本は `domain/performance/profiler/` に置く。VATの実測は `animation/`、SRP Batcherの検証は `rendering/` に置ける。
- `domain/rendering/common/` はGraphicsおよびSRPに共通する理論。`urp/` と `hdrp/` は各パイプラインでの使い方・制約を整理する。SRP BatcherはURPでの利用を主題として `urp/performance/` に置き、他SRPへの適用条件は記事本文に記す。`brp/` はBuilt-in RP固有。
- `external-pipeline/` は最初は一つのフォルダで開始。Blender/DCCとMCP/APIが増えて、明確な管理負担が出てから`content/`と`integrations/`等に分ける。
- `editor/` は重複させず一つのみ。

### 2.4 階層・命名・リンク

- 深さ：原則浅くする。ただしURPの知識は検索性を考慮し `domain/rendering/urp/<genre>/filename.md` のジャンル別構成を採用する（`core` / `lighting` / `shaders` / `pipeline` / `effects` / `performance`）。不要な下位階層は作らない。
- DOTSは横断的なAPI群を含むため `domain/dots/<genre>/filename.md` を採用し、JobsとECS SimulationとEntities Graphicsを一つのノートやフォルダに混在させない。
- ファイル名：英語 `kebab-case.md` を例外なく適用する（例：`unity-spec.md`、`folder-rules.md`）。大文字の固定名として許容するのは `README.md` と `AGENTS.md` のみ。`home.md`、`topics.md` は小文字。Titleには日本語が使える。
- フォルダ名：`kebab-case`。Unity Version系統のフォルダ（`6000.3` 等）のみ例外。
- YAML Propertiesのキー名はファイル名ではないため `snake_case`（`release_line` 等）とする。
- 同じ技術が複数領域に関係する場合：正本ファイルは**一箇所**。他は相対Markdownリンク・Obsidian Properties・`topics.md`から参照する。
- **Obsidianリンク互換性**：Wikilink自動生成をOFF。通常Markdownリンクで相対パスを指定し、Rename/Move時にリンク検査する。ファイル移動による参照変更をGitの追跡だけに頼らない。

## 3. Version知識の管理

### 3.1 採用する分類

```text
domain/version/
├── 6000.0/
├── 6000.1/
├── 6000.2/
├── 6000.3/
├── 6000.4/
├── 6000.5/
├── 6000.6/
├── 6000.7/
└── 7000.0/
```

上記は命名規則の例であり、内容が必要になった系統だけ物理作成する。

**分類は `major.minor`（Unityのリリース系統）で行う。** `6000.3.12f1` のような個別Patch/Revision単位のフォルダは通常作らない。記事のPropertiesと本文には、関連する**正確なEditorバージョン**を記す。

Unity公式ではVersionごとにマニュアルとAPIの内容が更新されるため、公式資料のVersionも確認する。`current`だけのURLを恒久的なバージョン証拠と見なさず、可能な限りVersion固定URL・Release Notes・確認日を記録する。**URLに含まれるVersionは出典の再現性のためであり、汎用知識の適用Versionではない。**

Alpha/Beta段階の系統（`7000.0` など）の内容は正式版に引き継がれる保証を置かず、`release_stage` に段階を記録する。Version識別子は公式ドキュメントやダウンロードアーカイブに実在するIDだけを使い、仮のVersion名を作らない。各系統の現在の段階は確認日付きで記録する（起草時点の状況は [ADR 0001](decisions/0001-initial-structure.md)）。根拠は第13章を参照。

### 3.2 何を入れるか

| 収納対象 | 例 | 入れるか |
| --- | --- | --- |
| Release間の**新機能・変更点** | `6000.3/rendering-changes.md` | ○ |
| Breaking Change、API廃止 | `6000.6/api-breaking-changes.md` | ○ |
| 移行・Upgrade時の注意 | `6000.7/migration-notes.md` | ○（Beta内容と明示） |
| 特定Release系統の既知Issue/回避策 | `6000.3/known-issues.md` | ○ |
| Patch単位の不具合修正 | 上記の記事内に「対象Patch / 修正Patch」を記録 | ○ |
| RenderGraphの全般説明 | `domain/rendering/urp/` | ×：Versionフォルダではない |
| C#の一般的な設計原則 | `domain/ood/` | × |
| 実機で測った性能比較 | 主題の分野フォルダ。VersionはPropertiesに記録 | 原則× |

ファイル名は**内容が確定してから作成**。ここに記載した名称はルール説明用の例であり、実際の記事が存在することを意味しない。

### 3.3 記載ルール

1. バージョンノートの主題は**そのReleaseでの差分**に限定する。通常の機能説明はDomain記事へリンク。
2. 各ノートに`release_line: "6000.3"`、`release_stage`、`source_checked`と原典を記録。Alpha/Betaはその時点のStatusを明記する。
3. 実機/Editorで確認したことがあれば `tested_editor_versions`に**完全なUnity Editorバージョン**（例：`6000.3.12f1`）を記録。未測定なら空欄/空配列とする。
4. **Version境界を推測しない**。「6.3以降すべてに適用」などは、裏付けがある場合だけ書く。
5. `introduced_in`・`fixed_in`・`affected_editor_versions` は、Release Notes等で確認した根拠があるときだけ、完全なEditor Versionで記録する。
6. 1件の問題が複数Releaseを跨いでも正本は**一件**。導入/初発が確認できる場合はその系統に保存し、別Version索引から参照する。導入元が不明な横断問題は主題の `domain/` に保存してVersion側からリンクする。
7. Releaseのα/βから正式版に変わった場合は確認日と段階を更新。過去の暫定観測を「もともと正式に保証されていた」と書き換えない。
8. **存在しないノートを埋めるためのダミー記事や自動要約を作らない**。Versionを追加したくなった時点で公式情報を確認する。

### 3.4 VersionノートのProperties例

リリースノート：

```yaml
---
title: "Unity 6.3におけるURPの変更点"
type: release_note
status: draft
release_line: "6000.3"
release_stage: release
source_checked:
tested_editor_versions: []
render_pipelines:
  - urp
sources: []
---
```

既知Issue：

```yaml
---
title: "（例）6000.3 既知Issue: ○○"
type: known_issue
status: draft
release_line: "6000.3"
release_stage: release
introduced_in:
fixed_in:
affected_editor_versions: []
source_checked:
tested_editor_versions: []
sources: []
---
```

`release_stage` の候補は `alpha | beta | release | unknown`。`source_checked` は実際に確認した日だけ埋める。`tested_editor_versions`は**実測または動作確認の完了したバージョンだけ**を含める。上記はテンプレートであり、実際に列挙・検証した記事ではない。

### 3.5 Version管理のトレードオフ

**採用理由**：Unityのリリース系統をそのまま使うため、日々のRelease Notes閲覧・Versionの差分検索に直結する。`6000.3.12f1`等で細分化するより探索が単純。

**不利益**：Version以外の分類と二重軸になりうる。これを防ぐため「Versionに固有の差分」だけをVersionフォルダへ置き、汎用Domain記事には適用Versionを設定せず、実測・動作確認したEditor版だけ`tested_editor_versions`に記録する。`version/`をUnityマニュアルの全量コピーにしない。

**将来の代替**：各Versionのノートがごく少ない場合は `domain/version/6000.3-changes.md` の単一ファイル構成へ平坦化できる。

## 4. ノート形式・Propertiesと品質状態

### 4.1 Markdown・リンク方針

- Markdownを正本とする。本文は原則日本語。Unity API、Shader Keyword、Package ID、パスは正確な表記を維持する。
- Obsidian独自機能は閲覧・編集の利便性として利用可能だが、**正本に特殊なWiki構文を必須にしない**。内部参照は相対Markdownリンクを基本とする。
- 長文の原文転載ではなく、原典へのリンクと自分の理解・制約・検証を記録する。
- 該当条件のないPropertiesを大量に空で生成しない。ObsidianのPropertiesはYAMLで保存でき、Basesで表示・絞り込みできる。

### 4.2 最小Propertiesと適用対象

| Key | 対象 | 形式 | 意味 |
| --- | --- | --- | --- |
| `title` | 全ノート（推奨） | 文字列 | 表示タイトル |
| `type` | 技術ノート | `reference`, `explanation`, `howto`, `tutorial`, `experiment`, `decision`, `standard`, `release_note`, `known_issue`, `migration` | 文書種別 |
| `status` | 技術ノート | `draft`, `reviewed`, `stale`, `superseded` | 文書の編集状態（実機検証を意味しない） |
| `release_line` | `domain/version/` 配下のみ | 文字列1つ（例：`"6000.3"`） | 対象Release系統。親フォルダ名と一致 |
| `release_stage` | 同上 | `alpha / beta / release / unknown` | 確認時点の段階 |
| `introduced_in` / `fixed_in` | `known_issue`・`release_note` で根拠がある場合 | 完全なEditor Version（例：`"6000.7.0b1"`） | 導入・修正されたVersion |
| `affected_editor_versions` | 同上 | 完全なEditor VersionのList | 影響を確認したVersion |
| `render_pipelines` | 描画関連時 | `brp / srp / urp / hdrp` のList | 適用条件は本文で説明 |
| `source_checked` | 根拠を確認した場合 | `YYYY-MM-DD` | 確認日。未確認ならキーを省略または空欄 |
| `sources` | 外部参照がある場合 | URLのList | 原典 |
| `tested_editor_versions` | 実測・実装確認した場合 | 完全なEditor VersionのList | 未測定なら空配列 |

適用範囲：

- `domain/`、`development/`、`external-pipeline/` の**正式な技術・規約ノート**には `type` と `status` を必須とする。`inbox/` の未整理メモは昇格まで任意とする。
- `meta/decisions/` のADRには `type: decision`、`status` を必須とする。`meta/unity-spec.md` は `type: standard`、`status` を持つ。
- `README.md`、`AGENTS.md`、`home.md`、`topics.md` と導入・運用補助文書のfrontmatterは任意。存在する場合は構文と記載済み値を検証する。
- `meta/templates/` はテンプレートとして扱い、未記入のプレースホルダーを正式ノートの必須値違反として扱わない。テンプレートの記法上の妥当性は別に検査する。
- `type` の許容値は本節の表を正本とし、`status` は `draft / reviewed / stale / superseded` とする。これらは**編集状態**であってSource/Editor/Player/実機の検証状態ではない。

追加ルール：

- Release系統とEditor Versionは**常にダブルクォートで囲んだ文字列**とする。クォートなしの `6000.0` はYAMLで数値 `6000` になるため、S5・S6（第11章）で検出する。
- **`unity_versions`は使用しない。** 出典の対象Versionや参照したマニュアル版を汎用ノートの適用Versionに転用しない。Versionノート（`domain/version/` 配下）は `release_line` を使う。
- Versionノートは `type` に `release_note` / `known_issue` / `migration` のいずれかを使う。

一般Domainノート例：

```yaml
---
title: "SRP Batcherの仕組み"
type: explanation
status: draft
render_pipelines:
  - urp
source_checked:
sources: []
tested_editor_versions: []
---
```

`status: reviewed`はその文書をレビューしたことだけを意味する。Sourceの確認が済んだか、Editor/Playerで再現したか、品質を比較したかは**本文の検証表**で区別する。

### 4.3 本文テンプレート（技術解説）

```markdown
# テーマ名

## 結論・適用条件
## 仕組み
## 効果
## 公式に確認できた事実
## 推測・未確認事項
## 実装上の注意・失敗条件
## 代替案・トレードオフ
## 検証（実施した場合）
## 関連する知識
## 出典・確認日
```

短いメモに全見出しを強制しない。重要な主張の近くへ根拠を記載する。

### 4.4 検証状態の表記

| 確認区分 | 記録する内容 |
| --- | --- |
| Source | 公式文書やコードの記載を確認したか。対象URL・Revision・日付 |
| Static | コードを静的に読んだか |
| Compile | 対象環境でコンパイルしたか |
| Editor | Editorで動作確認したか |
| Player | Player Buildで動作確認したか |
| Device | 実機・デバイスの型番/環境で確認したか |
| Performance | Before/Afterの測定条件・結果・統計を残したか |
| Visual | 画質・フレーム安定性を確認したか |

**未実施は`not_observed`**、その環境を利用できない場合は`unavailable`。静的検証だけで実機検証済みとしない。測定前の「軽量化するはず」を成功した性能改善として書かない。

### 4.5 実験・設計判断のテンプレート

**Experiment**：Goal → Baseline → Hypothesis → 変更条件（1仮説）→ 実行環境（Unity完全Version/Packages/Platform/Build/Graphics API）→ Warm-up/測定回数 → CPU/GPU/Memory等の結果 → 画質の確認 → 判断 → Revert条件。

**Decision**（MADRの軽量版）：Context → Decision Drivers → Alternatives（メリット・デメリット）→ Decision → Consequences → Evidence → 再検討条件。重要な判断だけを記録する。基本知識と決定事項を混ぜない。

## 5. 知識の登録・検証・更新の運用

### 5.1 ライフサイクル

```mermaid
flowchart LR
    A["inbox: 疑問・情報収集"] --> B["domain: 主題と事実を整理"]
    B --> C["根拠確認・必要なら実験"]
    C --> D["条件付き知識として記録"]
    D --> E["採用判断が必要ならDecision"]
    E --> F["共通規約になった場合だけdevelopment"]
    D --> G["Version変化・新しい証拠で再検証"]
    G --> B
```

技術ノートが実験や規約に進む必要はない。公式仕様の参照記事なら原典の確認だけで十分な場合もある。

### 5.2 新しい知識の登録

1. 疑問・URL・メモは必要なら`inbox/`へ。
2. 主題を一つに絞り、分類判断（2.2）に従い正本を配置。
3. 情報源の種類（公式、実装ソース、実験、個人見解等）を分ける。
4. 特定Unity Releaseによる変更・不具合のみ`domain/version/`に分離する。バージョン付き公式資料のURLは追跡のため保持するが、汎用ノートの適用Versionとはみなさない。
5. 既存ノートと重複する場合は既存ノートを追記・修正。新規ファイル乱立を避ける。
6. 内容の実測・検証状態に応じて本文・Propertiesを更新。
7. 関連ノートと`topics.md`等の索引を必要に応じて更新。

### 5.3 Version更新の運用

- 新リリース系統の情報が実際に必要になったときだけ`domain/version/<major.minor>/`を作成。
- Release Notes / Upgrade Guide / Package Changelogを確認し、**変更の事実と影響範囲**を記録。
- 既存Domain記事の仕様が変わると判断できれば、その記事の適用条件を更新してVersion記事からリンクする。
- 既知Issue・回避策は発生条件と修正確認Versionを明示。修正済みになっても、過去の履歴を消して「存在しなかった問題」にしない。
- α/βの説明は暫定と表示し、正式版へ移行したらRelease Notesで再確認する。

### 5.4 古い知識・矛盾

- 新しい公式仕様と矛盾：自動上書きしない。まず対象VersionとPackage差分を調べる。
- 同じ条件で再現性が変わった：再検証し、該当ノートの検証結果・条件を追記。
- 現行では使われなくなった：`status: stale`または`superseded`、後継ノートへのリンクを付ける。
- 著しい重複：一方を正本化し、もう一方をリンクへ変更。リンク切れ検査を行う。

## 6. UnityAgentの規約を引き継ぐ範囲

### 6.1 移植する候補

| 分類 | 内容 | UnityKB内での扱い |
| --- | --- | --- |
| 設計原則 | KISS/YAGNI、凝集、確認された理由がある場合だけ抽象化 | `development/` |
| 命名 | Typeの必要性を先に確定、既存API維持、Class/Function/Variable | `development/` |
| C# Formatting | Allman、Tab、Enum要素の1行1件等の個人方針 | `development/` |
| 日本語コメント | 意図・制約・副作用中心、学習用と本番用を分ける | `development/` |
| Rendering | Shader/URPの契約、Variant、CPU/GPU負荷、実機検証 | `development/`（規約）と`domain/`（背景理論） |
| Test/Evidence | 静的/Compile/Editor/Player/実機/Performanceの区別 | `development/` |

**配置上の実装注記（2026-11-05）**：UnityAgentの`docs/standards/`一式を、ローカルの`development/`へファイル名・フォルダ名をkebab-caseへ変換して配置する。元の`ShaderPerformance/`は`development/shader-performance/`へ配置する。詳細は[開発規約索引](../development/README.md)。原文の意味は保持し、移植元Commitを[Provenance](provenance/unityagent-policy-import.md)に記録する。移植直後は`status: draft`であり、採用済みのUnityKB規約とは区別する。Agent運用に限定される文書は参照専用とする。

### 6.2 移植しないもの

- UnityAgent固有のOrchestration、Task Graph、Approval、Provider、SubAgent、Runtime、Persistence、独自CLI。
- UnityAgentのGitブランチ・CI・Merge規則をそのまま義務化すること。
- UnityAgent側規約の自動Pullによる上書き。UnityKB側の独立採否判断を保持する。

### 6.3 Provenance（移植元）

規約を移植するときは`meta/provenance/`へ**元リポジトリ、ファイルパス、Commit SHA、確認日、抽出した内容、変更理由、除外事項**を記録。移植元が改訂されても自動的には取り込まず、差分レビューしてから必要な部分だけ更新する。

## 7. `temp/`の仕様（実装支援領域）

### 7.1 目的

`domain/`にある技術知識や`development/`の規約に基づき、**特定の実装・改修を試すための短期作業資料**を収める。例：Task用調査メモ、コードPatch草案、手順草案、調査の途中出力、仮の比較表。

### 7.2 ルール

- **初期値：`temp/`全体を`.gitignore`で除外**。理由は未完成データの自動蓄積・差分汚染・秘密情報混入の抑制。
- AIが使う際も勝手に永続化・自動削除しない。作業の終了時に必要部分を正本へ**手動昇格**。
- 他日に引き継ぐ長期作業や監査証跡を`temp/`にしか保存しない運用は禁止。必要なら正式ノートへ移すか、実装先RepositoryでTask資料を保管。
- 重要な測定結果、設計判断、再現手順は`domain/`へ。恒久的な個人規約は`development/`へ。
- Unityプロジェクト実体・巨大Binaryの常設保管場所にはしない。

**トレードオフ**：Gitで復元できないため、長期にわたる実装計画・確認資料を置きたい場合は`temp/`ではなく将来`workbench/`（Git対象）を別途設ける変更提案とする。`workbench/`は作成しない。

## 8. Obsidian設定と利用UI

### 8.1 初期設定

| 項目 | 推奨設定 | 意図 |
| --- | --- | --- |
| Vault | `D:\Knowledge\UnityKB` | Git Rootと一致 |
| `Use [[Wikilinks]]` | OFF | 通常Markdownリンクを基本とする |
| `Automatically update internal links` | ON | Vault内でのRename/Move時のリンク保守 |
| `Backlinks`/`Graph View` | 有効 | 知識の横断探索 |
| `Properties` | YAMLを標準 | Version・文書種別・検証日等 |
| `Bases` | 必要になってから | Version別/Status別などの一覧を生成 |
| `Templates` | 必要に応じて `meta/templates/` | ノート雛形の共通化 |
| 添付ファイル先 | `attachments/` | 画像等の分散を避ける |

`.obsidian/app.json` では次の値を維持する（キー名はObsidianのバージョンで変わりうるため、**設定UIを正本として**実ファイルで確認すること）。`userIgnoreFilters`はObsidianの「Excluded files」の設定に対応し、検索やGraph等の表示対象からの除外であって、Gitによる履歴管理やファイルアクセスの制限ではない。

| キー | 値 | 対応する方針 |
| --- | --- | --- |
| `useMarkdownLinks` | `true` | Wikilink OFF |
| `newLinkFormat` | `"relative"` | 相対パスのMarkdownリンク |
| `alwaysUpdateLinks` | `true` | Rename/Move時のリンク自動更新 |
| `attachmentFolderPath` | `"attachments"` | 添付先 |
| `userIgnoreFilters` | `["temp/"]` | `temp/` をObsidianの検索・Graphから除外 |

Obsidianの`Bases`はMarkdown内のPropertiesを表形式等で表示する機能であり、データそのものの正本はMarkdownに残る。インストール済みプラグインの権限や設定はObsidianのローカル環境に依存する。

### 8.2 `home.md`と`topics.md`

- `home.md`：入口（最近扱う分野、規約入口、調査中の問い、Version一覧へのリンク）。自動生成は必須ではない。
- `topics.md`：長く使う技術分野の索引。実在ノートだけにリンクし、空ページを無理に増やさない。
- Versionごとのノートが増えてから、`domain/version/`用の索引やBasesを作成する。導入時から巨大なポータルを作らない。

## 9. Git・GitHub・同期ポリシー

### 9.0 GitHub必須・Web作成済みの導入順序

**`DarumaPPAP/UnityKB`はPrivate GitHub Repositoryを正規リモートとする。** GitHub Webで作成済みの`main`に対し、初期実装は別Branch/PRでレビューし、CI確認後に明示Mergeする。Windowsではその`main`を`D:\Knowledge\UnityKB`へ`git clone`する。別履歴を作る`git init`や独立した初回Commitからの`git push main`は行わない。

GitHub Remote `origin`、Default Branch `main`、Private設定、Actions成功を確認する。Git未初期化、GitHub未接続、未Commitの状態は導入完了としない。詳細は[README](../README.md)と[導入計画](rollout-plan.md)を参照する。


### 9.1 基本フロー

1. `Obsidian`で編集する。
2. `Obsidian Git`のSource Control ViewまたはGit CLIで`status/diff`を確認する。リモート側の変更があれば、競合リスクを確認してPull/Fetchを行う。
3. Commitする**対象ファイルだけ**を明示的にStageする。`git diff --cached`等でStage済み差分を確認する。
4. 競合がある場合は内容を比較し、手動で解決する。解決前に一方の内容を無条件に採用しない。
5. Gitプラグインの通常の`Commit`（Stage済みだけが対象となる設定）または `git commit` で記録し、レビュー後にGitHubへPushする。`Commit all changes` / `Commit-and-sync`は意図しないファイルを含む可能性があるため初期運用では使用しない。
6. `development/`、`AGENTS.md`、`meta/unity-spec.md`、`.obsidian/app.json`など規範・構造の変更は、別Branch/PR等で丁寧にレビューすることを推奨する（GitHub側のプラン制約による強制保護とは別）。
7. `main`への自動Mergeや大量の自律更新は行わない。

### 9.2 Obsidian Git初期設定

- Auto commit-and-sync：OFF（自動Commitの間隔は0）。
- Auto-pull on startup：OFF（複数端末の運用が固まるまで）。
- `Stage all changes when nothing is staged`：OFF。Stage対象が空ならCommitを中止させる。
- 通常の`Commit`コマンドを用い、Source Control Viewで対象ファイルを明示的にStageする。`Commit all changes`や`Commit-and-sync`は設定によって全変更を対象とするため使わない。
- 変更確認後、手動Pull/Commit/Push。操作順序はローカル変更の有無に応じて調整し、Pull失敗時にResetやForce Pushで解決しない。
- 競合したMarkdownは内容を照合してから解決。元の内容を保存せず`ours/theirs`を自動優先しない。
- Obsidian GitコミュニティプラグインとGitHubの認証設定は別に管理する。トークン・秘密鍵はVault内へ記録しない。

### 9.3 `.gitignore`

```gitignore
# Obsidian: 端末固有の設定は除外し、共有する設定ファイルだけ追跡する
/.obsidian/*
!/.obsidian/app.json

# 実装支援中の一時資料
/temp/

# OS・エディタ一時ファイル
.trash/
.DS_Store
Thumbs.db
*.tmp
```

`.obsidian/` ではなく `/.obsidian/*` と書くのは、ディレクトリごと除外すると、後ろの `!` による例外が効かないためである。Gitの追跡対象が既に登録されている場合、`.gitignore`への追加だけでは追跡を解除できないため、別途追跡対象の整理が必要。

リンク形式・添付先・除外ファイルなど本書の方針を担う設定は `.obsidian/app.json` に保存されるため、このファイルだけGitで共有する。テーマ・ホットキー・プラグイン設定・workspace系は端末固有として除外する。`app.json` の変更は規範の変更として扱い、通常のメモと同じ粒度でCommitしない。

### 9.4 バックアップ

- Git履歴は誤編集復旧に役立つが、単独では完全なバックアップではない。
- GitHub Private Repositoryを必須とし、アクセス権・リモート到達性・Actions結果を確認する。
- ローカル故障や誤Pushに備えて、必要なら別媒体への定期バックアップを追加。
- 実際に試験用ファイルの復旧を行い、Git履歴から戻せることを確認する。

## 10. AI連携の方針

- AIは`AGENTS.md`と必要な対象ノートだけを読む。全Vaultの常時注入、全ノートの自動ベクトル化は初期要件にしない。
- 質問を「Fact調査」「Domain知識の編集」「規約改訂」「実験」「実装支援」に分類する。
- 資料を更新するときは、既存の正本を検索し、出典・Unity/Package Version・Platform・検証区分を維持する。
- 未確認のUnity APIや内部実装を推測して仕様として書かない。必要なら公式文書・ソースを取得してから改訂する。
- UnityAgentと共有する場合は最初は**読み取り参照**のみを検討。GitHubの自動同期やAgentからの書込権限は別途承認が必要。
- AIが作ったノートは「作成された」という理由だけで`reviewed`や実測済みにならない。

## 11. Validation・品質ゲート

### 11.1 静的チェック（機械的）

`meta/tools/check-vault` を**Commit前に手動実行**する。初回導入時はGitHubのPrivate/Default Branch/Remote SHAを別途確認し、ActionsでPythonテストと静的検査を実行する。Phase 1ではPythonと検証専用依存 `PyYAML`（安全な`yaml.safe_load`）を基本とし、Markdownリンクの解析はコード領域・エスケープを認識できるパーサー（例：`markdown-it-py`）を使用する。独自の完全YAML/Markdownパーサーは作らない。依存バージョンを固定し、運用が安定したらpre-commit/CIへ拡張する。Git上の正本に実行時依存を持たせず、検証ツールの依存は開発時だけに限定する。

| ID | 検査 | 失敗時 |
| --- | --- | --- |
| S1 | 必須ファイルの存在（`home.md`、`topics.md`、`README.md`、`AGENTS.md`、`meta/unity-spec.md`、`.github/workflows/check-vault.yml`） | エラー |
| S2 | Markdownのファイル名が `^[a-z0-9]+(-[a-z0-9]+)*\.md$`（`README.md`・`AGENTS.md` を除く）。フォルダ名は kebab-case または `^\d{4}\.\d+$` | エラー |
| S3 | Markdownリンク・画像リンクのローカル参照先が存在する。コードフェンス・インラインコード・エスケープされた例示は検査対象外とし、通常本文のWikilink構文は規約違反とする | エラー |
| S4 | frontmatterがあるファイルは安全にYAML解析できる。技術・規約ノートとADRに限り`type`・`status`を必須とし、適用対象外の管理文書・テンプレートに一律義務化しない | エラー |
| S5 | `release_line`・`unity_versions` の値が文字列で `^\d{4}\.\d+$` に一致（リストと単一値の型も検査） | エラー |
| S6 | `tested_editor_versions`・`affected_editor_versions`・`introduced_in`・`fixed_in` が文字列の正式なEditor Version形式に一致（下記定義） | エラー |
| S7 | `domain/version/<line>/` 配下の正式ノートの `release_line` がフォルダ名と一致し、許可された`type`を持つ | エラー |
| S8 | Versionノートの`release_stage`が `alpha / beta / release / unknown` のいずれか（未確定の場合は`unknown`） | エラー |
| S9 | Git RootがVaultと一致し、必須ファイルを追跡し、Commitが存在し、`temp/`と許可外`.obsidian/`を追跡していない | エラー |
| S10 | GitHub `origin`が`DarumaPPAP/UnityKB`を指す。`--verify-remote`でPrivate、main、SHAを検査 | エラー |

**S3の判定境界：** 実ファイルへの相対パスは参照元Markdownファイルを起点に解決する。URLエンコードを復号し、`#見出し`等のフラグメントはファイル存在判定から分ける。`https:`、`mailto:`等の外部リンクはローカルファイル検査の対象外。見出しアンカーの完全一致検証はPhase 1では警告扱いとし、未対応構文を黙って成功としない。マルチライン・エスケープ・画像を含め、ASTによる抽出で誤検出を減らす。

**S6の正規表現：** Unity公式のVersion識別子は`a`（Alpha）、`b`（Beta）、`f`（通常版）、`c`（China版）、`p`（Patch版）では後続番号があり、`x`（Experimental）は後続番号がない。追加の名称サフィックスが付く場合もある。この仕様で扱う標準Version表記は次で検証する。

```regex
^\d{4}\.\d+\.\d+(?:[abfcp]\d+|x)(?:-[A-Za-z0-9][A-Za-z0-9._-]*)?$
```

例：`6000.3.12f1`、`6000.7.0b1`、`6000.0.0x`、`2019.3.0f11-Sunflower` は許可し、`6000.3`（Release系統のみ）や数値に変換された`6000.0`は拒否する。実在性・当該Releaseでのサポートを正規表現だけで保証しない。Editor Versionの文字列は引用符で保存する。

**S4・S5の追加規則：** `type` / `status`がある場合は既定のEnumと型を検査する。`release_line`はVersionノートで単一文字列、`unity_versions`と`tested_editor_versions`はリスト（空リスト可）、`introduced_in` / `fixed_in`は文字列または未設定とする。Versionノートには`unity_versions`を混在させず、`release_stage`の時点・確認日を明示する。

**S9の実装条件：** `.gitignore`は未追跡ファイルへの規則なので、`git ls-files`等で実際に追跡済みのパスを確認する。`temp/`・`.obsidian/`（`app.json`を除く）や秘密情報がCommitされていないことを人手でも確認する。外部URLの生存確認・出典の技術的正確性は静的チェックのPASS条件に含めない。

### 11.2 人手（またはAI補助）のレビュー

- `status: reviewed` が検証済みと読み替えられていないか。
- 性能改善の主張に、Before/After・測定条件の根拠があるか。
- 分類（2.2）と正本の重複がないか。
- 秘密情報が混入していないか。
- 必要な場合に公式文書/コード/Release Notesを参照し、RenderPipeline、Platform、Unity/Package Versionの取り違えを検査する。
- 性能関係はBefore/After、Profiler項目、測定条件、反例/品質の変化、Revert条件を記録する。
- Shader/RenderingはShader Variant、SRP Batcher、GPU Bandwidth、Overdraw、Register Pressure等を対象の問題に応じて検討する。
- 文章の構造チェックだけでUnity Editor/実機の動作保証を宣言しない。

## 12. リスク

| 項目 | リスク・不足 | 対応 |
| --- | --- | --- |
| Version別の重複 | 同一知識を全Versionへ複製して更新漏れ | Releaseの**差分のみ**Versionへ、Domain正本にリンク |
| α/βの変動 | α/β系統のAPI・機能が変更される | `release_stage`と確認日・完全Versionで限定 |
| `temp/`の消失 | Git除外のため復元不能 | 長期情報はDomain等へ昇格。必要なら`workbench/`を後で設計 |
| Gitの競合 | 複数端末/AIで同一ノートの上書き | 手動同期、差分確認、Force Push禁止 |
| Private情報 | GitHub連携前にトークン等を誤Commit | 認証情報をVault外で保管・Commit前に確認 |
| 構造の肥大化 | 空フォルダ・過度な分類が増える | ノート必要時にのみフォルダ作成 |
| 規約の分岐 | UnityAgentとUnityKBで内容差が発生 | `provenance/`管理、意図的な独立判断として明文化 |

## 13. 参考資料（2026-11-05確認）

### Unity Version仕様・リリース

- Unity Download Archive: https://unity.com/releases/editor/archive  
  Unity 6000.xの正式版リリース系統を確認。
- Unity 6.7 Beta documentation: https://docs.unity.com/en-us/engine/6000.7  
  `6000.7`系統の公式ドキュメント。
- Unity 7.0 Alpha Manual: https://docs.unity.com/en-us/engine/7000.0/manual  
  `7000.0`がUnity公式のVersion識別子であることを確認。
- Unity 7 official overview: https://unity.com/releases/unity-7  
  Unity 7正式版は2027年前半予定という発表。
- Unity documentation versions: https://docs.unity3d.com/ja/current/Manual/ManualVersions.html  
  Unity Versionと一致した公式資料を参照する方針。
- Unity 7 Manual - Assembly definition includes: https://docs.unity.com/en-us/engine/7000.0/manual/programming-environment/script-compilation/assembly-definition-files/includes  
  Unity Editor Versionの`a/b/f/c/p/x`形式、Experimentalの番号なし、追加サフィックスを確認。
- Unity security advisory（更新: 2026-11-03）: https://activation.unity3d.com/security/unity-brotli-decoder-vulnerability  
  `6000.7 beta`・`7000.0 alpha`等の具体的なRelease Stageを確認。

### Obsidian・Git・分類

- Obsidian settings: https://obsidian.md/help/settings  
  Markdownリンク生成、相対パス、リネーム時の参照更新、添付先、除外ファイルの設定を確認。
- Obsidian internal links: https://obsidian.md/help/links  
  Markdownリンク、URLエンコード、相対参照の扱い。
- Obsidian Properties: https://obsidian.md/help/properties  
  YAML/Propertiesの形式と検索。
- Obsidian Bases: https://obsidian.md/help/bases  
  ノートとPropertiesから表形式などのViewを作成できる。
- Obsidian Git: https://github.com/Vinzent03/obsidian-git  
  手動/自動Git操作、Source Control View、Stage動作とCommitの違い。
- Obsidian Git tips: https://github.com/Vinzent03/obsidian-git/blob/master/docs/Tips-and-Tricks.md  
  `.obsidian/`等のGit除外例。
- Box: フォルダ構造の計画: https://docs.box.com/ja/box-fundamentals/for-admins/getting-started/plan-your-folder-structure  
  浅い階層、命名と責務の設計。Box独自の権限継承は適用しない。
- MADR: https://adr.github.io/madr/  
  設計判断の軽量な記録形式。
- Git documentation - gitignore: https://git-scm.com/docs/gitignore  
  除外パターンと再包含の制約。

## 14. 改訂履歴

| 版 | 日付 | 内容 |
| --- | --- | --- |
| 0.5.0 | 2026-11-05 | 利用者改訂案。仕様とADR・Rollout Planの分離、Version/Obsidian/Git管理・品質ゲートを整理。 |
| 1.0.0 | 2026-11-05 | 最終設計版。S3/S4/S6の過検出・非対応形式を修正。YAML/Markdown検証の実装方針を明確化。Git Stage対象の限定と未適用状態の区別を追加。 |
| 1.1.0 | 2026-11-05 | Gitと初回Commitを必須化。 |
| 1.2.0 | 2026-11-05 | GitHub Private Remote、CI、S10、Web作成済みRepositoryからの導入を必須化。 |
| 1.2.2 | 2026-11-09 | 技術解説の「仕組み」の直後に「効果」を加え、技術資料の登録Skillの方針と整合。 |

> **適用メモ：** 本書の配布ファイル名は`UnityKB_システム仕様書.md`。Vaultへの配置名は構造規則に従って`meta/unity-spec.md`とする。GitHub Private Repositoryは作成済み。初期実装PRのMerge、WindowsへのClone、Obsidian操作、CI成功は別途確認する。