#!/usr/bin/env python3
"""Real Chromium file:// acceptance; no deployment and no user data."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

VERSION = "0.2.1-rc1-acms-navigation"
PIN = "8ee0ce78f6f64a38663dac4dffca525fe52b3ce0ebc0f8b01b56e865e8cbf7e6"
MASTER = "8283ab91b10f89ac758d09ecf5fb4d6343536600a06dd468b1cc1ecf4ec747c4"
URL = "https://arbe-lambda-star.com/atlas-clarus-acms/"
REF = "H130_L045_C055"
LINK = 'a[href="' + URL + '"]'

def check(ok, reason):
    if not ok:
        raise AssertionError(reason)

def inspect_master(page):
    return page.evaluate("""() => {
        const d = window.ATLAS_CLARUS_DATA;
        return {hash: d.master_sha256, rows: d.colors.length, core: d.views.core.ids.length};
    }""")

def local_check(browser, file_url, width, height):
    context = browser.new_context(viewport={"width": width, "height": height}, offline=True)
    remote, errors = [], []
    context.on("request", lambda r: remote.append(r.url) if r.url.startswith(("http://", "https://")) else None)
    page = context.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(file_url, wait_until="load")
    page.locator("a.brand").click()
    expect(page.locator("#home")).to_be_visible()
    link = page.locator("#home " + LINK)
    expect(link).to_have_count(1)
    expect(link).to_be_visible()
    expect(link).to_have_attribute("target", "_blank")
    expect(link).to_have_attribute("rel", "noopener noreferrer")
    link.scroll_into_view_if_needed()
    box = link.bounding_box()
    check(box and box["x"] >= -1 and box["x"] + box["width"] <= width + 1 and box["height"] > 0,
          "ACMS link clipped horizontally")
    expect(page.locator("#version")).to_have_text("v" + VERSION)
    initial = inspect_master(page)
    check(initial == {"hash": MASTER, "rows": 13283, "core": 13283}, "master identity changed")
    page.locator('#home a[href="#library"]').click()
    expect(page.locator("#library")).to_be_visible()
    page.locator("#library-view").select_option("core")
    page.locator("#search").fill(REF)
    card = page.locator("#colour-grid button").filter(has_text=REF)
    expect(card).to_have_count(1)
    card.click()
    expect(page.locator("#selection")).to_contain_text(REF)
    page.locator("#selection [data-add-palette]").click()
    expect(page.locator("#palette-count")).to_have_text("1")
    before = page.evaluate("localStorage.getItem('atlasClarusPalettesV3')")
    check(before is not None, "palette not persisted")
    # Close the drawer through its normal user-facing control before navigation.
    page.locator("#palette-close").click()
    expect(page.locator("#palette-drawer")).not_to_have_class("palette-drawer open")
    page.locator("a.brand").click()
    expect(link).to_be_visible()
    # Test the actual click against a controlled destination, without contacting any external host.
    context.set_offline(False)
    captured = []
    def intercept(route):
        req = route.request
        if req.url == URL and req.is_navigation_request():
            captured.append({"url": req.url, "method": req.method,
                             "has_body": req.post_data is not None,
                             "has_referer": bool(req.all_headers().get("referer"))})
            route.fulfill(status=200, content_type="text/html", body="<title>Controlled ACMS target</title>")
        else:
            route.abort()
    context.route("http**/*", intercept)
    with page.expect_popup(timeout=15000) as event:
        link.click()
    popup = event.value
    popup.wait_for_load_state("domcontentloaded")
    expect(popup).to_have_title("Controlled ACMS target")
    check(popup.url == URL and popup.evaluate("window.opener === null"), "target or opener mismatch")
    check(captured == [{"url": URL, "method": "GET", "has_body": False, "has_referer": False}],
          "unexpected navigation data")
    popup.close()
    check(page.evaluate("localStorage.getItem('atlasClarusPalettesV3')") == before,
          "source palette changed by navigation")
    check(inspect_master(page) == initial, "master changed after navigation")
    check(remote == [URL], "unexpected remote request: " + repr(remote))
    check(not errors, "browser script errors: " + repr(errors))
    context.close()
    return {"viewport": [width, height], "file_url": "PASS", "visible_link": "PASS",
            "offline_library_selection": "PASS", "master_identity": "PASS",
            "palette_unchanged": "PASS", "controlled_popup": "PASS",
            "external_requests_before_click": 0, "navigation_method": "GET",
            "navigation_body": False, "navigation_referrer": False, "page_errors": 0}

def live_check(browser, file_url):
    # Fresh context, no uploaded image/profile/palette. Read-only navigation, no site interactions.
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()
    results = []
    def response(r):
        if r.request.is_navigation_request() and r.url.startswith(("http://", "https://")):
            results.append({"url": r.url, "status": r.status})
    context.on("response", response)
    try:
        page.goto(file_url, wait_until="load")
        page.locator("a.brand").click()
        with page.expect_popup(timeout=20000) as event:
            page.locator("#home " + LINK).click()
        popup = event.value
        popup.wait_for_load_state("domcontentloaded", timeout=25000)
        final = popup.url
        title = popup.title()
        valid = bool(results and 200 <= results[-1]["status"] < 300
                     and urlsplit(final).hostname == "arbe-lambda-star.com")
        return {"status": "HTTP_REACHED_CONTENT_UNVERIFIED" if valid else "FAIL_HTTP_OR_REDIRECT",
                "responses": results, "final_url": final, "title": title,
                "acms_functionality": "NOT_TESTED"}
    except Exception as e:
        return {"status": "BLOCKED_OR_FAILED", "responses": results,
                "error": str(e)[:500], "acms_functionality": "NOT_TESTED"}
    finally:
        context.close()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-dir", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    args = parser.parse_args()
    archive = args.candidate_dir / f"ATLAS_Clarus_Browser_Bundle_v{VERSION}.zip"
    check(hashlib.sha256(archive.read_bytes()).hexdigest() == PIN, "CI02 candidate hash differs")
    dest = args.candidate_dir / "private-file-test"
    with zipfile.ZipFile(archive) as z:
        z.extractall(dest)  # exact previously pinned archive only
    file_url = (dest / "atlas-clarus-browser-bundle/index.html").resolve().as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        local = [local_check(browser, file_url, w, h) for w, h in ((1440,900),(390,844))]
        live = live_check(browser, file_url)
        browser_version = browser.version
        browser.close()
    report = {"status": "PASS_LOCAL_BROWSER_ACCEPTANCE",
              "candidate_sha256": PIN, "version": VERSION, "chromium": browser_version,
              "local": local, "live": live, "visual_human_review": "NOT_TESTED",
              "wordpress_installer": "NOT_BUILT", "deployment_allowed": False}
    args.evidence.parent.mkdir(parents=True, exist_ok=True)
    args.evidence.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
