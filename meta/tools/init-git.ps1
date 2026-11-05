# UnityKB Git初期化: 既存Repositoryや既存Indexを上書きしない。Commit/Pushは行わない。
$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Gitがありません。Git for Windowsをインストールし、新しいPowerShellで実行してください。"
}

# 未初期化RepositoryのstderrをGitの終了コードで判定する。
$ErrorActionPreference = "Continue"
$GitRoot = & git -C $Root rev-parse --show-toplevel 2>$null
$RootProbeExitCode = $LASTEXITCODE
$ErrorActionPreference = "Stop"
if ($RootProbeExitCode -ne 0) {
    & git -C $Root init -b main
    if ($LASTEXITCODE -ne 0) { throw "git initに失敗しました。" }
    Write-Host "[Git] UnityKBに新規Repositoryを作成しました。"
} else {
    $ResolvedGitRoot = [System.IO.Path]::GetFullPath($GitRoot).TrimEnd('\', '/')
    $ResolvedRoot = [System.IO.Path]::GetFullPath($Root).TrimEnd('\', '/')
    if (-not [string]::Equals($ResolvedGitRoot, $ResolvedRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Git RootがVaultと異なります: $GitRoot。親Repositoryへ混入させないため停止しました。"
    }
    Write-Host "[Git] 既存Repositoryを検出しました。Git履歴は変更しません。"
}

$ErrorActionPreference = "Continue"
& git -C $Root rev-parse --verify --quiet HEAD *> $null
$HeadProbeExitCode = $LASTEXITCODE
$ErrorActionPreference = "Stop"
$HasCommit = $HeadProbeExitCode -eq 0
$IndexFiles = @(& git -C $Root ls-files)
if ($LASTEXITCODE -ne 0) { throw "Git Indexを確認できません。" }

if (-not $HasCommit -and $IndexFiles.Count -eq 0) {
    # 明示AllowlistのみStage。tempや個人用Obsidian設定は追加しない。
    & git -C $Root add -- .gitignore .obsidian/app.json README.md AGENTS.md home.md topics.md .github development meta
    if ($LASTEXITCODE -ne 0) { throw "初期ファイルのStageに失敗しました。" }
    Write-Host "[Git] 初期ファイルのみStageしました。Commitはまだしていません。"
} else {
    Write-Host "[Git] 既存のCommit/Indexがあるため自動Stageは行いません。"
}

& git -C $Root diff --cached --check
if ($LASTEXITCODE -ne 0) { throw "Stageした差分にエラーがあります。" }
Write-Host ""
Write-Host "[Git] Stage内容の確認"
& git -C $Root diff --cached --stat
Write-Host ""
Write-Host "[Git] Git status"
& git -C $Root status --short
Write-Host ""
Write-Host "差分・機密情報を確認し、Validatorの --pre-commit が成功した後、初回Commitしてください。"
Write-Host "  git -C `"$Root`" diff --cached"
Write-Host "  git -C `"$Root`" commit -m `"Initialize UnityKB vault`""
Write-Host "Commit後は check-vault.cmd（--pre-commitなし）を再実行してください。"
