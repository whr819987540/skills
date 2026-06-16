---
name: paper-search-download
description: Search academic papers from official scholarly websites/APIs, optionally using only web.search_query when search MCP is allowed, present many candidate papers with one-paragraph Chinese introductions for user selection, then download selected PDFs into venue/year/title-named subdirectories, convert PDFs to text with MinerU MCP when available, write or regenerate detailed Chinese summary.md files, and create or update a root README.md that summarizes, prioritizes, and groups the selected papers. Use when Codex is asked to find recent papers, collect literature, download PDFs, build a local paper library, summarize papers in Chinese, regenerate or deepen summary.md files, organize research results by paper title, or run a no-search-MCP paper discovery workflow through official APIs such as arXiv/OpenReview/proceedings pages.
---

# Paper Search Download

## Overview

Use this skill to perform a selection-first research workflow, and to regenerate detailed `summary.md` files for already downloaded papers:

1. Search official paper sources for as many relevant candidate papers as practical and present them with concise Chinese introductions.
2. Wait for the user to choose papers.
3. For each selected paper, create a standardized subdirectory containing the PDF and a detailed Chinese `summary.md`, then create a root `README.md`.
4. If the user asks to regenerate summaries for specific papers, reuse the existing paper folders and PDFs, then rewrite only the requested `summary.md` files unless the user explicitly asks for more.

Prefer primary scholarly sources and legally accessible PDFs. If a requested paper cannot be downloaded, still create its folder and `summary.md`, and record the download failure clearly.

## Workflow

### 1. Clarify the search target

Infer reasonable defaults from the user request. Ask a concise follow-up only when the missing information would materially change the search.

Capture:

- Research topic or question
- Number of papers, if specified
- Date range, venue, author, method, or domain constraints
- Output directory, if specified
- Whether preprints are acceptable
- Whether review/survey papers should be included or excluded

If the user does not specify an output directory, create a new folder in the current workspace named after the search topic, normalized to a safe filesystem name.

### 2. Search papers using allowed discovery paths

First choose the discovery mode from the user's constraints:

- **No-search-MCP mode**: If the user forbids search-class MCP/tools, do not call `web.search_query`, `firecrawl_search`, `tavily_search`, `tavily_research`, or any other search-class MCP/tool. Search only official scholarly APIs, official venue/proceedings pages, publisher/repository pages, DOI/metadata APIs, and direct known URLs.
- **Standard mode**: If search MCP is allowed, still prefer official APIs and scholarly sites first. Use `web.search_query` only as the allowed general search fallback or to discover official paper pages that will then be verified.

Use only these paper discovery paths:

1. Search directly on official scholarly websites, proceedings sites, repositories, publishers, venues, or their official APIs.
2. Use `web.search_query` as the only allowed search MCP, and only when the user has not forbidden search MCP/tools.

Do not use any other search-class MCP or automated search tool to discover papers. This includes but is not limited to `firecrawl_search`, `firecrawl_agent` for open-ended paper discovery, `tavily_search`, and `tavily_research`. When using `web.search_query`, verify every candidate against an official paper page, repository page, DOI/publisher page, or official PDF source before presentation or download. For source selection and fallback order, read `references/search-sources.md` when needed.

During search:

- Prefer peer-reviewed papers, official publisher pages, arXiv, PubMed Central, OpenReview, ACL Anthology, IEEE/ACM landing pages, DBLP venue pages, PMLR, USENIX, CVF, NeurIPS, ICML, ICLR, AAAI, IJCAI, and DOI/publisher records.
- Search broadly first. Collect more candidates than the final likely download set whenever the topic permits, so the user can make an informed selection. For recent or fast-moving topics, run multiple official-source queries instead of relying on one literal keyword query.
- Track enough metadata to cite and summarize each paper: title, authors, year, venue or source, DOI or stable URL, abstract, and PDF URL.
- Avoid duplicate records across preprint and published versions unless the user explicitly asks for both.
- Favor the most authoritative or latest version when duplicates exist.
- Keep a short search log mentally or in notes so final reporting can explain what was found and skipped.

