# GitHub Private Repositoryを作成または接続する。明示的な -CreateRepository が必要。Pushしない。
param(
    [switch]$CreateRepository
)
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$Repository = 'DarumaPPAP/UnityKB'

if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'Git for Windowsが必要です。' }
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw 'GitHub CLI (gh) が必要です。' }
& gh auth status --active
if ($LASTEXITCODE -ne 0) { throw 'GitHub認証がありません。gh auth loginを実行してください。' }

$Top = (& git -C $Root rev-parse --show-toplevel)
if ($LASTEXITCODE -ne 0 -or [System.IO.Path]::GetFullPath($Top).TrimEnd('\','/') -ine [System.IO.Path]::GetFullPath($Root).TrimEnd('\','/')) {
    throw 'Vault RootとGit Rootが一致しません。'
}
& git -C $Root rev-parse --verify HEAD *> $null
if ($LASTEXITCODE -ne 0) { throw '初回Commit後に接続してください。' }
$CurrentBranch = (& git -C $Root branch --show-current).Trim()
if ($CurrentBranch -ne 'main') { throw '初回接続はmainブランチで行ってください。' }

# 既存originの取り違えを検出。誤って他RepositoryへPushさせない。
$ErrorActionPreference = 'Continue'
$Origin = (& git -C $Root remote get-url origin 2>$null)
$OriginExit = $LASTEXITCODE
$ErrorActionPreference = 'Stop'
if ($OriginExit -eq 0) {
    if ($Origin -notmatch '^(https://github\.com/|git@github\.com:|ssh://git@github\.com/)DarumaPPAP/UnityKB(\.git)?/?$') {
        throw "別のoriginが既に設定されています: $Origin"
    }
}

$ErrorActionPreference = 'Continue'
$RepoInfo = (& gh repo view $Repository --json nameWithOwner,isPrivate 2>$null)
$RepoExit = $LASTEXITCODE
$ErrorActionPreference = 'Stop'
if ($RepoExit -ne 0) {
    if (-not $CreateRepository) {
        throw "GitHub側の $Repository が見つかりません。新規作成する場合は -CreateRepository を指定してください。"
    }
    if ($OriginExit -eq 0) { throw 'originが既に設定されているため、自動作成は中止しました。' }
    & gh repo create $Repository --private --source $Root --remote origin
    if ($LASTEXITCODE -ne 0) { throw 'GitHubリポジトリ作成に失敗しました。' }
    Write-Host "GitHubにPrivate Repositoryを作成しました: $Repository"
} else {
    $Info = $RepoInfo | ConvertFrom-Json
    if ($Info.isPrivate -ne $true -or $Info.nameWithOwner -ine $Repository) {
        throw 'GitHub Repositoryの所有者またはPrivate設定が異なります。'
    }
    if ($OriginExit -ne 0) {
        & git -C $Root remote add origin 'https://github.com/DarumaPPAP/UnityKB.git'
        if ($LASTEXITCODE -ne 0) { throw 'origin追加に失敗しました。' }
    }
    Write-Host '既存のPrivate Repositoryにoriginを接続しました。'
}

Write-Host 'originを確認してください:'
& git -C $Root remote -v
Write-Host '内容を確認した後、自分でPushしてください:'
Write-Host '  gh auth setup-git'
Write-Host '  git push -u origin main'
Write-Host '  .\meta\tools\check-vault.cmd --verify-remote'
