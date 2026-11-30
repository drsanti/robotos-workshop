# Workshop ebook

Open the built book offline:

**[book/index.html](book/index.html)**

(Double-click it, or open that file in a browser.)

Chapters and lab sheets are also available as Markdown under
[`docs/ebook/chapters/`](../docs/ebook/chapters/) and [`labs/`](../labs/).
For day-1 setup, start with [Chapter 0](../docs/ebook/chapters/ch00-setup-your-machine.md)
or the interactive guide linked from the workshop [`README.md`](../README.md).


Maintainer build: run `ebook/scripts/smoke.ps1` (requires mdbook, Python 3.10+ and
PowerShell). It stages source content, repairs linked reference pages, normalizes
Mermaid diagram punctuation, builds HTML and rejects missing local link targets.
The EPUB is a separate export: `docs/ebook/build-epub.ps1` (requires Pandoc).
Neither build publishes a website or updates native simulator/SDK binaries.
