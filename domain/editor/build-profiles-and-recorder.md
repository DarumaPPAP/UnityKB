---
title: "Build Profiles・Recorderの制作フロー"
type: explanation
status: reviewed
source_checked: 2026-11-08
sources:
  - "https://docs.unity3d.com/6000.1/Documentation/Manual/build-profiles-override-settings.html"
  - "https://docs.unity.com/en-us/engine/6000.0/manual/building-and-publishing/build-settings/build-profiles-reference"
---

# Build Profiles・Recorderの制作フロー

## Build Profiles

原典p.26ではDebug/Test/ReleaseやPlatform別に複数のBuild構成を切り替える用途を紹介。Build Profileはビルド用設定の再利用単位であり、globalなPlayer Settingsと混同しない。

- ProfileのScripting Definesは既存の定義に加算される。切替でCompilation/Domain Reloadが発生する可能性に注意する。
- Player Settings Overridesはプロファイル毎の変更。Active Profileを変えた場合は実行する設定の差分を必ず記録。
- 収集すべきBuild情報はCommit SHA、Profile、Platform、Scene List、Defines、Development Build、Graphics/Quality、Build出力物。
- 定義・署名・秘密情報は分ける。署名KeyなどのSecretをBuild Profileに直書きしない。

## Recorder

原典p.27はPlay Mode中の動画、画像Sequence、Animation Dataの収録を説明。Alpha付き出力はRender PipelineとRecorder設定で対応条件が異なるため、対象出力形式と実際の透過を確認。

## 実務検証

同じCommitからDebugとRelease両Profileでビルドし、オプション一覧・Player動作・ログ出力・含まれるシーン・Shader Variantを比較する。Recorderは演出比較や画質レビュー用とし、実機FPSのBaselineには使わない。

原典：提供PDF p.26–27。公式資料のURLは出典の版を追うためであり、汎用的なBuild方法をその版に限定しない。
