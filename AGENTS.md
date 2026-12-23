# UnityKB AI編集ガイド

## Authorityと対象

- 最上位の規範は[システム仕様](meta/unity-spec.md)。配置判断は[folder-rules](meta/folder-rules.md)。この文書はAIの補助ルールであり、ファイルシステムやGitのアクセス権を付与しない。
- 依頼がFact調査、Domain知識の編集、規約改訂、実験、実装支援のどれかを最初に判断する。十分な範囲に絞って既存ノートを読み、Vault全体を毎回コンテキストへ投入しない。
- 規約案は`development/`、事実・仕組みは`domain/`、外部接続境界は`external-pipeline/`、未整理は`inbox/`、作業中の短期資料は`temp/`に置く。配布するAgent Pluginとそのテストは`plugins/`と`tests/`に置き、Vaultの検証ツール（`meta/tools/`）と区別する。
- **汎用ノートに`unity_versions`を付与しない。** 参照した公式マニュアルの版・普段使うEditor版・eBookの対象版は、その知識の適用Versionではない。公式URLの版は出典として保持し、必要なAPIやPackageのVersion依存だけ本文で局所的に示す。
- `domain/version/`はRelease間の差分だけ。Release系統 `"6000.3"` と完全Editorバージョン `"6000.3.12f1"` を混同しない。存在しないVersion資料を埋めるために生成しない。

## ChatLLM・実装支援での規約参照

- UnityKBを参照する設計・実装・改修・コード提示・Reviewでは、[開発規約索引の作業別参照・適用手順](development/README.md#作業別の参照と適用)に従う。ChatLLMの通常チャット回答（Repositoryへの書込がない場合を含む）とClass・Methodの宣言を含むSample・コード断片も対象とする。
- コメントの必須記述箇所・簡潔さは日本語コメント規約を正本とし、提出前にChecklistで自己検査する。現タスクの明示指示・対象Projectの規約・既存Sourceの互換性を優先し、依頼範囲外の修正を行わない。
- 通常チャットではGitHub接続から最新の承認済みmainを参照する。取得できない場合は未確認と明示し、取得済みと主張しない。参照は読取のみであり、Git操作を要求しない。

## 編集前の確認

1. 更新対象の技術と適用条件（Unity/Package/Render Pipeline/Platform）が既存の正本にあるか検索する。実在する既存ノートを優先。
2. 情報を「原典に記載」「コード静的調査」「実測」「推論」「個人の採用判断」に分ける。分からないものは未確認として残す。
3. `status: reviewed`をSource・Compile・Editor・Player・Device・Performanceの検証済みへ読み替えない。
4. URL・GitHubソース・Release Notesを使った場合は根拠と確認日を記録する。内部実装やAPI名を推測で作らない。
5. 本文のリンクは相対Markdownリンク。ファイル名はkebab-case。Versionノートは`release_line`で分類し、異なるVersionへ長文複製しない。

## 変更・実行の境界

- 読取が許可されてもGit Commit/Push、GitHub PR/Merge、Unityプロジェクト編集、削除が許可されたことにはならない。明示的な依頼の範囲のみ変更する。
- UnityAgent・Resource Centerは独立して維持する。自動Pullや自動書込連携を勝手に追加しない。
- `development/`にはUnityAgentの`docs/standards/`から規約本文をローカル移植している。[規約索引](development/README.md)で責務・採用状態を確認する。`status: draft`は正式採用を意味しない。Agent専用文書は参照用であり、UnityKBへの実行命令として適用しない。移植元は[provenance](meta/provenance/unityagent-policy-import.md)を参照。
- `temp/`の内容を勝手に削除・永続化しない。重要な判断や測定結果は恒久的ノートへ昇格を提案する。
- GitHub Private Repository `DarumaPPAP/UnityKB` を必須のリモートとして扱う。初回Push済み・Private・Actions成功の確認なしに導入完了と報告しない。
- 規範の変更は差分を説明し、原則Branch/PRでレビューを提案する。自動Merge、Force Push、既存ノートへの大量上書きは禁止。
- **資料を技術ノートへ登録・更新する場合**は[unitydb-entry](.agents/skills/unitydb-entry/SKILL.md)。第三者の実ファイルを`tech/<技術名>/source/`へ保存する場合だけ[unitydb-tech-source](.agents/skills/unitydb-tech-source/SKILL.md)を使う。
- **技術的主張の根拠を監査する場合**は[unitydb-evidence-review](.agents/skills/unitydb-evidence-review/SKILL.md)。**既存ノート間の重複・矛盾・陳腐化を調べる場合**は[unitydb-overlapping-check](.agents/skills/unitydb-overlapping-check/SKILL.md)。
- **Unity/PackageのVersion差分を調べる場合**は[unitydb-release-diff](.agents/skills/unitydb-release-diff/SKILL.md)。**実測・Benchmarkの再現条件と結果を記録する場合**は[unitydb-result-record](.agents/skills/unitydb-result-record/SKILL.md)。
- **Unity 6以降でSRP Batcherの経路外描画・分断を診断し、既存のRenderer・Material更新処理を改修する場合**は[unitydb-srp-batcher-refactor](.agents/skills/unitydb-srp-batcher-refactor/SKILL.md)。調査のみの依頼では実装しない。
- **Unity 6以降のURPでRender Graph対応のScriptableRendererFeature・ScriptableRenderPassを新規作成する場合**は[unitydb-urp-render-graph-creation](.agents/skills/unitydb-urp-render-graph-creation/SKILL.md)。既存Featureへの新規Pass追加も含む。
- **URPの既存ScriptableRendererFeature・ScriptableRenderPassをRender Graph対応へ移行する場合**は[unitydb-urp-render-graph-migration](.agents/skills/unitydb-urp-render-graph-migration/SKILL.md)。旧版の関数を残し、`UNITY_6000_0_OR_NEWER` で分岐する。
- すべてのSkillは作業手順であり、リポジトリへの書込・Unity実行・Merge権限を付与しない。1件の依頼でも主担当のSkillを優先し、必要時だけ別Skillへ引き継ぐ。

## 検証と報告

- ノート変更後に`python meta/tools/check_vault.py`（Windowsでは`meta\tools\check-vault.cmd`）を実行する。
- ローカルGitとGitHub Private Remoteは両方必須。VaultでGitを初期化し必須構成ファイルを追跡する。初回導入時のみ`--pre-commit`の未Commit・未origin WARNを許容するが、導入完了には`--verify-remote`でPrivate/Push済みを確認し、Actionsの成功も必要。通常検証S9/S10 ERRORは修正対象。見出しアンカーの一致と外部URLの生存はPhase 1では検査しない。
- 自ら選んだ調査・検証方法が失敗した場合は、既存の権限・規約・必要な根拠を維持して別の方法を試し、独立して実施できる範囲を完了する。追加指示では有効な根拠と確定済みDecisionを維持し、影響箇所だけ再確認する。
- 何を更新したか、根拠、確認済みの範囲、未検証の項目、ユーザー承認待ちを分けて報告する。