In no-search-MCP mode, use official-source query expansion:

- Search arXiv API with multiple title/abstract query variants, date sorting when recency matters, and explicit `max_results`.
- Search OpenReview API for recent ICLR/NeurIPS/ICML/TMLR papers and use invitations, forum metadata, and decision/venue fields when available.
- Search official venue/proceedings pages, ACL Anthology, PMLR, CVF, USENIX, ACM/IEEE pages, DBLP, Crossref/DOI records, PubMed/PubMed Central, and publisher pages as appropriate for the field.
- Expand terms by acronyms, full forms, neighboring methods, and application context. For example, a "federated LoRA fine-tuning" query should also try variants such as `federated low-rank adaptation`, `federated PEFT`, `federated parameter-efficient fine-tuning`, `LoRA aggregation`, `heterogeneous LoRA`, `privacy-preserving federated LoRA`, and known method names found during search.
- Cross-check likely venue claims against an official venue/proceedings/OpenReview/DBLP/publisher page. If only arXiv metadata or comments mention an acceptance, label it as arXiv-reported rather than venue-confirmed.

When using arXiv or other official scholarly APIs:

- Explicitly set result-count parameters such as `max_results`; do not rely on API defaults.
- Prefer batch lookup by stable IDs, such as arXiv `id_list`, when IDs are known.
- Set a reasonable `User-Agent` when the API supports or expects one.
- On HTTP 429 or transient failures, wait before retrying and reduce request frequency; do not immediately loop requests.
- If an API returns fewer results than expected, check query syntax, result limits, pagination, and rate limiting before deciding that papers do not exist.

When the same work has both a preprint and a formal publication:

- Prefer the formal venue metadata, such as ACL, ICLR, NeurIPS, ICML, CVPR, IEEE, ACM, or a journal record, when it is available and authoritative.
- Keep both formal publication links and preprint links in metadata when useful.
- If the formal publication and preprint disagree on title, authors, year, or venue, use the formal publication metadata and note the discrepancy.
- If the formal PDF is not legally accessible but an arXiv PDF is available, use the arXiv PDF and record the PDF source as arXiv.
- Distinguish `venue` from `source`: `venue` is where the work was published; `source` is where metadata or the PDF was obtained.

### 3. Present candidates and wait for user selection

Before downloading anything, present the candidate list to the user and ask which papers to download.

Candidate list requirements:

- Include as many relevant candidates as practical, grouped or ranked when the list is long. For recent literature searches, prefer groups such as `核心推荐`, `补充方向`, and `综述/基准` when they help the user choose.
- For each candidate, provide: index, title, authors, year, venue/source, stable link, PDF availability, why it matches the topic, and a brief one-paragraph Chinese introduction.
- Keep each introduction concise but specific: summarize the problem, core method, and why the paper matters.
- If the user already requested a fixed number, still present a candidate pool unless they explicitly told Codex to choose automatically.
- Distinguish accepted venue, arXiv/preprint source, and unverified venue claims. Do not present a paper as accepted unless an official venue/proceedings/OpenReview/publisher/DBLP record confirms it.

Recommend papers that best match the user's request, prioritizing:

- Relevance to the user's exact topic
- Recency, when the task implies current literature
- Citation influence or venue quality, when visible
- Methodological diversity, when the user asks for a survey or overview
- Direct PDF availability, unless the user cares more about completeness than downloads

Do not proceed to download until the user has selected papers or explicitly authorizes Codex to choose.

### 4. Create the directory structure

Before creating or modifying directories, handle existing output safely:

- If the output directory already exists, first inventory existing subdirectories, PDFs, `summary.md` files, `README.md`, and manifest files.
- Do not delete or overwrite existing files unless they are confirmed to be old versions or duplicate artifacts for the same paper.
- If a partial paper directory already exists, reuse or migrate any valid PDF and useful existing summary content instead of starting from scratch.
- If an existing paper directory does not follow the standard naming convention, create the standard directory and migrate confirmed matching files into it; after migration, remove duplicate PDFs or stale per-paper README files for that same paper.
- If a directory name conflicts and the paper identity is uncertain, preserve the existing directory and append a numeric suffix to the new directory.

