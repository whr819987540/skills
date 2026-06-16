# Codex Skills

This repository is the source of truth for personal Codex skills.
The runtime directory under `~/.codex/skills` is treated as a rebuildable install target.

## Layout

- `authored/`: skills maintained directly in this repository.
- `third-party/`: external skills mirrored here with their upstream source recorded.
- `manifests/skills.lock.json`: install metadata, source URLs, and local target names.
- `scripts/`: helper scripts for installing the repository contents into Codex.

## Managed Skills

Authored:

- `paper-survey-downloader`
- `paper-search-download`

Third-party:

- `mineru-document-extractor` from `opendatalab/MinerU-Ecosystem`
- `context7-mcp` from `upstash/context7`

## Install

From the repository root, run:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/install-skills.ps1
```

The script copies managed skills into:

```text
C:\Users\<you>\.codex\skills
```

Restart Codex after installing or updating skills so the loader can refresh its skill list.

## Update Third-party Skills

To refresh mirrored third-party skills from their upstream GitHub repositories, run:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/update-third-party-skills.ps1
```

Update a single third-party skill:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/update-third-party-skills.ps1 -Name context7-mcp
```

Preview what would be updated:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/update-third-party-skills.ps1 -DryRun
```

Add `-Install` to copy the refreshed skills into `~/.codex/skills` after updating the repository mirror.
