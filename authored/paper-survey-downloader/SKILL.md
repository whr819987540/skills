---
name: paper-survey-downloader
description: Search academic papers for a user-specified topic, defaulting to computer science when no domain is given; gather a broad candidate list with short Chinese summaries, ask the user to choose papers, then download selected PDFs into per-paper subdirectories and create structured Chinese Markdown introductions. Use for literature search, paper survey, arXiv/ACM/IEEE/OpenReview paper collection, and local paper-note organization tasks.
---

# Paper Survey Downloader

## Workflow

1. Clarify the topic only when necessary. If the user gives no field, assume computer science. Preserve any constraints such as year range, venue, method, keywords, language, or "only model splitting/cloud-edge/LLM" style filters.
2. Search broadly before narrowing. Prefer scholarly and primary sources: arXiv, OpenReview, ACM, IEEE, USENIX, VLDB, NeurIPS/ICLR/ICML/CVPR/ACL proceedings, Semantic Scholar, DBLP, and authors' official pages. Use general web search only to discover paper pages or PDFs.
3. Return a candidate list first. Include as many relevant papers as reasonably useful, grouped by relevance. For each paper give:
   - title
   - year and venue/preprint source when available
   - link
   - one short Chinese introduction paragraph
   - why it matches the topic
4. Ask the user to choose which papers to download. Do not download the whole list unless the user explicitly asks for all of them.
5. After selection, create an output directory in the current workspace unless the user names another path. Use a concise topic slug, for example `cloud_edge_llm_split_papers`.
6. Create one subdirectory per selected paper. Use a stable numbered prefix and ASCII-safe short name, for example `01_EdgeShard`.
7. Download the PDF into that subdirectory. Prefer the official PDF URL. If a PDF is unavailable, save a `source.md` containing the paper page link and explain the missing PDF in the final response.
8. Create a Chinese Markdown file in the same subdirectory, usually `README.md`.
9. Create a root `README.md` index listing all selected papers, local paths, PDF status, and a one-line topic tag.
10. Verify every selected subdirectory has a PDF or source note and a Markdown introduction.

## Markdown Structure

Each paper's `README.md` must include these sections in Chinese:

```markdown
# <论文标题>

## 文件

- PDF: `<pdf filename>`
- 来源: <paper page or PDF URL>
- 年份/ venue: <known value or "未确认">

## 摘要

## 研究背景与动机

## 方案

## 实验结果

## 局限

## 总结
```

Write the content as a detailed Chinese explanation, not a machine-translated abstract. If exact experimental numbers are not available from the accessible metadata, say `论文需进一步精读确认具体数值` instead of inventing numbers.

## Download Helper

Use `scripts/create_paper_collection.py` after the user selects papers. Build a JSON manifest with this shape:

```json
{
  "collection_title": "云边协同大模型推理论文整理",
  "papers": [
    {
      "title": "Paper title",
      "short_name": "EdgeShard",
      "year": "2024",
      "venue": "arXiv",
      "source_url": "https://arxiv.org/abs/2405.14371",
      "pdf_url": "https://arxiv.org/pdf/2405.14371",
      "abstract": "中文摘要...",
      "background": "中文背景与动机...",
      "method": "中文方案...",
      "experiments": "中文实验结果...",
      "limitations": "中文局限...",
      "summary": "中文总结...",
      "tag": "模型拆分/云边协同"
    }
  ]
}
```

Run:

```bash
python <skill_dir>/scripts/create_paper_collection.py manifest.json --out <output_dir>
```

The script creates numbered subdirectories, downloads PDFs when `pdf_url` is present, writes paper `README.md` files, and writes the root index.

## Quality Rules

- Prefer precision over fullness. Mark uncertain metadata explicitly.
- Do not present non-peer-reviewed arXiv work as accepted unless confirmed.
- Distinguish strict model/layer splitting from request routing, small-large model collaboration, speculative decoding, and semantic decomposition.
- Keep filenames ASCII-safe even when Markdown content is Chinese.
- If download fails, retry with a browser-like user agent or alternate official PDF link before giving up.
- Do not use pirated paper mirrors.
