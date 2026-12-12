"""Screenshots of a running README_1st installation, for docs/screenshots/.

    python screenshots.py <installation directory> <output directory>

Signs in as ifdd-demo (password from .env of the installation) and checks every
page before its picture; a failed check ends with exit code 1 and names the
page. The addresses come from cookiecutter_all.yaml of the installation.
Certificates are not checked: the pictures come from a throwaway CI runner with
the local CA of README_1st. tests/test_readme_1st.py runs this script at the
marker in step 5 of the pages (level 3 with IFDD_README_SCREENSHOTS).
"""

from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

SIZE = (1280, 800)
TIMEOUT = 60_000  # ms
USER = "ifdd-demo"
#: The pictures, in the order of the table in step 5 of README_1st.
PICTURES = ("ui-dashboard.png", "ui-products.png", "grafana-overview.png", "grafana-object.png")
GRAFANA_TITLE = "IFDD series overview"


def demo_password(installation: Path) -> str:
    for line in (installation / ".env").read_text(encoding="utf-8").splitlines():
        key, _, value = line.partition("=")
        if key.strip() == "IFDD_META_DEMO_PASSWORD" and value.strip():
            return value.strip().strip("\"'")
    raise SystemExit("no IFDD_META_DEMO_PASSWORD in .env: run 'ifdd-meta demo load' first")


def variable(installation: Path, name: str) -> str:
    text = (installation / "cookiecutter_all.yaml").read_text(encoding="utf-8")
    found = re.search(rf"^\s*{name}:\s*\"?([^\"\s]+)\"?\s*$", text, flags=re.MULTILINE)
    if not found:
        raise SystemExit(f"{name} missing in cookiecutter_all.yaml")
    return found.group(1)


def png_size(path: Path) -> tuple[int, int]:
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path.name}: not a PNG")
    return struct.unpack(">II", head[16:24])


def login(page, start: str, back_to: str, password: str) -> None:
    page.goto(start)
    page.wait_for_selector("#username")
    page.fill("#username", USER)
    page.fill("#password", password)
    page.click("#kc-login")
    page.wait_for_url(lambda url: url.startswith(back_to) and "/authentication/" not in url)


def take(installation: Path, target: Path) -> None:
    from playwright.sync_api import sync_playwright

    password = demo_password(installation)
    ui = variable(installation, "ifdd_ui_url")
    be = variable(installation, "ifdd_be_url")
    grafana = "https://" + variable(installation, "ifdd_ts_host")
    target.mkdir(parents=True, exist_ok=True)
    width, height = SIZE
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = None
        step = "start"

        def fresh_page():
            # A context of its own: without the Keycloak session of the ui, the
            # login form appears again (single sign-on would skip it).
            context = browser.new_context(
                locale="en-US", viewport={"width": width, "height": height}, ignore_https_errors=True
            )
            context.set_default_timeout(TIMEOUT)
            return context.new_page()

        try:
            page = fresh_page()
            step = "ui dashboard"
            login(page, ui, ui, password)
            # The version of be appears only when /prot_version answers (roles in the token).
            page.get_by_text(re.compile(r"Backend \d{2}\.\d{2}\.\d+")).wait_for()
            page.locator('a[href$="/products"]').first.wait_for()
            page.screenshot(path=str(target / PICTURES[0]))

            step = "ui products"
            with page.expect_response(lambda r: r.url.startswith(f"{be}/products")) as answer:
                page.locator('a[href$="/products"]').first.click()
            if answer.value.status != 200:
                raise RuntimeError(f"be answered HTTP {answer.value.status}")
            page.locator("tbody tr").first.wait_for()
            # No ripple of the click on the menu in the picture.
            page.mouse.move(width - 1, height - 1)
            page.wait_for_timeout(1_000)
            page.screenshot(path=str(target / PICTURES[1]))

            step = "grafana"
            page = fresh_page()
            login(page, f"{grafana}/login/generic_oauth", grafana, password)
            page.goto(f"{grafana}/d/ifdd-overview")
            page.get_by_text(GRAFANA_TITLE).first.wait_for()
            # A row of the table: the @id of an object in be (ifdd_id), not "No data".
            page.get_by_text(re.compile("^" + re.escape(f"{be}/"))).first.wait_for()
            page.screenshot(path=str(target / PICTURES[2]))

            step = "grafana object"
            # Grafana selects the first object; its series table lists temperature
            # and humidity of ct ts-climate, the panel above draws them.
            page.goto(f"{grafana}/d/ifdd-object")
            page.get_by_text(re.compile(r"/temperature$")).first.wait_for()
            page.locator("canvas").first.wait_for()
            page.wait_for_timeout(2_000)  # uPlot draws the lines after the canvas appears
            page.screenshot(path=str(target / PICTURES[3]))
        except Exception as error:  # noqa: BLE001 - the page that failed matters, not the type
            if page is not None:
                # What the page showed when the check failed; uploaded with the pictures.
                page.screenshot(path=str(target / f"failed-{step.replace(' ', '-')}.png"))
            raise SystemExit(f"screenshot '{step}' failed: {error}") from error
        finally:
            browser.close()
    for name in PICTURES:
        if png_size(target / name) != SIZE:
            raise SystemExit(f"{name}: {png_size(target / name)} instead of {SIZE}")
        print(f"screenshot {target / name}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    take(Path(sys.argv[1]), Path(sys.argv[2]))