For each selected paper, create one subdirectory named:

```text
[{发表位置}{年份}]论文标题
```

Directory naming rules:

- `发表位置` should be a concise venue or journal abbreviation when available, such as `NeurIPS`, `ICML`, `ICLR`, `ACL`, `EMNLP`, `CVPR`, `SIGCOMM`, `USENIX Security`, `Nature`, `Science`, or `arxiv`.
- `年份` must be four digits.
- Use the paper title after the closing bracket.
- Remove or replace filesystem-invalid characters: `< > : " / \ | ? *`.
- Collapse repeated whitespace.
- Keep names readable; truncate very long names conservatively while preserving the distinctive title.
- If two titles normalize to the same folder name, append the publication year or a numeric suffix.

Each paper folder must contain:

- The paper PDF, named exactly the same as the subdirectory with `.pdf` appended.
- `summary.md`, written in Chinese.

If no PDF can be downloaded, omit the PDF file and state the reason in `summary.md`.

After all selected paper folders are created, add a `README.md` in the same parent directory as the paper subdirectories. Also create a machine-readable manifest in the output root, named `papers_manifest.json`, and update it as work progresses.

Manifest requirements:

- Include at least: title, authors, year, venue, source, source_url, pdf_url, folder_name, download_status, pdf_status, text_extraction_status, text_extraction_tool, text_path, summary_status, and summary_basis.
- Update the manifest after candidate confirmation, PDF download, PDF validation, PDF-to-text extraction, `summary.md` generation, and root `README.md` generation.
- On a resumed run, read the manifest first and cross-check it against the actual filesystem state.
- Keep temporary search or cache files inside an output-root `_metadata/` directory; do not scatter them in the workspace root.

### 5. Download PDFs

Download PDFs only from legitimate sources such as publisher pages, arXiv, PubMed Central, institutional repositories, author pages, or official conference pages.

Validate each downloaded PDF:

- Confirm the file exists and is non-empty.
- Prefer checking the first bytes or file type when practical.
- Confirm the PDF can be opened by a PDF parser when practical.
- Record PDF page count and file size when practical.
- Rename the final file to match the paper folder name plus `.pdf`.
- If a download URL returns HTML, an access-denied page, or a corrupted file, do not treat it as a successful PDF.
- If PDF validation or parsing fails, record the failure in both `papers_manifest.json` and the paper's `summary.md`.

Do not use piracy sources or bypass paywalls.

### 5.5 Convert PDFs to text

After validating each downloaded PDF and before writing summaries, convert the PDF to searchable text:

- Prefer the MinerU MCP when it is available. If a MinerU tool is not already visible, use the available tool-discovery mechanism to look for a MinerU PDF parsing/conversion tool before falling back.
- Use MinerU to convert the local PDF into Markdown or plain text with page/section structure preserved as much as the tool supports. If the tool returns images, layout blocks, formulas, tables, or page metadata, preserve useful text-oriented outputs.
- Save conversion artifacts inside the output-root `_metadata/` directory, not in the workspace root. Name text artifacts predictably, such as `<paper-folder-name>.mineru.md` or `<paper-folder-name>.mineru.txt`.
- Record `text_extraction_status`, `text_extraction_tool`, `text_path`, and any important extraction notes in `papers_manifest.json`.
- Prefer MinerU output over generic PDF text extraction for searching, section lookup, equation/table inspection, and page-referenced summaries.
- If MinerU is unavailable or fails, fall back to the best local PDF parser available, such as `pypdf` or a bundled document parser. Save fallback artifacts in `_metadata/` and clearly mark `text_extraction_tool` as the fallback parser.
- If all text extraction fails, continue from official abstracts and metadata, and state the limitation in both the manifest and `summary.md`.

### 6. Write Chinese `summary.md` files

