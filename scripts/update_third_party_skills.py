#!/usr/bin/env python3
"""Refresh mirrored third-party Codex skills from upstream GitHub repos."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import install_skills


REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = REPO_ROOT / "manifests" / "skills.lock.json"


def load_manifest() -> dict:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def run_git(*args: str, cwd: Path | None = None) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True)


def assert_under_repo(path: Path) -> None:
    full_path = path.resolve()
    repo_root = REPO_ROOT.resolve()
    try:
        full_path.relative_to(repo_root)
    except ValueError as exc:
        raise ValueError(f"Refusing to update a path outside the repository: {full_path}") from exc


def yaml_quote(value: object) -> str:
    text = str(value)
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def replace_frontmatter(skill_dir: Path, frontmatter: dict | None) -> None:
    if not frontmatter:
        return

    skill_file = skill_dir / "SKILL.md"
    if not skill_file.exists():
        raise FileNotFoundError(f"Cannot patch frontmatter because SKILL.md is missing: {skill_file}")

    content = skill_file.read_text(encoding="utf-8")
    if not content.startswith("---"):
        raise ValueError(f"Cannot patch frontmatter because SKILL.md has no YAML frontmatter: {skill_file}")

    newline = "\r\n" if "\r\n" in content[:200] else "\n"
    marker = f"{newline}---{newline}"
    end = content.find(marker, 3)
    if end == -1:
        raise ValueError(f"Cannot find the end of YAML frontmatter: {skill_file}")

    body = content[end + len(marker) :].lstrip("\r\n")
    lines = [f"{key}: {yaml_quote(value)}" for key, value in frontmatter.items()]
    new_content = "---\n" + "\n".join(lines) + "\n---\n\n" + body
    skill_file.write_text(new_content, encoding="utf-8", newline="\n")


def matching_third_party_skills(manifest: dict, names: list[str]) -> list[dict]:
    skills = [skill for skill in manifest["skills"] if skill.get("type") == "third-party"]
    if not names:
        return skills

    requested = {name.lower() for name in names}
    return [
        skill
        for skill in skills
        if skill["name"].lower() in requested or skill["install_as"].lower() in requested
    ]


def update_skill(skill: dict, temp_root: Path, dry_run: bool) -> None:
    for field in ("upstream_repo", "upstream_path", "ref"):
        if not skill.get(field):
            raise ValueError(f"Missing {field} metadata for {skill['name']}")

    repo_url = f"https://github.com/{skill['upstream_repo']}.git"
    checkout_dir = temp_root / skill["name"]
    target_dir = REPO_ROOT / skill["path"]
    assert_under_repo(target_dir)

    print(f"Updating {skill['name']}")
    print(f"  from {repo_url}@{skill['ref']}:{skill['upstream_path']}")
    print(f"  into {target_dir}")

    if dry_run:
        return

    run_git(
        "clone",
        "--depth",
        "1",
        "--filter=blob:none",
        "--sparse",
        "--branch",
        skill["ref"],
        repo_url,
        str(checkout_dir),
    )
    run_git("-C", str(checkout_dir), "sparse-checkout", "set", skill["upstream_path"])

    source_dir = checkout_dir / skill["upstream_path"]
    if not source_dir.exists():
        raise FileNotFoundError(f"Upstream path not found after checkout: {source_dir}")

    if target_dir.exists():
        shutil.rmtree(target_dir)

    shutil.copytree(source_dir, target_dir)
    replace_frontmatter(target_dir, skill.get("frontmatter_replace"))
    print("  updated")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", action="append", default=[], help="Third-party skill name to update.")
    parser.add_argument("--install", action="store_true", help="Install skills after updating mirrors.")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be updated without changing files.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    manifest = load_manifest()
    skills = matching_third_party_skills(manifest, args.name)
    if not skills:
        raise ValueError("No matching third-party skills found.")

    with tempfile.TemporaryDirectory(prefix="codex-skills-update-") as temp_dir:
        temp_root = Path(temp_dir)
        for skill in skills:
            update_skill(skill, temp_root, args.dry_run)

    if args.install:
        install_skills.install()

    print("Done. Review git diff before committing third-party updates.")


if __name__ == "__main__":
    main()
