Param(
    [string]$Python = "python",
    [switch]$SkipDependencyInstall
)

$ErrorActionPreference = "Stop"

$ScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
$RepoRoot = Resolve-Path (Join-Path $ScriptRoot "..\..")
Push-Location $RepoRoot

try {
    if (-not $SkipDependencyInstall) {
        & $Python -m pip install --upgrade pip
        & $Python -m pip install -r "script\requirement.txt"
        & $Python -m pip install pyinstaller
    }

    $buildDir = Join-Path $RepoRoot "build"
    $distDir = Join-Path $RepoRoot "dist"
    if (Test-Path $buildDir) {
        Remove-Item $buildDir -Recurse -Force
    }
    if (Test-Path $distDir) {
        Remove-Item $distDir -Recurse -Force
    }

    $specPath = Resolve-Path (Join-Path $ScriptRoot "pubmed_get.spec")
    & $Python -m PyInstaller --noconfirm $specPath

    Write-Host "Build finished. Executable available in: $distDir\PubMedGet" -ForegroundColor Green
}
finally {
    Pop-Location
}

