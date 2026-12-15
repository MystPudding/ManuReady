<div align="center">

<img src="docs/images/logo.svg" alt="ManuReady Logo" width="84" height="84" />

# ManuReady

**Manuscript Pre-submission Checker**

> Less formatting. More science.
>
> Science is hard enough. Formatting shouldn't be.

English | [简体中文](README.zh-CN.md)

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-2563EB?style=flat-square)](LICENSE)
[![Python 3.11 | 3.12](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat-square&logo=python&logoColor=white)](#installation--quick-start)
[![Local by default](https://img.shields.io/badge/Processing-Local%20by%20default-188867?style=flat-square)](#privacy--local-data-handling)

[![Support on Patreon](https://img.shields.io/badge/Patreon-Support%20My%20Work-FF424D?style=for-the-badge&logo=patreon&logoColor=white)](https://www.patreon.com/cw/PuddingMyst)
[![Support on Afdian](https://img.shields.io/badge/Afdian-Support%20My%20Work-946CE6?style=for-the-badge)](https://ifdian.net/a/MystPudding)

<br />

<img src="docs/images/cover.png" alt="ManuReady Overview Banner" width="860" />

</div>

---

## What’s new in v0.2.0

Build the Windows executable from source using the steps below. See [advanced features and privacy](docs/0.2.0-进阶功能.md) for DOI queries, official guideline updates, review copies, reporting checklists and local snapshots. This build includes initial and revision presets, reviewable guideline limits, file and declaration checks, optional anonymization alerts and a report overview. See the [illustrated guide in Chinese](docs/0.2.0-使用说明.md).

## Overview

**ManuReady** is an open-source, local-first manuscript pre-submission checker built for medical research teams by **PuddingMyst**. It shares a single Python checking engine across the command line (CLI), a local web workspace, and a native Windows desktop host (`pywebview` + Microsoft Edge WebView2).

- **Zero accounts, zero API keys, zero external AI models.**
- **Local by default.** Offline checks and PDF, HTML and JSON exports work without an internet connection.
- Works with unstructured manuscript folders — no proprietary template required.

> Note: The web and desktop UI labels are currently in Simplified Chinese, while the checking engine, journal rules, and CLI support both English and Chinese manuscripts.

## Problems ManuReady Solves

Before submitting or resubmitting a medical manuscript, research teams often spend hours manually cross-checking scattered files under tight deadlines. ManuReady helps catch common mechanical issues early:

- **Cross-file statistical mismatches** (e.g., `N = 120` in the main manuscript vs. `119` in `Table S1.xlsx`, or conflicting `P`, `HR`, `OR`, `RR`, mean, `SD`, and `95% CI` values).
- **Broken numbering and missing citations** across main text, figures, tables, and supplementary sheets (`Figure 1`, `Fig. S1`, `Table S1`, `eTable 1`, `图1`, `补充表1`).
- **Reference and LaTeX dependency issues** such as missing/uncited references, duplicate DOIs, missing `\input`/`\includegraphics` files, duplicate `\label`s, or include cycles.
- **Spreadsheet quality and privacy risks** such as empty headers, blank cells, duplicate IDs/rows, unevaluated formulas, and columns or values resembling personal identifiers.
- **Journal-specific formatting constraints** across word limits, abstract structure, keyword counts, display-item caps, required declarations, and revision deltas.

## Core Implemented Features

| Area | Implemented Capabilities |
|---|---|
| **Figure & Table Numbering** | Detects main and supplementary figures/tables (`Figure 1`, `Fig. S1`, `Table S1`, `Supplementary Table 1`, `eTable 1`, Chinese numbering); flags gaps, duplicate captions, worksheet/filename mismatches, uncited items, same-paragraph repeats, and out-of-order first citations. |
| **Cross-File Metric Consistency** | Compares extracted numeric values across all files in a submission (`N`, sample size, cases, `P`, `HR`, `OR`, `RR`, mean, `SD`, `95% CI`), reporting up to four differing values and first locations per file. |
| **References & Static LaTeX** | Checks bracketed numeric citations/ranges, numbered reference lists, `\cite`, `\bibitem`, and `.bib` files for missing, uncited, duplicate keys, or duplicate DOIs; statically traces `\input`, `\include`, `\includegraphics`, `\bibliography`, `\addbibresource`, `\includepdf`, `\label`, `\ref`, and include cycles without invoking TeX. |
| **Excel Inspection & Privacy Hints** | Inspects `.xlsx`, `.xlsm`, and `.xls` sheets for missing/duplicate headers, blank cells, duplicate rows or unique-key columns, unevaluated formulas, and potential personally identifiable columns/values (names, phone numbers, emails, ID numbers, MRNs). |
| **Journal Policy Library** | Includes **256 built-in article-type profiles across 128 journals** (**121 journal-specific profiles across 83 journals** + **135 publisher-level profiles across 45 Frontiers journals**) and general policy guidance for **8 publishers** (Springer Nature, Wiley, Taylor & Francis, Elsevier, Sage, MDPI, IEEE, Frontiers). Supports side-by-side comparison of 2–3 items, per-run custom limits, and custom JSON rule overlays. |
| **Revision Comparison** | Compares current and previous submissions (`--previous`) to summarize added, deleted, and modified files and changed text blocks. |
| **Six Local Toolbox Utilities** | Word/character counter with optional limit, figure DPI estimator by print width (mm), English cover letter draft helper, local DOI extractor & deduplicator, 10-item submission checklist, and reviewer response organizer (with copy & TXT export). |
| **Offline Reports & Themes** | Exports self-contained HTML reports (searchable/filterable in-app by severity, journal format, and keyword) and structured JSON reports with SHA-256 file hashes; supports Light, Dark, and System appearance modes. |

## Supported File Formats

| Category | Extensions | Extraction Scope & Known Limitations |
|---|---|---|
| **Main Manuscripts** | `.docx`, `.pdf`, `.tex`, `.txt`, `.md` | `.docx`: body paragraphs and top-level tables (legacy `.doc` must be saved as `.docx`; tracked changes/drawings trigger a manual review hint). `.pdf`: embedded text page-by-page without OCR (blank/scanned pages trigger manual review). `.tex`/`.txt`/`.md`: UTF-8 text; `%` comments stripped in TeX. |
| **Spreadsheets** | `.xlsx`, `.xlsm`, `.xls` | First row treated as column headers; blank rows skipped. Formulas are not evaluated and macros are never executed; legacy `.xls` may only expose cached values. |
| **References & TeX Support** | `.bib`, `.bbl`, `.sty`, `.cls` | Parsed statically as UTF-8 text for reference keys, DOIs, and dependency checks. |
| **Images** | `.png`, `.jpg`, `.jpeg`, `.tiff`, `.tif`, `.eps`, `.svg` | Inventoried for file manifest and LaTeX dependency matching; image content is not OCR'd. The built-in DPI estimator supports PNG, JPEG, and WebP. |
| **Custom Rules** | `.json` | Declarative JSON schema only (`examples/journal.json`); no executable scripts. |

- **Size safeguards**: Web and desktop uploads enforce a combined 70 MiB cap across current and previous submissions (use the CLI for larger packages). ZIP-based Office files (`.docx`, `.xlsx`, `.xlsm`) enforce a 200 MB uncompressed expansion limit.

## Product Screenshots & Sample Reports

All screenshots below use the repository's synthetic example fixtures (`examples/`). No real manuscripts or patient data were used.

<table>
  <tr>
    <td width="50%">
      <img src="docs/images/home.png" alt="Submission Check Workspace" />
      <p align="center"><sub><b>Submission Workspace</b> — drag-and-drop import, version diff, and journal strategy selector</sub></p>
    </td>
    <td width="50%">
      <img src="docs/images/policy.png" alt="Journal Policy Preview" />
      <p align="center"><sub><b>Journal Policy Preview</b> — built-in author guideline checks overlaid on base rules</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/images/report.png" alt="Offline Inspection Report" />
      <p align="center"><sub><b>Inspection Report</b> — grouped by Error, Notice, and Manual Review with live filtering & HTML/JSON export</sub></p>
    </td>
    <td width="50%">
      <img src="docs/images/tools.png" alt="Local Submission Toolbox" />
      <p align="center"><sub><b>Submission Toolbox</b> — anonymized copies and six offline utilities for pre-submission preparation</sub></p>
    </td>
  </tr>
</table>

- Sample reports generated from synthetic data: [General Submission Report (HTML)](examples/report/report.html) · [JSON Output](examples/report/report.json) · [Nature Medicine Profile Report (HTML)](examples/nature/report.html)

## Installation & Quick Start

### 1. Run from Source (Web UI & CLI)

Python **3.11** or **3.12** is recommended (verified on Python 3.12).

```bash
git clone https://github.com/MystPudding/ManuReady.git
cd ManuReady

python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
python -m manuready web
```

Open <http://127.0.0.1:8765/> in your local browser and click **"试用示例稿件"** (Try Sample Manuscript) to run the built-in synthetic check. Press `Ctrl+C` to stop the server, or pass `--port 8766` if port `8765` is busy.

**Air-gapped / offline installation**: Download wheels on a connected machine with the same OS and Python version, transfer `wheels/`, and install offline:

```bash
python -m pip download -r requirements.txt -d wheels
python -m pip install --no-index --find-links wheels -r requirements.txt
```

### 2. Build Windows Desktop App from Source (Optional)

Requires Windows 10/11 x64, Microsoft Edge WebView2 Runtime, and Python 3.12:

```powershell
python -m pip install -r requirements-desktop.txt
python -m unittest -v
python scripts/build_desktop.py
$test = Start-Process .\dist\ManuReady.exe -ArgumentList '--self-test' -WindowStyle Hidden -PassThru -Wait
$test.ExitCode
```

An exit code of `0` confirms the packaged executable passed its embedded window, journal catalog, progress completion, and report export self-test. Startup or self-test logs are written locally under `%LOCALAPPDATA%\ManuReady\0.2.0\`. Built binaries are unsigned and intended for local use; verify redistribution terms of bundled dependencies before redistributing standalone executables.

## Usage Examples

### Inspect Built-in Journal Policies

```bash
# List all 256 built-in journal/article-type profiles
python -m manuready journals

# Inspect criteria and official guideline sources for a specific profile
python -m manuready journals nm-article

# Search built-in journals by name, ISSN, or keyword
python -m manuready journals --search Nature
```

### Run Pre-submission Checks from the CLI

```bash
# Full synthetic example with revision comparison and custom JSON rules
python -m manuready check examples/current --main main.tex --previous examples/previous --rules examples/journal.json --out reports/demo

# Check with a built-in journal profile (Nature Medicine Article)
python -m manuready check examples/current --main main.tex --profile nm-article --out reports/nature

# Check with directory/publisher baseline by ISSN (Nature Medicine: 1078-8956)
python -m manuready check examples/current --main main.tex --issn 1078-8956 --out reports/directory

# Check individual Word, PDF, or Excel files
python -m manuready check examples/current/supplement/appendix.docx "examples/current/supplement/Table S1.xlsx" --main appendix.docx --out reports/word
python -m manuready check examples/current/supplement/summary.pdf --out reports/pdf
python -m manuready check "examples/current/supplement/Table S1.xlsx" --out reports/sheet
```

- **Exit codes**: Returns `0` when reports are generated cleanly; pass `--strict` to return `1` if any finding is emitted; invalid arguments return `2`.
- **Outputs**: Writes `report.html` and `report.json` into `--out` (default `reports/`). Keep `--out` separate from input directories.

### Custom Journal Rules (`examples/journal.json`)

Copy and customize [examples/journal.json](examples/journal.json). Only overridden keys are needed; unknown keys or invalid types raise an error.

| Key | Default & Meaning |
|---|---|
| `name` | `"通用医学期刊"` — display name shown in reports |
| `required_files` | `[]` — case-sensitive Python `fnmatch` patterns required in the submission |
| `required_sections` | `[]` — case-insensitive substrings expected in the main text or included sources |
| `required_fields` | `[]` — case-sensitive column names required in every Excel worksheet |
| `unique_fields` | `["ID", "id", "编号"]` — columns checked for non-empty uniqueness (replaces default list) |
| `private_fields` | `[]` — additional case-insensitive column names flagged as potentially sensitive |
| `max_references` | `0` — maximum distinct reference keys (`0` disables) |
| `max_file_mb` | `0` — maximum single-file size in MiB (`0` disables) |

### Running Tests

```bash
# Core unit & journal policy tests (51 tests)
python -m unittest -v

# Optional: end-to-end local web UI smoke test (requires Playwright + Chromium)
python -m pip install playwright
python -m playwright install chromium
python -m tests.browser_smoke
```

## Tech Stack & Project Architecture

- **Backend & Engine**: Python 3.11+ standard library (`http.server`, `argparse`, `difflib`, `zipfile`, `unittest`) + `python-docx`, `pypdf`, `openpyxl`, `xlrd`.
- **Frontend**: Vanilla HTML, CSS, and JavaScript served from local files with zero CDN or third-party runtime assets.
- **Desktop Host (Optional)**: `pywebview` (Microsoft Edge WebView2 on Windows), `Pillow`, and `PyInstaller`.

```text
ManuReady/
├── manuready/
│   ├── __main__.py       # CLI entry point (journals, web, check)
│   ├── core.py           # Check orchestration, manifest, rules, revision diffing
│   ├── readers.py        # Static extractors for DOCX, PDF, TeX, Excel, BibTeX
│   ├── checks.py         # Numbering, cross-file metrics, references, LaTeX checks
│   ├── journals.py       # 256 built-in profiles across 128 journals
│   ├── directory.py      # Journal catalog & 8 publisher general policies
│   ├── formatting.py     # Manuscript structure & word/item/section estimation
│   ├── report.py         # Self-contained offline HTML report renderer
│   ├── web.py            # Localhost-only HTTP server with CSRF token & CSP
│   └── index.html / style.css / app.js / ui.js / tools.js
├── desktop.py            # Native Windows WebView2 host & --self-test harness
├── scripts/
│   ├── build_desktop.py  # PyInstaller packaging script
│   └── make_directory.py # Optional local rebuild tool for external ranking snapshots
├── examples/             # Synthetic fixtures, custom rules, sample reports
├── tests/                # Unit tests (test_manuready.py, test_journals.py) & browser_smoke.py
├── docs/                 # Brand assets, screenshots, release notes draft
├── JOURNALS.md           # Journal rule sources, scopes, and review dates
└── requirements*.txt     # Core and optional desktop dependencies
```

## Privacy & Local Data Handling

- **Loopback-only binding**: The web server binds strictly to `127.0.0.1`, validates the `Host` header, requires a per-session random `X-ManuReady` token on `POST` requests, and sets a strict `Content-Security-Policy` (`default-src 'none'`).
- **Optional network access.** The user may request a supported public guideline or send selected DOI strings to Crossref. Saved reports and guide versions are stored in an unencrypted per-user SQLite database on this device.
- **Safe static inspection**: ManuReady never compiles TeX, evaluates Excel formulas, or runs macros, and never modifies input files.
- **Keep reports confidential**: Exported HTML/JSON reports and terminal logs can contain file names, table headers, numerical excerpts, and revision snippets. Store and share them at the same confidentiality level as your manuscript.
- **No malware sandboxing**: Document parsers run with current user privileges. Use an institution-approved device and only inspect trusted files. See [SECURITY.md](SECURITY.md) for full details.

## Roadmap

The items below are planned future directions and are **not yet implemented**:

- English localization toggle for the web and desktop user interface.
- Expanded catalog of verified, source-cited journal guidelines across additional biomedical specialties.
- Enhanced support for author-year citations, superscript numeric styles, and multi-file Word workflows.
- Cross-platform desktop packaging research (macOS / Linux) and automated CI test workflows.

## Contributing

Contributions are welcome — especially journal policy corrections with official source URLs, regression tests using synthetic data, accessibility improvements, and documentation updates.

- Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.
- Follow our [Code of Conduct](CODE_OF_CONDUCT.md) and [Security Policy](SECURITY.md).
- Use the [Bug Report](.github/ISSUE_TEMPLATE/bug_report.yml) or [Feature Request / Journal Policy](.github/ISSUE_TEMPLATE/feature_request.yml) templates, and **never attach real unpublished manuscripts or patient data**.

## Support My Work

**Fuel curiosity. Support creativity. Build something better.**

ManuReady is an independent project born from a simple belief: technology should make complicated things a little easier.

I create useful tools, open-source software, AI workflows, and creative experiments driven by curiosity and real-world problems.

If ManuReady has saved you time or made your research workflow a little easier, consider supporting my work.

Your support helps me maintain existing projects, explore new ideas, and turn more of them into reality.

- Patreon: https://www.patreon.com/cw/PuddingMyst
- Afdian: https://ifdian.net/a/MystPudding

Supporting my work is entirely optional. No sponsorship is required to use ManuReady's open-source features.

Thank you for supporting independent development!

## License

ManuReady is licensed under the **Apache License 2.0**. See [LICENSE](LICENSE) and [NOTICE](NOTICE) for details.

- Core runtime dependencies use permissive open-source licenses compatible with Apache-2.0 (`python-docx`: MIT, `pypdf`: BSD-3-Clause, `openpyxl`: MIT, `xlrd`: BSD). Optional desktop build dependencies use `pywebview` (BSD-3-Clause), `Pillow` (MIT-CMU), and `PyInstaller` (GPLv2-or-later with bootloader exception).
- Third-party journal ranking snapshots (`manuready/scie.json.gz`) are intentionally excluded from this public repository because redistribution rights are unverified. See [JOURNALS.md](JOURNALS.md) for details.

## Academic Use & Limitations Disclaimer

- ManuReady is an **auxiliary pre-submission checking tool** designed to reduce clerical oversight.
- Automated checks rely on text extraction and deterministic heuristics; **zero findings do not guarantee manuscript compliance or correctness**.
- Complex layouts, figures containing embedded text, scanned PDFs, footnotes, Word tracked changes, statistical recalculations, unit conversions, and subgroup alignment still require **manual author, statistical, and ethics review**.
- Excel privacy hints do not automatically anonymize files and cannot guarantee full de-identification compliance.
- Built-in journal policies are local snapshots of public guidelines (with verification dates recorded in [JOURNALS.md](JOURNALS.md)). ManuReady is not affiliated with or endorsed by any publisher or journal; always verify the latest official instructions for authors before submission.
