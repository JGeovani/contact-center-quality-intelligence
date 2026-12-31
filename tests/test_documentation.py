"""Verifica referências locais sem consultar serviços externos."""
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN = MarkdownIt().enable("table")


def anchors(path):
    tokens = MARKDOWN.parse(path.read_text(encoding="utf-8"))
    result = set()
    for i, token in enumerate(tokens):
        if token.type != "heading_open":
            continue
        title = "".join(t.content for t in tokens[i+1].children if t.type in ("text", "code_inline"))
        slug = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
        key = slug
        index = 0
        while key in result:
            index += 1
            key = f"{slug}-{index}"
        result.add(key)
    return result


def broken_links(source, root):
    for token in MARKDOWN.parse(source.read_text(encoding="utf-8")):
        for child in token.children or []:
            ref = child.attrGet("href") or child.attrGet("src")
            if not ref:
                continue
            url = urlsplit(ref)
            if url.scheme or url.netloc:
                continue
            path = unquote(url.path)
            target = (source.parent / path).resolve() if path else source
            if not target.is_relative_to(root) or not target.exists():
                yield ref
            elif url.fragment and target.is_file() and target.suffix == ".md":
                if unquote(url.fragment) not in anchors(target):
                    yield ref


def test_project_documentation():
    pages = [ROOT / "README.md", ROOT / "powerbi/README.md", *sorted((ROOT / "docs").rglob("*.md"))]
    failures = [f"{page.relative_to(ROOT)} → {ref}" for page in pages for ref in broken_links(page, ROOT)]
    assert not failures, "\n".join(failures)


def test_checker_detects_failures(tmp_path):
    page = tmp_path / "demo.md"
    page.write_text("# Visão geral\n[ok](#vis%C3%A3o-geral) [erro](#outra) "
                    "![figura](ausente.png) [arquivo](guia.md) [externo](https://example.org) "
                    "`[código](exemplo.md)`", encoding="utf-8")
    assert list(broken_links(page, tmp_path)) == ["#outra", "ausente.png", "guia.md"]
