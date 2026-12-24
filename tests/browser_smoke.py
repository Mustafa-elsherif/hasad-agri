"""Open the page on a phone and a desktop size, and use every control."""

import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from playwright.sync_api import sync_playwright


def exercise(page, port, width, shot=None):
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.goto(f"http://127.0.0.1:{port}/", wait_until="networkidle")
    page.wait_for_function("document.querySelector('#t-now').textContent !== '–'")
    assert page.locator("#chart path.line").count() == 1
    page.select_option("#country-pick", "Egypt")
    page.click("#crops button:text('wheat')")
    assert "attainable" in page.inner_text("#t-range")
    page.locator("#rank button").first.click()
    assert page.locator("#chart path.fan").count() == 1
    assert page.locator("#facts li").count() == 3
    assert page.locator("#fast button").count() == 7
    # The photograph and the typefaces come from the site itself.
    assert page.evaluate("document.querySelector('.shot img').naturalWidth") > 0
    assert page.evaluate("document.fonts.check('600 40px Fraunces')")
    page.goto(f"http://127.0.0.1:{port}/#Kenya/maize", wait_until="networkidle")
    page.wait_for_function("document.querySelector('#c-title').textContent.includes('Kenya')")
    assert "Maize in Kenya" in page.inner_text("#c-title")
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    if shot:
        page.select_option("#country-pick", "India")
        page.click("#crops button:text('rice')")
        page.wait_for_timeout(900)
        page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
        page.wait_for_timeout(300)
        page.screenshot(path=shot)
    assert not errors, errors


if __name__ == "__main__":
    handler = partial(SimpleHTTPRequestHandler, directory="docs")
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as http:
        Thread(target=http.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel=os.getenv("BROWSER_CHANNEL") or None)
            for width, height in ((390, 844), (1440, 1100)):
                tab = browser.new_page(
                    viewport={"width": width, "height": height}, device_scale_factor=1.25
                )
                shot = width > 1000 and os.getenv("CAPTURE")  # a path for a desk screenshot
                exercise(tab, http.server_port, width, shot)
                print("passed", width)
                tab.close()
            browser.close()
        http.shutdown()
