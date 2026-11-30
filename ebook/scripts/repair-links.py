"""Stage linked reading pages and repair offline book links after stage-content.ps1."""
import json
import os
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "ebook/src"
SUMMARY = SRC / "SUMMARY.md"
LINK = re.compile(r"(?<!!)" + r"(\[[^\]\r\n]+\])\(([^\s)]+)\)")


def relative(target, origin):
    return Path(os.path.relpath(target, origin.parent)).as_posix()


def main():
    mapped = {}
    origins = {}
    queue = []
    for staged in SRC.rglob("*.md"):
        if staged.name == "SUMMARY.md":
            continue
        rel = staged.relative_to(SRC).as_posix()
        source = staged
        if rel.startswith("chapters/"):
            source = ROOT / "docs/ebook" / rel
        elif rel.startswith("reference/repository/"):
            source = ROOT / rel.removeprefix("reference/repository/")
        elif rel.startswith("reference/"):
            source = ROOT / "docs" / rel.removeprefix("reference/")
        elif rel.startswith("generated/"):
            text = staged.read_text(encoding="utf-8-sig")
            match = re.search(r"<code>(labs/[^<]+README\.md)</code>", text)
            if match:
                source = ROOT / match[1]
            if rel == "generated/labs-index.md":
                source = ROOT / "labs/README.md"
        origins[staged.resolve()] = source.resolve()
        mapped[source.resolve()] = staged.resolve()
        queue.append(staged.resolve())
    # Curated front matter previously linked a nonexistent hardware hub.
    aliases = {"tracks/hw.md": SRC / "generated/hw/index.md"}
    additions, unresolved, external = [], [], []
    index = {}
    for folder in [ROOT / "docs", ROOT / "labs", ROOT / "fw"]:
        for file in folder.rglob("*.md"):
            if any(part in {".prompt", "reviews", ".instructor"} for part in file.parts):
                continue
            index.setdefault(file.name, []).append(file.resolve())
    for name in ["SETUP.md", "README.md"]:
        index.setdefault(name, []).append((ROOT / name).resolve())
    count = 0
    for staged in queue:
        source = origins[staged]
        body = staged.read_text(encoding="utf-8-sig")
        def fix(match):
            nonlocal count
            href = match[2]
            url = urlsplit(href)
            if url.scheme or url.netloc or not url.path:
                return match[0]
            path = unquote(url.path)
            if Path(path).name == "CHECKLIST.md" and "## Checklist" in body:
                count += 1
                return match[1] + "(#checklist)"
            if path in aliases:
                return match[1] + "(" + relative(aliases[path], staged) + ")"
            direct = (staged.parent / path).resolve()
            if direct.is_relative_to(SRC) and direct.exists():
                return match[0]
            stripped = re.sub(r"^(?:\.\./)+", "", path)
            candidates = [(source.parent / path).resolve(), (ROOT / stripped).resolve(),
                          (ROOT / "docs" / stripped).resolve(), (ROOT / "labs" / stripped).resolve()]
            unique = index.get(Path(path).name, [])
            if len(unique) == 1:
                candidates += unique
            actual = next((p for p in candidates if p.exists() and p.is_relative_to(ROOT)), None)
            if actual is None:
                unresolved.append({"page":str(staged.relative_to(SRC)), "href":href})
                return match[0]
            rel = actual.relative_to(ROOT)
            if any(p in {".instructor", ".prompt", ".git", "reviews"} for p in rel.parts) or (
                rel.parts[:2] == ("docs", "ebook") and actual.name in {"BACKLOG.md", "STYLE.md", "PUBLISHING.md", "personas.md"}
            ):
                return match[1][1:-1]
            if actual.suffix.lower() == ".md" and (rel.parts[0] in {"docs", "labs", "fw"} or len(rel.parts)==1):
                target = mapped.get(actual)
                if target is None:
                    target = (SRC / "reference/repository" / rel).resolve()
                    if target.name == "README.md":
                        target = target.with_name("index.md")
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(actual.read_text(encoding="utf-8-sig"), encoding="utf-8")
                    mapped[actual] = target
                    origins[target] = actual
                    queue.append(target)
                    title = next((v[2:].strip() for v in target.read_text(encoding="utf-8").splitlines() if v.startswith("# ")), actual.stem)
                    additions.append(f"- [{title}]({target.relative_to(SRC).as_posix()})")
                suffix = "#" + url.fragment if url.fragment else ""
                count += 1
                return match[1] + "(" + relative(target, staged) + suffix + ")"
            kind = "tree" if actual.is_dir() else "blob"
            external.append(rel.as_posix())
            return match[1] + "(https://github.com/drsanti/robotos-workshop/" + kind + "/main/" + rel.as_posix() + ")"
        revised = LINK.sub(fix, body)
        revised = re.sub(r"```mermaid\s*\n.*?```", lambda m: m[0].replace("–", "-").replace("—", "-").replace("→", "->").replace("←", "<-"), revised, flags=re.S)
        if revised != body:
            staged.write_text(revised, encoding="utf-8")
    if additions:
        with SUMMARY.open("a", encoding="utf-8") as out:
            out.write("\n# Further reading\n" + "\n".join(additions) + "\n")
    report = {"repaired":count, "supporting_pages":len(additions), "unresolved":unresolved,
              "external_companions": sorted(set(external))}
    (SRC / "generated/link-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


def check_html():
    from html.parser import HTMLParser
    from urllib.parse import urlsplit
    class Links(HTMLParser):
        def __init__(self):
            super().__init__()
            self.refs = []
        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if tag == "a" and attrs.get("href"):
                self.refs.append(attrs["href"])
    book = ROOT / "ebook/book"
    missing = []
    for page in book.rglob("*.html"):
        links = Links()
        links.feed(page.read_text(encoding="utf-8"))
        for href in links.refs:
            url = urlsplit(href)
            if not url.scheme and not url.netloc and url.path and not (page.parent / unquote(url.path)).resolve().exists():
                missing.append((str(page.relative_to(book)), href))
    print(json.dumps({"missing_local_links": missing}, indent=2))
    if missing:
        raise SystemExit(1)


if __name__ == "__main__":
    import sys
    check_html() if "--check-html" in sys.argv else main()
