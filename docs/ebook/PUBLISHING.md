# Publishing the student ebook

Source of truth: `docs/ebook/chapters/ch*.md` + lab sheets under `labs/`;
coordinate appendices come from `docs/coordinate-frames.md`,
`docs/coordinate-frame-lab.md` and `docs/specs/coordinate-frames.md`.  
Style: [`STYLE.md`](STYLE.md). Status table: [`README.md`](README.md).

## Suggested reading order (TOC)

| Ch | File | Title |
|----|------|-------|
| 0 | `chapters/ch00-setup-your-machine.md` | Setup your machine |
| 1 | `chapters/ch01-graph-nodes-topics.md` | Graph, nodes, topics |
| 2 | `chapters/ch02-twist-control.md` | Twist & control ownership |
| 3 | `chapters/ch03-odometry-scan.md` | Odometry & scan |
| 4 | `chapters/ch04-board-on-graph.md` | Board on the graph |
| 5 | `chapters/ch05-feedback-control.md` | Feedback vs open loop |
| 6 | `chapters/ch06-services.md` | Services |
| 7 | `chapters/ch07-actions.md` | Actions |
| 8 | `chapters/ch08-wall-follow-fsm.md` | Wall follow & FSM |
| 9 | `chapters/ch09-bags-evidence.md` | Bags & evidence |
| 10 | `chapters/ch10-params-lifecycle.md` | Parameters & lifecycle |
| 11 | `chapters/ch11-digital-twin.md` | Digital twin |
| 12 | `chapters/ch12-observe-qos.md` | Observe, debug & QoS |
| 13 | `chapters/ch13-tf-frames.md` | Frames & TF |

Lab sheets are companion “practice” PDFs/pages — link from each chapter §Hands-on; do not duplicate full CLI in the print book unless desired.

## Pandoc → EPUB

From `robotos-workshop/`:

```bash
# Helper (PowerShell) — tries Mermaid filter if installed:
./docs/ebook/build-epub.ps1

# Chapters-only fallback: omits the portable coordinate appendices/link repair.
# Prefer the helper above for the student EPUB. Raw pandoc (Mermaid may appear as code):
pandoc docs/ebook/chapters/ch*.md \
  -o drops/robotos-workshop-ebook.epub \
  --metadata title="robotos Workshop" \
  --metadata author="Robotos Workshop" \
  --toc --toc-depth=2
```

### Mermaid in EPUB / PDF

Chapters use fenced ` ```mermaid ` diagrams. Pandoc does **not** render them by default.

| Approach | When to use |
|----------|-------------|
| **A. `mermaid-filter`** (recommended for EPUB) | Node + `npm i -g mermaid-filter` (needs Chromium/Puppeteer deps). Then: `pandoc … -F mermaid-filter -o out.epub` |
| **B. Pre-render** | CI: turn each diagram into SVG, replace fences before pandoc (heavier; best quality) |
| **C. Skip diagrams in print** | Ship EPUB with ASCII board sketches only; leave Mermaid for GitHub / course site |

`build-epub.ps1` uses **A** when `mermaid-filter` is on `PATH`, otherwise **C-ish** (plain pandoc — Mermaid stays as code blocks; still readable TOC).

Install filter (maintainer machine):

```bash
npm install -g @mermaid-js/mermaid-cli   # optional peer tooling
npm install -g mermaid-filter
# verify:
mermaid-filter --help
```

If filter install is painful on a locked lab image, prefer course site (GFM Mermaid) + ASCII in theory cards for print.

## Pandoc → PDF (example)

```bash
pandoc docs/ebook/chapters/ch*.md -o drops/robotos-workshop-ebook.pdf --toc
# With Mermaid: add -F mermaid-filter when available
```

Requires a LaTeX engine or `weasyprint`/`wkhtmltopdf` depending on pandoc args.

## QA before publish

1. Persona re-review (Maya / Kenji / Aisha) on Ch.0 + SETUP + WH-01 / HW-01 after `labs.common` changes.  
2. Fix blockers in `docs/ebook/reviews/`.  
3. Rebuild student zip via `packs/assemble.ps1` so NOTES/lab paths match.  


## Coordinate documentation audit (2026-11-16)

Both HTML and EPUB builds now include the shared coordinate guide, optional lab
and full API specification. The HTML staging script rewrites chapter/lab links to
these local reference pages. The EPUB helper assigns explicit chapter/reference
anchors, includes all three appendices, and sends companion lab/code links to the
public source repository. Editing a Markdown chapter alone does not update either
format; rebuild both and check archive links/content. New API examples remain
clearly separated from the older installed student-pack capabilities.


HTML builds also stage linked setup/theory/starter pages (19 supporting pages in
the audit), replace checklist links with their included appendices and account
for mdbook's README-to-index naming. Python 3.10+ is required for this link pass.
The final HTML check found zero missing local link targets, down from 151. A
pre-build Mermaid check inspects source only; the post-build check inspects the
new output, so a stale old book cannot block its own repair.


## Continuing this work on a Mac

Before regenerating/releasing the new feature on macOS, read the maintainer
[Mac agent handoff](../MACOS-AGENT-HANDOFF.md). The source work is uncommitted:
recover the private transfer manifest first; git pull alone is insufficient.
Use native Apple Silicon SDK/simulator builds, re-sign copied dylibs, and record
new live profile/legacy lesson smoke. Existing ebook builds are not proof that
an installed Mac binary supports the new APIs. No auto-publish is authorized.
