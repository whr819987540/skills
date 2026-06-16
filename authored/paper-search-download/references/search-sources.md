# Search Sources

Use this reference when choosing official websites, proceedings, repositories, APIs, and the single allowed search MCP for paper discovery.

Use only these discovery paths:

1. Search directly on official scholarly websites, proceedings sites, repositories, publishers, venues, or their official APIs.
2. Use `web.search_query` as the only allowed search MCP.

Do not use any other search-class MCP or automated search tool for paper discovery. Every candidate found through `web.search_query` must be verified on an official paper page, repository page, DOI/publisher page, or official PDF source before presentation or download.

## Preferred Search Order

1. User-specified databases, venues, or repositories.
2. Official repositories and archives: arXiv, PubMed Central, ACL Anthology, OpenReview, SSRN, HAL, institutional repositories.
3. Official proceedings and venue sites: PMLR, USENIX, NeurIPS, ICML, ICLR, CVF, AAAI, IJCAI, ACM conference pages, IEEE conference pages.
4. Official publisher or journal pages: ACM Digital Library, IEEE Xplore, Springer, Elsevier, Nature, Science, Wiley, Oxford Academic, Cambridge Core.
5. Official metadata APIs or records from the source itself: arXiv API, OpenReview API, PubMed/PMC APIs, Crossref DOI records, DBLP venue pages.
6. `web.search_query`, used only to discover leads that are then verified against official sources.
7. Author lab pages or university pages when they host an official PDF.

Avoid treating broad search results as authoritative metadata. Use `web.search_query` results only to locate candidate papers, then rely on official pages/APIs for title, authors, year, venue, abstract, and PDF availability.

## PDF Discovery Order

1. Direct PDF link from the official paper page.
2. arXiv PDF or accepted manuscript page.
3. PubMed Central full-text PDF.
4. Conference proceedings PDF.
5. Institutional or author-hosted PDF.
6. Metadata-only record with no PDF, marked as unavailable.

## Metadata Fields To Capture

- Title
- Authors
- Year
- Venue, journal, conference, repository, or publisher
- DOI, arXiv ID, PubMed ID, OpenReview URL, or other stable identifier
- Abstract
- PDF URL
- Landing page URL
- Source searched and query/filter used there; if discovered via `web.search_query`, record the official page used for verification

## Failure Handling

If a PDF is unavailable, blocked, corrupted, or paywalled:

- Do not bypass access controls.
- Still create the paper folder and `summary.md`.
- Set `PDF 状态` to a precise explanation, such as `未下载：出版社页面需要订阅权限` or `未下载：仅找到摘要页面，未找到合法 PDF`.
- Base the summary on available metadata and explicitly write `本文总结基于摘要和元数据，未能获取全文 PDF。`
