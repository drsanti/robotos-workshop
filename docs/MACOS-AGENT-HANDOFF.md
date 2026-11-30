# macOS continuation for AI coding agents

Updated 2026-11-16. Maintainer guidance, not student setup instructions.

First read the [cross-repository handoff](../../robotos/docs/MACOS-COORDINATE-HANDOFF.md)
and this repo's AGENTS.md. The new feature and documentation work are uncommitted:
recover the PRIVATE source bundle/working trees before building. Git pull alone
will miss the changes. The manifest records exact bases, included hashes and
rebuildable outputs excluded from transfer. Preserve existing Mac WIP; use codex/
branches and native Apple Silicon builds. Do not copy Windows binaries/venvs/cache.

Scope here: verify new Mac SDK/simulator/companion artifacts, keep legacy lessons
compatible, regenerate HTML/EPUB and stage public reading copies. Source Markdown
is authoritative; do not hand-edit generated books. Existing reading copies are
current locally, but historical ZIPs and native feature packages are not refreshed.
Run ebook/scripts/smoke.ps1 and docs/ebook/build-epub.ps1 through pwsh on Mac with
an activated Python environment, mdbook and Pandoc available. Update packs/SMOKE.md
with actual Mac results and hashes before replacing the old class pack. Never
include private tools/sim/Ternion sources in this public repo. Publication and
commits remain subject to the user's explicit authorization.
