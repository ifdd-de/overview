"""Regression test of README_1st_en.md and README_1st_de.md.

Every shell block of the two pages carries a marker in the line before it:

    <!-- test: run -->           runs from level 2 on (network, no Docker)
    <!-- test: full -->          runs on level 3 only (Docker and sudo)
    <!-- test: skip, <reason> --> never runs

A line of its own, not before a block, marks where the screenshots are taken:

    <!-- test: screenshots -->   level 3 with IFDD_README_SCREENSHOTS set:
                                 tests/screenshots.py writes the pictures of
                                 docs/screenshots/ into that directory

The level comes from IFDD_README_LEVEL:

1 (default)  no network: both pages have the same blocks, every block is
             marked, bash -n accepts it, relative links and anchors exist.
2            also runs the blocks marked "run" in a fresh home directory and
             checks the links into repositories of ifdd-de.
3            also runs the blocks marked "full". This builds and starts an
             installation and changes /etc/hosts and the trust store of the
             machine: only on a throwaway machine such as a CI runner.

IFDD_README_GIT_BASE replaces https://github.com/ifdd-de/ for git (insteadOf
in the fresh home directory), for a test against local copies before a
release is tagged, for instance file:///tmp/src/.
"""

from __future__ import annotations

import os
import re
import shlex
import subprocess
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGES = (ROOT / "README_1st_en.md", ROOT / "README_1st_de.md")
LEVEL = int(os.environ.get("IFDD_README_LEVEL", "1"))
GITHUB = "https://github.com/ifdd-de/"
GIT_BASE = os.environ.get("IFDD_README_GIT_BASE", "")
SHOTS = os.environ.get("IFDD_README_SCREENSHOTS", "")
SCREENSHOTS = ROOT / "tests" / "screenshots.py"

SHELLS = {"bash", "sh"}
MARKER = re.compile(r"^<!-- test: (run|full|skip, \S.*) -->$")
SHOT_MARKER = "<!-- test: screenshots -->"
FENCE = re.compile(r"^```(\S*)\s*$")
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)|<(?:a|img)\b[^>]*?\b(?:href|src)=\"([^\"]+)\"")
RELEASE = re.compile(r"\bv\d{2}\.\d{2}\.\d+\b")
IFDD_LINK = re.compile(r"^https://github\.com/ifdd-de/([A-Za-z0-9._-]+)(?:/(?:blob|tree)/main/([^#]+))?(?:#(.+))?$")


@dataclass(frozen=True)
class Block:
    page: str
    line: int
    lang: str
    marker: str  # run, full, skip; empty when missing
    code: str


def parse(text: str, page: str = "page") -> list[Block]:
    """Fenced code blocks of a Markdown text, with the marker of each."""
    blocks: list[Block] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        start = FENCE.match(lines[i])
        if not start:
            if lines[i].strip() == SHOT_MARKER:
                blocks.append(Block(page, i + 1, "", "screenshots", ""))
            i += 1
            continue
        before = next((s for s in reversed(lines[:i]) if s.strip()), "")
        found = MARKER.match(before.strip())
        marker = found.group(1).split(",")[0] if found else ""
        j = i + 1
        while j < len(lines) and lines[j].rstrip() != "```":
            j += 1
        if j == len(lines):
            raise ValueError(f"{page}:{i + 1}: code block without end")
        blocks.append(Block(page, i + 1, start.group(1), marker, "\n".join(lines[i + 1 : j])))
        i = j + 1
    return blocks


def shell_blocks(path: Path) -> list[Block]:
    """The shell blocks and the screenshot markers of a page, in their order."""
    blocks = parse(path.read_text(encoding="utf-8"), path.name)
    return [b for b in blocks if b.lang in SHELLS or b.marker == "screenshots"]


def slug(heading: str) -> str:
    """Anchor of a Markdown heading as GitHub builds it."""
    text = re.sub(r"[`*_]|\[([^\]]*)\]\([^)]*\)", r"\1", heading.strip().lower())
    kept = "".join(c for c in text if c in " -" or unicodedata.category(c)[0] in "LN")
    return kept.replace(" ", "-")


def anchors(text: str) -> set[str]:
    found, inside = set(), False
    for line in text.splitlines():
        if FENCE.match(line):
            inside = not inside
        elif not inside and line.startswith("#"):
            found.add(slug(line.lstrip("#")))
    return found


