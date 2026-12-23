$ErrorActionPreference = "Stop"

$projectLauncher = Join-Path $PSScriptRoot "portfolio_site\run.ps1"
if (-not (Test-Path -LiteralPath $projectLauncher)) {
    throw "Portfolio launcher not found: $projectLauncher"
}

& $projectLauncher
exit $LASTEXITCODE
