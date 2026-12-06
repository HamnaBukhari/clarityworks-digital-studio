"""Browser regression checks. All API responses are mocked; no personal data leaves the test server."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import threading
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "/clarityworks-digital-studio"
PAGES = ["index", "about", "services", "portfolio", "contact", "coming-soon", "roadmap-generator"]


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        return super().translate_path(path.removeprefix(PREFIX))

    def log_message(self, *_args):
        pass


def run(screenshots=False):
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(ROOT)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}{PREFIX}"
    try:
        with sync_playwright() as playwright:
            options = {"headless": True}
            # Use an installed browser locally; CI installs Playwright Chromium.
            chrome = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")
            if os.name == "nt" and chrome.exists():
                options["executable_path"] = str(chrome)
            browser = playwright.chromium.launch(**options)
            context = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            posts = []
            page.on("request", lambda request: posts.append(request.url) if request.method == "POST" else None)
            for width, label in [(1440, "desktop"), (390, "mobile")]:
                page.set_viewport_size({"width": width, "height": 1000 if width == 1440 else 844})
                for name in PAGES:
                    response = page.goto(f"{base}/{name}.html", wait_until="networkidle")
                    assert response.status == 200, name
                    expect(page.locator("nav.navbar")).to_be_visible()
                    expect(page.locator("footer.footer")).to_have_count(1)
                    expect(page.locator("h1")).to_be_visible()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), f"Horizontal overflow: {label}/{name}"
                    assert page.locator("img").evaluate_all("imgs => imgs.every(img => img.complete && img.naturalWidth > 0)"), f"Broken image: {name}"
                    active = page.locator('nav [aria-current="page"]')
                    expect(active).to_have_count(1 if name in ["index", "about", "services", "portfolio", "contact"] else 0)
                    if screenshots and ((label == "desktop" and name in ["index", "services", "roadmap-generator"]) or (label == "mobile" and name == "index")):
                        output = ROOT / "docs/images" / f"{name}-{label}.png"
                        output.parent.mkdir(parents=True, exist_ok=True)
                        page.screenshot(path=str(output), animations="disabled")
                print(f"PASS: seven pages at {width}px, images, navigation, and overflow")

            # Actual Bootstrap behavior and asynchronous shared navigation.
            page.goto(f"{base}/index.html", wait_until="networkidle")
            page.locator('.navbar-toggler').click()
            expect(page.locator('#navbarNav')).to_have_class(__import__('re').compile(r'\bshow\b'))
            page.get_by_role('link', name='Services', exact=True).first.click()
            expect(page).to_have_url(f"{base}/services.html")
            print("PASS: mobile menu navigation")

            for name in ["contact", "coming-soon"]:
                page.goto(f"{base}/{name}.html", wait_until="networkidle")
                form = page.locator('[data-demo-form]')
                if name == "contact":
                    form.locator('#contactName').fill('Demo Visitor')
                    form.locator('#contactCompany').fill('Example Team')
                    form.locator('#contactEmail').fill('demo@example.com')
                form.locator('button[type="submit"]').click()
                expect(form.locator('[role="status"]')).to_contain_text('not sent or stored')
                expect(page).to_have_url(f"{base}/{name}.html")
            assert not posts, f"Unexpected submissions: {posts}"
            print("PASS: preview forms send no requests")

            page.goto(f"{base}/roadmap-generator.html", wait_until="networkidle")
            button = page.locator('#generateBtn')
            button.click()
            expect(page.locator('#errorMessage')).to_contain_text('at least 20 characters')
            page.locator('#projectIdea').fill('I want to build accessible web applications.')
            button.click()
            expect(page.locator('#errorMessage')).to_contain_text('not sent')
            assert not posts
            page.evaluate("window.CLARITYWORKS_ROADMAP_ENDPOINT = './api/roadmap/generate'")
            endpoint = f"{base}/api/roadmap/generate"
            payloads = []

            def success(route):
                payloads.append(route.request.post_data_json)
                route.fulfill(status=200, content_type='application/json', body=json.dumps({
                    'success': True,
                    'roadmap': '# Test Roadmap\n1. Learn HTML\n2. Build a project\n\n## Review\n- Share your work\n<img src=x onerror="window.injected=true">'
                }))

            page.route(endpoint, success)
            button.click()
            expect(page.locator('#roadmapResult')).to_be_visible()
            expect(page.locator('#roadmapContent ol li')).to_have_count(2)
            expect(page.locator('#roadmapContent ul li')).to_have_count(1)
            expect(page.locator('#roadmapContent img')).to_have_count(0)
            expect(page.locator('#roadmapContent')).to_contain_text('<img src=x')
            assert page.evaluate('window.injected !== true')
            assert payloads == [{'idea': 'I want to build accessible web applications.'}]
            page.evaluate("Object.defineProperty(navigator, 'clipboard', {value: {writeText: async () => {throw new Error('denied')}}, configurable: true})")
            page.locator('#copyBtn').click()
            expect(page.locator('#errorMessage')).to_contain_text('Select and copy')
            page.unroute(endpoint)
            page.route(endpoint, lambda route: route.fulfill(status=503, body='Unavailable'))
            button.click()
            expect(page.locator('#errorMessage')).to_contain_text('service is unavailable')
            expect(button).to_be_enabled()
            page.unroute(endpoint)
            page.route(endpoint, lambda route: route.fulfill(status=200, content_type='application/json', body='{"success":true,"roadmap":null}'))
            button.click()
            expect(page.locator('#errorMessage')).to_contain_text('invalid response')
            expect(button).to_be_enabled()
            print("PASS: roadmap validation, demo boundary, request contract, safe rendering, HTTP failures, invalid responses, and clipboard failure")

            # Test fallback without contacting the fragment endpoints successfully.
            page.route('**/nav.html', lambda route: route.abort())
            page.route('**/footer.html', lambda route: route.abort())
            page.goto(f"{base}/about.html", wait_until="networkidle")
            expect(page.locator('nav.navbar')).to_be_visible()
            expect(page.locator('footer.footer')).to_have_count(1)
            print("PASS: embedded components recover from fragment fetch failures")
            page.unroute('**/nav.html')
            page.unroute('**/footer.html')
            page.goto((ROOT / 'about.html').as_uri(), wait_until="networkidle")
            expect(page.locator('nav.navbar')).to_be_visible()
            expect(page.locator('footer.footer')).to_have_count(1)
            print("PASS: direct file preview")
            assert not errors, '\n'.join(errors)
            print("PASS: no uncaught browser errors")
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--screenshots', action='store_true')
    run(parser.parse_args().screenshots)
