#!/usr/bin/env python3
"""Install managed Codex skills into the local Codex skills directory."""

from __future__ import annotations

import json
import shutil
import argparse
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = REPO_ROOT / "manifests" / "skills.lock.json"


def load_manifest() -> dict:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def install_target_root() -> Path:
    return Path.home() / ".codex" / "skills"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--target",
        type=Path,
        default=install_target_root(),
        help="Codex skills directory to install into. Defaults to ~/.codex/skills.",
    )
    return parser.parse_args()


def install(target_root: Path | None = None) -> None:
    manifest = load_manifest()
    target_root = target_root or install_target_root()
    target_root.mkdir(parents=True, exist_ok=True)

    for skill in manifest["skills"]:
        source = REPO_ROOT / skill["path"]
        target = target_root / skill["install_as"]

        if not source.exists():
            raise FileNotFoundError(f"Missing skill source: {source}")

        if target.exists():
            shutil.rmtree(target)

        shutil.copytree(source, target)
        print(f"Installed {skill['name']} -> {target}")

    print("Done. Restart Codex to reload skills.")


def main() -> None:
    args = parse_args()
    install(args.target)


if __name__ == "__main__":
    main()
