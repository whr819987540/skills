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

```console
python scripts/install_skills.py
```

The script copies managed skills into:

```text
C:\Users\<you>\.codex\skills
```

Restart Codex after installing or updating skills so the loader can refresh its skill list.

## Update Third-party Skills

To refresh mirrored third-party skills from their upstream GitHub repositories, run:

```console
python scripts/update_third_party_skills.py
```

Update a single third-party skill:

```console
python scripts/update_third_party_skills.py --name context7-mcp
```

Preview what would be updated:

```console
python scripts/update_third_party_skills.py --dry-run
```

Add `--install` to copy the refreshed skills into `~/.codex/skills` after updating the repository mirror.