def links(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    outside = "\n".join(line for b, line in zip(_in_code(text), text.splitlines(), strict=True) if not b)
    return [match.group(1) or match.group(2) for match in LINK.finditer(outside)]


def _in_code(text: str) -> list[bool]:
    flags, inside = [], False
    for line in text.splitlines():
        fence = bool(FENCE.match(line))
        flags.append(inside or fence)
        if fence:
            inside = not inside
    return flags


def browsers_path() -> str:
    """Where Playwright keeps the browsers for this test (its default in the home directory)."""
    return os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or str(Path.home() / ".cache" / "ms-playwright")


def script(blocks: list[Block], levels: set[str], shots: str = "") -> str:
    """One bash script of the selected blocks, each announced by its place.

    With shots, a screenshot marker runs tests/screenshots.py with the Python of
    this test (it has Playwright) for the installation of README_1st. The script
    runs in the fresh home directory, so it gets the browsers of this test's home
    through PLAYWRIGHT_BROWSERS_PATH.
    """
    parts = ["set -euo pipefail"]
    for block in blocks:
        if block.marker in levels:
            parts.append(f"printf '\\n>>> %s:%s\\n' {block.page} {block.line}")
            parts.append(block.code)
        elif block.marker == "screenshots" and shots:
            parts.append(f"printf '\\n>>> %s:%s\\n' {block.page} {block.line}")
            command = [f"PLAYWRIGHT_BROWSERS_PATH={browsers_path()}", sys.executable, str(SCREENSHOTS)]
            parts.append(" ".join(shlex.quote(c) for c in command) + f' "$IFDD_INST" {shlex.quote(shots)}')
    return "\n".join(parts) + "\n"


def run_script(text: str, home: Path, timeout: int) -> subprocess.CompletedProcess[str]:
    """Runs a script with a fresh home directory; stdout and stderr together."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("IFDD_", "XDG_", "VIRTUAL_ENV"))}
    env["HOME"] = str(home)
    return subprocess.run(
        ["bash", "-c", text],
        cwd=home,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=timeout,
        check=False,
    )


def fresh_home(tmp_path: Path) -> Path:
    home = tmp_path / "home"
    home.mkdir()
    if GIT_BASE:
        subprocess.run(
            ["git", "config", "--file", str(home / ".gitconfig"), f"url.{GIT_BASE}.insteadOf", GITHUB],
            check=True,
        )
    return home


def failed_block(output: str) -> str:
    places = re.findall(r"^>>> (\S+)$", output, flags=re.MULTILINE)
    return places[-1] if places else "before the first block"


# --- Level 1 -----------------------------------------------------------------


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_every_shell_block_is_marked(page: Path) -> None:
    blocks = [b for b in parse(page.read_text(encoding="utf-8"), page.name) if b.marker != "screenshots"]
    assert blocks
    assert all(b.lang for b in blocks), [f"{page.name}:{b.line}" for b in blocks if not b.lang]
    unmarked = [f"{page.name}:{b.line}" for b in blocks if b.lang in SHELLS and not b.marker]
    assert not unmarked, f"shell blocks without a test marker: {unmarked}"


def test_both_languages_have_the_same_blocks() -> None:
    en, de = (shell_blocks(p) for p in PAGES)
    assert [(b.marker, b.code) for b in en] == [(b.marker, b.code) for b in de]


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_bash_accepts_every_block(page: Path) -> None:
    for block in (b for b in shell_blocks(page) if b.lang):
        result = subprocess.run(["bash", "-n"], input=block.code, capture_output=True, text=True, check=False)
        assert result.returncode == 0, f"{page.name}:{block.line}: {result.stderr}"


def test_no_block_names_a_fixed_release() -> None:
    # The pages use the newest tag of meta, so that they do not age.
    fixed = [f"{b.page}:{b.line}" for b in shell_blocks(PAGES[0]) if RELEASE.search(b.code)]
    assert not fixed


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_relative_links_and_anchors_exist(page: Path) -> None:
    missing = []
    for link in links(page):
        if re.match(r"^[a-z]+:", link):
            continue
        target, _, anchor = link.partition("#")
        path = (page.parent / target).resolve() if target else page
        if not path.exists():
            missing.append(link)
        elif anchor and path.suffix == ".md" and anchor not in anchors(path.read_text(encoding="utf-8")):
            missing.append(link)
    assert not missing


# Counter-checks: the checks above do find what they look for.


def test_parse_finds_an_unmarked_block_and_the_marker_of_the_next() -> None:
    text = "```bash\ntrue\n```\n\n<!-- test: skip, why -->\n```bash\nfalse\n```\n"
    assert [b.marker for b in parse(text)] == ["", "skip"]


def test_links_include_html_links_and_images(tmp_path: Path) -> None:
    page = tmp_path / "x.md"
    page.write_text('| a | <a href="p/full.png"><img src="p/thumb.png" width="9" alt="x"></a> |\n[t](t.md)\n')
    assert links(page) == ["p/full.png", "p/thumb.png", "t.md"]


def test_slug_matches_github() -> None:
    assert slug(" Add a group for a context pattern") == "add-a-group-for-a-context-pattern"
    assert slug(" Hinweise zur Prüfung") == "hinweise-zur-prüfung"
    assert slug(" 4. Install") == "4-install"


def test_the_screenshot_marker_runs_only_when_asked() -> None:
    blocks = parse("<!-- test: run -->\n```bash\ntrue\n```\n\n<!-- test: screenshots -->\n", "x.md")
    assert [b.marker for b in blocks] == ["run", "screenshots"]
    assert "screenshots.py" not in script(blocks, {"run", "full"})
    with_shots = script(blocks, {"run", "full"}, "/tmp/shots")
    assert '"$IFDD_INST" /tmp/shots' in with_shots
    # The fresh home directory of the blocks has no browsers of Playwright.
    assert f"PLAYWRIGHT_BROWSERS_PATH={browsers_path()} " in with_shots
    assert ">>> %s:%s" in with_shots


def test_a_failing_block_is_reported_with_its_place(tmp_path: Path) -> None:
    blocks = parse("<!-- test: run -->\n```bash\ntrue\n```\n<!-- test: run -->\n```bash\nfalse\n```\n", "x.md")
    result = run_script(script(blocks, {"run"}), fresh_home(tmp_path), timeout=30)
    assert result.returncode != 0
    assert failed_block(result.stdout) == "x.md:6"


# --- Levels 2 and 3 -----------------------------------------------------------


@pytest.mark.skipif(LEVEL < 2, reason="IFDD_README_LEVEL < 2")
def test_the_blocks_run(tmp_path: Path) -> None:
    levels = {"run", "full"} if LEVEL >= 3 else {"run"}
    shots = SHOTS if LEVEL >= 3 else ""
    blocks = shell_blocks(PAGES[0])
    if shots:
        assert any(b.marker == "screenshots" for b in blocks), f"no {SHOT_MARKER} in {PAGES[0].name}"
    text = script(blocks, levels, shots)
    result = run_script(text, fresh_home(tmp_path), timeout=7200 if LEVEL >= 3 else 1800)
    tail = "\n".join(result.stdout.splitlines()[-80:])
    code = result.returncode
    assert code == 0, f"failed in {failed_block(result.stdout)}:\n{tail}"
    # Shown with pytest -rP: which blocks ran, as evidence in the CI log.
    print("\n".join(re.findall(r"^>>> \S+$", result.stdout, flags=re.MULTILINE)))


@pytest.mark.skipif(LEVEL < 2, reason="IFDD_README_LEVEL < 2")
def test_links_into_ifdd_de_exist(tmp_path: Path) -> None:
    home = fresh_home(tmp_path)
    wanted: dict[str, set[tuple[str, str]]] = {}
    for page in PAGES:
        for link in links(page):
            found = IFDD_LINK.match(link)
            if found:
                wanted.setdefault(found.group(1), set()).add((found.group(2) or "", found.group(3) or ""))
            elif link.startswith(GITHUB):
                pytest.fail(f"{page.name}: link into ifdd-de not of the form blob/main or tree/main: {link}")
    env = {**os.environ, "HOME": str(home)}
    missing = []
    for repo, targets in sorted(wanted.items()):
        clone = tmp_path / "repos" / repo
        subprocess.run(
            ["git", "clone", "-q", "--depth", "1", "--no-checkout", f"{GITHUB}{repo}", str(clone)],
            env=env,
            check=True,
        )
        for path, anchor in sorted(targets):
            if not path:
                continue
            object_name = f"HEAD:{path.rstrip('/')}"
            exists = subprocess.run(["git", "-C", str(clone), "cat-file", "-e", object_name], check=False)
            if exists.returncode != 0:
                missing.append(f"{repo}/{path}")
            elif anchor:
                text = subprocess.run(
                    ["git", "-C", str(clone), "show", object_name], capture_output=True, text=True, check=True
                ).stdout
                if anchor not in anchors(text):
                    missing.append(f"{repo}/{path}#{anchor}")
    assert not missing