Create a detailed Chinese summary for each paper. Use information from the PDF text converted in Step 5.5 whenever possible; if the PDF is unavailable or text extraction fails, use the abstract and trusted metadata pages and clearly state the limitation. The summary must be a substantive paper introduction, not a short abstract paraphrase.

Use this structure:

```markdown
# 论文标题

## 基本信息
- 标题：
- 作者：
- 年份：
- 发表 venue / 来源：
- DOI / 链接：
- PDF 状态：
- 总结依据：

## 摘要

## 一、研究背景与动机

## 二、核心问题与挑战

## 三、方法与核心设计

## 四、实验设置与实验结果

## 五、局限性与未来工作

## 六、总结
```

Summary requirements:

- Write in clear, professional Chinese.
- Write a detailed explanation comparable to a careful reading note. For a normal full paper, aim for at least 1200-2500 Chinese characters; for long or central papers, write more when the PDF contains enough information.
- Be specific to the paper; avoid generic filler and avoid one-sentence sections.
- Start with a concise opening paragraph that states the paper title, venue/source, authors or institutions when available, research problem, and high-level contribution.
- Mention whether the summary is based on the full PDF, selected PDF sections, or only metadata/abstract in `总结依据`.
- Preserve original English names for models, datasets, benchmarks, and technical terms when translation would reduce clarity.
- Render formulas as Markdown-compatible LaTeX. Use `$...$` for short inline formulas and `$$...$$` on separate lines for display equations. Keep display equations outside Markdown tables and list-item continuations when practical.
- When converting equations from PDFs, rewrite broken line wraps, missing subscripts/superscripts, Greek letters, matrices, sums, products, norms, and fractions into valid LaTeX syntax. Do not leave OCR fragments such as `alpha_i`, `w^ t + 1`, or unmatched braces if they would fail to render.
- If an equation is important but cannot be recovered accurately, describe it in Chinese and mark the exact formula as unresolved instead of inventing a clean-looking equation.
- Prefer using MinerU-converted PDF text when available. At minimum, inspect content corresponding to the abstract, introduction, method, experiments, and conclusion.
- If PDF text extraction fails, fall back to official abstracts and trusted metadata pages, and explicitly state that the summary is based only on abstract/metadata.
- Do not invent experimental numbers, datasets, baselines, or conclusions. If a detail cannot be confirmed from the PDF or official metadata, write that it is not specified or that the abstract does not provide the value.

Detailed summary content requirements:

- In `一、研究背景与动机`, explain the practical or scientific background, why prior methods are insufficient, and what gap the paper targets. Include concrete context such as deployment constraints, privacy requirements, communication bottlenecks, heterogeneity, model scale, or task setting when relevant.
- In `二、核心问题与挑战`, state the paper's main technical challenge(s) as separate numbered points when there are multiple. Explain why each challenge is non-trivial, not just that it exists.
- In `三、方法与核心设计`, break the proposed method into named components or logical steps. For each component, explain what it does, why it is needed, and how it interacts with the rest of the system or algorithm.
- In `四、实验设置与实验结果`, include datasets, models, baselines, metrics, hardware or system setup, privacy budgets, heterogeneity settings, or communication settings whenever the PDF provides them. Report concrete numerical results only when confirmed from the paper.
- In `五、局限性与未来工作`, include limitations explicitly stated by the authors when available, plus clearly marked inferred limitations when they follow from the method or evaluation scope.
- In `六、总结`, synthesize the paper's main contribution and explain why it matters for the user's research topic. Do not merely repeat the abstract.

Evidence and citation requirements:

- When the PDF is available and page extraction is possible, include page references such as `[Page 1]` or `[Page 3]` for key claims, method descriptions, and experimental results.
- Use page references especially for numeric results, dataset/model names, system settings, and claimed improvements.
- For formulas copied or reconstructed from the paper, include the page reference near the explanation, and ensure the surrounding Markdown still renders cleanly.
- If page numbers cannot be extracted reliably, say so in `总结依据` and cite the source type instead, such as official abstract, arXiv metadata, publisher page, or OpenReview page.
- Do not add page references that were not actually checked.

