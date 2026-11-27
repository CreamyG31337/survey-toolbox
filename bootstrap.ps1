<#
.SYNOPSIS
    One-command Windows bootstrap for Survey Toolbox.
.DESCRIPTION
    Checks for Git, Python 3.13, and uv 0.12.16 (installing missing ones per-user
    without admin where possible), creates site.toml from site.example.toml if missing,
    and runs _hub\sync.py to clone all tools, build .venv, and run tests.
#>
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

Write-Host "=== Survey Toolbox Bootstrap ===" -ForegroundColor Cyan

# 1. Check Git
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "Git not found. Installing Git for Windows via winget..." -ForegroundColor Yellow
    winget install --id Git.Git -e --scope user --accept-source-agreements --accept-package-agreements
    Write-Host "Git installed. Please open a new terminal and re-run .\bootstrap.ps1" -ForegroundColor Green
    exit 0
}

# 2. Check / install uv 0.12.16 into %USERPROFILE%\.local\bin
$localBin = Join-Path $env:USERPROFILE '.local\bin'
$uvExe = Join-Path $localBin 'uv.exe'
$needUv = $true
if (Test-Path $uvExe) {
    $ver = & $uvExe --version 2>$null
    if ($ver -match '0\.12\.16') { $needUv = $false }
}
if ($needUv) {
    Write-Host "Downloading uv 0.12.16 to $localBin ..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Force -Path $localBin | Out-Null
    $zip = Join-Path $env:TEMP 'uv-0.12.16.zip'
    $tmp = Join-Path $env:TEMP 'uv-0.12.16-extract'
    Invoke-WebRequest -Uri 'https://github.com/astral-sh/uv/releases/download/0.12.16/uv-x86_64-pc-windows-msvc.zip' -OutFile $zip
    if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
    Expand-Archive -Path $zip -DestinationPath $tmp -Force
    Copy-Item (Join-Path $tmp 'uv.exe') $uvExe -Force
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
    if ($userPath -notlike "*$localBin*") {
        [Environment]::SetEnvironmentVariable('Path', "$localBin;$userPath", 'User')
    }
    $env:Path = "$localBin;$env:Path"
}
Write-Host "uv: $(& $uvExe --version)" -ForegroundColor Green

# 3. Check Python 3.13 (prefer python.org py -3.13 for signed launcher; fall back to uv python)
$pyCmd = $null
if (Get-Command py -ErrorAction SilentlyContinue) {
    $py313 = & py -3.13 -c "import sys; print(sys.executable)" 2>$null
    if ($LASTEXITCODE -eq 0 -and $py313) { $pyCmd = $py313.Trim() }
}
if (-not $pyCmd) {
    Write-Host "Python 3.13 not found via py launcher; installing via uv..." -ForegroundColor Yellow
    & $uvExe python install 3.13
    $pyCmd = (& $uvExe python find 3.13).Trim()
}
Write-Host "Python 3.13: $pyCmd" -ForegroundColor Green

# 4. Create site.toml if missing
$siteToml = Join-Path $Root 'site.toml'
if (-not (Test-Path $siteToml)) {
    Write-Host "`nLet's create your local site.toml (gitignored, never pushed):" -ForegroundColor Cyan
    $company = Read-Host "Company name (Enter for 'YOUR COMPANY')"
    if (-not $company) { $company = 'YOUR COMPANY' }
    $project = Read-Host "Project name (Enter for 'Example Project')"
    if (-not $project) { $project = 'Example Project' }
    $projNum = Read-Host "Project number (Enter for '0000')"
    if (-not $projNum) { $projNum = '0000' }
    $logo = Read-Host "Path to SVG/PDF logo file (optional, Enter to skip)"
    $crs = Read-Host "CRS note (Enter for 'NAD83(CSRS) / UTM zone 10N')"
    if (-not $crs) { $crs = 'NAD83(CSRS) / UTM zone 10N' }

    $esc = { param($s) $s.Replace('\', '\\').Replace('"', '\"') }
    $content = @"
# Local site configuration (gitignored).
company = "$(& $esc $company)"
project = "$(& $esc $project)"
project_number = "$(& $esc $projNum)"
logo = "$(& $esc $logo)"
crs = "$(& $esc $crs)"
"@
    Set-Content -Path $siteToml -Value $content -Encoding UTF8
    Write-Host "Wrote site.toml" -ForegroundColor Green
}

# 5. Clone all tools, build .venv, run tests
Write-Host "`nSyncing tools and running tests..." -ForegroundColor Cyan
& $pyCmd (Join-Path $Root '_hub\sync.py')
if ($LASTEXITCODE -ne 0) {
    Write-Host "Sync finished with warnings/errors (exit code $LASTEXITCODE). Check output above." -ForegroundColor Yellow
    exit $LASTEXITCODE
}
Write-Host "`nAll set! Open this folder in Antigravity or Claude Code and ask for survey work in plain English." -ForegroundColor Green
