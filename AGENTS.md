# AGENTS.md — robotos-workshop

> **macOS continuation (2026-11-16):** read the [current agent handoff](docs/MACOS-AGENT-HANDOFF.md)
> before building or shipping. New work is uncommitted; recover the private source
> transfer/working trees first. Git pull alone is insufficient. Old Mac smoke does
> not certify the new feature; no automatic commit/push/publication is authorized.


Student curriculum + **prebuilt** `code/` packs. Interactive docs **source** is private
(`robotos-workshop-tools/online-docs`). Students use Pages or a shipped `online-docs/` dist.

## Sibling layout

```text
<parent>/
  robotos/                  # PRIVATE SDK
  robotos-workshop-tools/   # PRIVATE — companion + docs SPA source
  robotos-workshop/         # this repo (PUBLIC)
```

## Windows refresh (2026-11-15)

Windows companion rebuilt with `--features peer` and copied into the student
pack locally. Windows simulator Y-up EXE/MSI/NSIS and updated offline docs
are staged too. See `robotos-workshop/packs/SMOKE.md` for actual checks.
No commit/push has been performed; the historical checklist below describes
the refresh requirements. Hardware/Twin checks still require a board.

## Previous handoff (2026-11-09) — Windows x64

macOS companion + Pages are current. **Windows `workshop-host.exe` is stale**
(`code/robotos-v0.3.0-windows-x64/bin/workshop-host.exe` predates mesh Twin APIs).

### Agent: do this on Windows

1. Open sibling tools repo → **`robotos-workshop-tools/AGENTS.md`** and **`WINDOWS-SHIP.md`**.
2. Pull all three siblings (`robotos-workshop`, `robotos-workshop-tools`, `robotos`).
3. Run `robotos-workshop-tools\scripts\ship-host.ps1` → refreshes this pack’s
   `code\robotos-v0.3.0-windows-x64\bin\workshop-host.exe`.
4. Smoke with `scripts\start-host.cmd` + https://drsanti.github.io/robotos-workshop-docs/
   Connect → Mesh **WH / HW / Twin** (see SETUP.md Twin topic map).
5. Commit **only** the new `.exe` (and any docs you intentionally update) in **this** repo; push `main`.

### Do not

- Rebuild or replace macOS binaries from Windows  
- Copy `robotos-workshop-tools` source into this repo or class zips  
- Vendor `robotos-sim` / Ternion source here  
- Rename `robotos-sim-v0.1.0-*` / `robotos-v0.3.0-*` folder names (SETUP paths)  
- Commit `.instructor/`, `.prompt/`, or local agent scratch  

### Mesh modes (student-facing)

| Mode | Who LISTENs `:7447` | Bridge | Use |
|------|---------------------|--------|-----|
| **WH** | robotos-sim | off | Warehouse labs |
| **HW** | serial-bridge | LISTEN | Board labs |
| **Twin** | robotos-sim | CONNECT | Board ↔ sim share topics |

Docs: `SETUP.md`, `packs/CLASS-HANDOUT.md`, `packs/INSTRUCTOR-OPS.md`.

## WH quick smoke (any OS, after sim LISTEN)

```bash
# or: scripts\run.cmd wh-01  on Windows
./scripts/run wh-01
```

## Rules

- English by default; Thai only if the user writes Thai  
- Commit only when asked; push when asked  
- No force-push to `main` unless explicitly requested  

## Generic frame API and runtime integration (2026-11-16)

Source contract: [frame API spec](../robotos/docs/specs/coordinate-frames.md)
and [ADR 0029](../robotos/docs/adr/0029-configurable-coordinate-conventions.md).
Canonical access is `object.frame.directions`, alias `.dirs`; F/B/L/R/U/D
alias the full direction names. `.axes.X/Y/Z` is the local basis; `.convention`
is metadata. No robot.F, robot.axes.F, .dir or implicit world/frame globals.

Implemented in robotos source: local immutable values, explicit node startup
files, immutable/idempotent declarations and read-only UUID queries via
`/{UUID}/_axes` (coordinates/v1 proto). CLI axes list/get reads running nodes;
configure edits a file and requires restarting opted-in apps. Frames default
to none; a node convention does not reinterpret existing payloads. Metadata
is self-reported, not authentication or a physical transform.

Source update 2026-11-16: host quantity bindings, immutable node/topic/schema
contracts, strict authority-filtered subscriptions, graph/inspector hints and
same-origin vector/quaternion/3x3 vector-covariance conversion are implemented.
Simulator --coordinates-file adds separate Y-up profile topics; legacy warehouse
XY/Z-yaw and sensor/body semantics remain compatible. Quaternion conversion is
C_parent R C_child^-1; physical TF and pose/Euler covariance are not implemented.
Browser has local frame/basis math only. Gateway adapters, recording metadata,
live rebuilt-simulator lesson smoke and feature packages remain pending. Earlier
student bundles lack the new API. Reuse the shared core config parser and spec;
never clear a publisher contract when its endpoint closes.


## Documentation audit and rebuild (2026-11-16)

Current HTML/EPUB and coordinate Markdown were refreshed; older binary packs still
lack the new frame APIs. Source chapters 2/3/9/13 and theory notes distinguish
legacy topics, scoped frames, same-origin basis math and pending physical TF/bags.
Run ebook/scripts/smoke.ps1 (Python 3.10+, mdbook, PowerShell), then the separate
EPUB helper under docs/ebook (Pandoc). The HTML pipeline stages linked references
and checks local targets; never hand-edit generated book pages. Six older ZIPs
and dated/test directories remain historical; drops/DOCUMENTATION-STATUS.md lists
them. Current undated Windows/Mac reading copies are refreshed without replacing
native binaries. Online docs and the local Pages checkout are staged, not pushed.
