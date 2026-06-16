#!/usr/bin/env python3
"""Create a local paper collection from a JSON manifest."""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


def safe_slug(value: str, fallback: str) -> str:
    value = value or fallback
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", value.strip())
    value = re.sub(r"_+", "_", value).strip("._-")
    return value[:80] or fallback


def download(url: str, destination: Path, retries: int = 3) -> tuple[bool, str]:
    if not url:
        return False, "missing pdf_url"
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 paper-survey-downloader/1.0",
            "Accept": "application/pdf,*/*",
        },
    )
    last_error = ""
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                data = response.read()
            if len(data) < 1000:
                raise ValueError(f"downloaded file is too small: {len(data)} bytes")
            destination.write_bytes(data)
            return True, f"downloaded {len(data)} bytes"
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            last_error = f"attempt {attempt}: {exc}"
            time.sleep(1.5 * attempt)
    return False, last_error


def paper_markdown(paper: dict, pdf_name: str | None, status: str) -> str:
    title = paper.get("title", "Untitled paper")
    source = paper.get("source_url") or paper.get("pdf_url") or "未提供"
    year = paper.get("year") or "未确认"
    venue = paper.get("venue") or "未确认"
    sections = {
        "摘要": paper.get("abstract") or "待补充。建议精读论文摘要、引言和结论后完善。",
        "研究背景与动机": paper.get("background") or "待补充。",
        "方案": paper.get("method") or "待补充。",
        "实验结果": paper.get("experiments") or "待补充。若无法确认具体数值，应标注为论文需进一步精读确认具体数值。",
        "局限": paper.get("limitations") or "待补充。",
        "总结": paper.get("summary") or "待补充。",
    }
    lines = [
        f"# {title}",
        "",
        "## 文件",
        "",
        f"- PDF: `{pdf_name}`" if pdf_name else "- PDF: 未下载成功",
        f"- 下载状态: {status}",
        f"- 来源: {source}",
        f"- 年份/venue: {year} / {venue}",
        "",
    ]
    for heading, body in sections.items():
        lines.extend([f"## {heading}", "", str(body).strip(), ""])
    return "\n".join(lines).rstrip() + "\n"


def root_index(collection_title: str, rows: list[dict]) -> str:
    lines = [
        f"# {collection_title}",
        "",
        "本目录由 `paper-survey-downloader` skill 根据用户选择的论文生成。每篇论文位于独立子目录中，包含 PDF 或来源说明，以及中文结构化介绍。",
        "",
        "| 序号 | 论文 | 本地目录 | PDF 状态 | 标签 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['index']} | {row['title']} | `{row['directory']}` | {row['status']} | {row['tag']} |"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    papers = manifest.get("papers", [])
    if not papers:
        print("manifest has no papers", file=sys.stderr)
        return 2

    args.out.mkdir(parents=True, exist_ok=True)
    rows = []
    for idx, paper in enumerate(papers, 1):
        short_name = safe_slug(paper.get("short_name") or paper.get("title", ""), f"paper_{idx:02d}")
        directory_name = f"{idx:02d}_{short_name}"
        paper_dir = args.out / directory_name
        paper_dir.mkdir(parents=True, exist_ok=True)

        pdf_name = f"{short_name}.pdf"
        pdf_path = paper_dir / pdf_name
        ok, status = download(paper.get("pdf_url", ""), pdf_path)
        if not ok:
            pdf_name = None
            if pdf_path.exists():
                pdf_path.unlink()
            (paper_dir / "source.md").write_text(
                f"# Source\n\n- Title: {paper.get('title', 'Untitled paper')}\n"
                f"- Source: {paper.get('source_url') or paper.get('pdf_url') or '未提供'}\n"
                f"- Download status: {status}\n",
                encoding="utf-8",
            )

        (paper_dir / "README.md").write_text(paper_markdown(paper, pdf_name, status), encoding="utf-8")
        rows.append(
            {
                "index": idx,
                "title": paper.get("title", "Untitled paper"),
                "directory": directory_name,
                "status": "已下载" if ok else f"未下载: {status}",
                "tag": paper.get("tag", ""),
            }
        )

    title = manifest.get("collection_title") or "论文整理"
    (args.out / "README.md").write_text(root_index(title, rows), encoding="utf-8")
    print(f"Created {len(rows)} paper directories under {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
