"""저장소 문서 예산과 링크 검사."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROOT_DOCS = {"README.md", "AGENTS.md"}
LINK = re.compile(r"\]\(([^)#]+)(?:#[^)]*)?\)")


def markdown_files():
    return sorted(p for p in ROOT.rglob("*.md") if not any(part.startswith(".") for part in p.parts))


def test_only_root_docs_and_adr_remain():
    allowed = {ROOT / name for name in ROOT_DOCS}
    allowed |= set((ROOT / "docs" / "adr").glob("*.md"))
    assert set(markdown_files()) == allowed


def test_context_budget():
    assert (ROOT / "AGENTS.md").stat().st_size <= 700
    assert (ROOT / "README.md").stat().st_size <= 1200
    adr_total = sum(p.stat().st_size for p in (ROOT / "docs" / "adr").glob("*.md"))
    assert adr_total <= 13000


def test_local_markdown_links_resolve():
    missing = []
    for path in markdown_files():
        text = path.read_text(encoding="utf-8")
        for target in LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                missing.append(f"{path.relative_to(ROOT)}: {target}")
    assert missing == []
