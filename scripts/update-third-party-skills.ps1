[CmdletBinding()]
param(
    [string[]]$Name,
    [switch]$Install,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$manifestPath = Join-Path $repoRoot "manifests\skills.lock.json"
$manifest = Get-Content -Raw -LiteralPath $manifestPath | ConvertFrom-Json

function Invoke-Git {
    param([string[]]$Arguments)

    & git @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "git $($Arguments -join ' ') failed with exit code $LASTEXITCODE"
    }
}

function Assert-UnderRepo {
    param([string]$Path)

    $fullPath = [System.IO.Path]::GetFullPath($Path)
    $rootPath = [System.IO.Path]::GetFullPath($repoRoot)
    if (-not $fullPath.StartsWith($rootPath, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to update a path outside the repository: $fullPath"
    }
}

function Format-FrontmatterValue {
    param([string]$Value)

    $escaped = $Value.Replace("\", "\\").Replace('"', '\"')
    return "`"$escaped`""
}

function Read-Utf8File {
    param([string]$Path)

    return [System.IO.File]::ReadAllText($Path, [System.Text.Encoding]::UTF8)
}

function Write-Utf8File {
    param(
        [string]$Path,
        [string]$Content
    )

    $encoding = [System.Text.UTF8Encoding]::new($false)
    [System.IO.File]::WriteAllText($Path, $Content, $encoding)
}

function Set-SkillFrontmatter {
    param(
        [string]$SkillDir,
        [object]$Frontmatter
    )

    if ($null -eq $Frontmatter) {
        return
    }

    $skillFile = Join-Path $SkillDir "SKILL.md"
    if (-not (Test-Path -LiteralPath $skillFile)) {
        throw "Cannot patch frontmatter because SKILL.md is missing: $skillFile"
    }

    $content = Read-Utf8File $skillFile
    $match = [regex]::Match($content, "^(---\r?\n)(.*?)(\r?\n---\r?\n)", "Singleline")
    if (-not $match.Success) {
        throw "Cannot patch frontmatter because SKILL.md has no YAML frontmatter: $skillFile"
    }

    $lines = foreach ($property in $Frontmatter.PSObject.Properties) {
        "$($property.Name): $(Format-FrontmatterValue ([string]$property.Value))"
    }

    $body = $content.Substring($match.Length).TrimStart("`r", "`n")
    $newContent = "---`n$($lines -join "`n")`n---`n`n$body"
    Write-Utf8File -Path $skillFile -Content $newContent
}

$thirdPartySkills = @($manifest.skills | Where-Object { $_.type -eq "third-party" })
if ($Name -and $Name.Count -gt 0) {
    $requested = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
    foreach ($item in $Name) {
        [void]$requested.Add($item)
    }

    $thirdPartySkills = @($thirdPartySkills | Where-Object {
        $requested.Contains($_.name) -or $requested.Contains($_.install_as)
    })
}

if ($thirdPartySkills.Count -eq 0) {
    throw "No matching third-party skills found."
}

$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) "codex-skills-update-$([System.Guid]::NewGuid().ToString('N'))"

try {
    foreach ($skill in $thirdPartySkills) {
        if (-not $skill.upstream_repo -or -not $skill.upstream_path -or -not $skill.ref) {
            throw "Missing upstream metadata for $($skill.name)."
        }

        $repoUrl = "https://github.com/$($skill.upstream_repo).git"
        $checkoutDir = Join-Path $tempRoot $skill.name
        $targetDir = Join-Path $repoRoot $skill.path
        Assert-UnderRepo $targetDir

        Write-Host "Updating $($skill.name)"
        Write-Host "  from $repoUrl@$($skill.ref):$($skill.upstream_path)"
        Write-Host "  into $targetDir"

        if ($DryRun) {
            continue
        }

        New-Item -ItemType Directory -Force -Path $tempRoot | Out-Null

        Invoke-Git @(
            "clone",
            "--depth", "1",
            "--filter=blob:none",
            "--sparse",
            "--branch", $skill.ref,
            $repoUrl,
            $checkoutDir
        )
        Invoke-Git @("-C", $checkoutDir, "sparse-checkout", "set", $skill.upstream_path)

        $sourceDir = Join-Path $checkoutDir $skill.upstream_path
        if (-not (Test-Path -LiteralPath $sourceDir)) {
            throw "Upstream path not found after checkout: $sourceDir"
        }

        if (Test-Path -LiteralPath $targetDir) {
            Remove-Item -LiteralPath $targetDir -Recurse -Force
        }

        New-Item -ItemType Directory -Force -Path $targetDir | Out-Null
        Get-ChildItem -Force -LiteralPath $sourceDir | Copy-Item -Destination $targetDir -Recurse -Force

        Set-SkillFrontmatter -SkillDir $targetDir -Frontmatter $skill.frontmatter_replace
        Write-Host "  updated"
    }
}
finally {
    if (-not $DryRun -and (Test-Path -LiteralPath $tempRoot)) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force
    }
}

if ($Install) {
    & (Join-Path $PSScriptRoot "install-skills.ps1")
}

Write-Host "Done. Review git diff before committing third-party updates."
