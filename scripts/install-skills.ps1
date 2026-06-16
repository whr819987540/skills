$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$manifestPath = Join-Path $repoRoot "manifests\skills.lock.json"
$manifest = Get-Content -Raw -LiteralPath $manifestPath | ConvertFrom-Json

$targetRoot = Join-Path $HOME ".codex\skills"
New-Item -ItemType Directory -Force -Path $targetRoot | Out-Null

foreach ($skill in $manifest.skills) {
    $source = Join-Path $repoRoot $skill.path
    $target = Join-Path $targetRoot $skill.install_as

    if (-not (Test-Path -LiteralPath $source)) {
        throw "Missing skill source: $source"
    }

    if (Test-Path -LiteralPath $target) {
        Remove-Item -LiteralPath $target -Recurse -Force
    }

    Copy-Item -LiteralPath $source -Destination $target -Recurse
    Write-Host "Installed $($skill.name) -> $target"
}

Write-Host "Done. Restart Codex to reload skills."