### 7. Regenerate selected `summary.md` files

Use this workflow when the user asks to regenerate, rewrite, deepen, refresh, or improve `summary.md` for one or more already collected papers.

Paper selection rules:

- Resolve the target paper from the user's input using title, index in `README.md`, folder name, arXiv ID, DOI, or other stable identifier.
- If the request is ambiguous, list the plausible matches and ask the user to choose.
- If the user says to regenerate all summaries, apply this workflow to every paper folder in the output root.
- Prefer reading `papers_manifest.json` first when it exists; cross-check the manifest entry against the filesystem and local PDF.

Regeneration rules:

- Do not redownload PDFs or recreate folders unless the local PDF is missing, invalid, or the user explicitly asks.
- Do not overwrite unrelated files.
- Before replacing an existing `summary.md`, preserve the old version as `summary.previous.md` or another timestamped backup when practical.
- Re-extract or re-inspect the PDF content for the selected paper. Prefer regenerating or reusing MinerU text artifacts from `_metadata/` when available; otherwise use the fallback extraction rules in Step 5.5. Follow all detailed summary, evidence, and citation requirements from Step 6.
- Rewrite the selected paper's `summary.md` completely, rather than making small patch edits to the old summary, unless the user asks for a targeted edit.
- Update `papers_manifest.json` for the regenerated paper, including `summary_status`, `summary_basis`, and any timestamp or notes field already used by the manifest.
- If the root `README.md` includes summary depth, key findings, limitations, or PDF/summary status that changed, update only the affected README rows or notes.

Final reporting for regeneration:

- Report which paper summaries were regenerated.
- Report which local PDFs were used and whether page references were included.
- Report any skipped papers, ambiguity, missing PDFs, or fallback to abstract/metadata-only summaries.

### 8. Write root `README.md`

Create a `README.md` in the output root directory, at the same level as the paper subdirectories.

The README must include:

- A table summarizing the selected papers. Include title, year, venue/source, topic, method/contribution, datasets or evaluation setting when known, key findings, limitations, PDF status, and local folder link.
- Reading priority recommendations in Chinese. Explain which papers to read first and why, considering relevance, foundational value, recency, methodological importance, and ease of reading.
- Thematic grouping in Chinese. Group papers by research theme, method family, application scenario, or evaluation focus. A paper may appear in more than one group if useful.
- A short note about search scope and any important limitations, such as unavailable PDFs or summaries based only on abstracts.
- When directory names contain Markdown-sensitive characters such as square brackets, either escape links carefully or use plain local folder names in code formatting to avoid broken README tables.
- Indicate the summary basis or depth when it varies across papers, such as full-PDF detailed summary, selected-section summary, or abstract/metadata-only summary.

### 9. Final response

Report:

- Output root directory
- Number of candidate papers found
- Number of papers selected by the user
- Number of PDFs downloaded successfully
- Papers whose PDFs could not be downloaded and why
- Search mode used, especially whether no-search-MCP mode was followed
- Any important search constraints or caveats

Keep the final response concise and include absolute paths to the created folders.

## Quality Rules

- Verify source URLs and PDF availability before claiming success.
- For paper discovery, use either official source websites/APIs or `web.search_query` when allowed. Never use other search-class MCP tools or automated search tools. If the user forbids search MCP/tools, use no search MCP/tool at all and say so in the candidate/final response. Verify all papers on official source pages/APIs before presenting, summarizing, or downloading them.
- Prefer stable links: DOI, arXiv ID, publisher page, PubMed Central page, OpenReview page, ACL Anthology page.
- Do not fabricate metadata, results, or PDF availability.
- When source information conflicts, cite the authoritative version and note the discrepancy.
- If the user asks for "latest" or current literature, browse the web and sort by actual publication or preprint dates.
- If the user asks for papers from a specific database or venue, prioritize that source even if other sources are easier.
