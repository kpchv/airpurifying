#!/usr/bin/env python3
"""Air Purifying browser regression checks (Python 3.10+, Playwright >=1.40).

    python -m pip install playwright
    python -m playwright install chromium
    python browser_checks.py ./dist
    python browser_checks.py https://airpurify.ing --channel chrome

Use --channel chrome with an existing Chrome installation instead of installing
Chromium. Only a small allowlist of public GETs is enabled for URL targets.
Affiliate clicks, telemetry and any off-site resources are always simulated.
"""
import argparse
import mimetypes
import re
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from playwright.sync_api import expect, sync_playwright


PREFERENCES = "/opt-out-preferences/"
ALLERGIES = "/hepa-air-purifiers-for-allergies/"
PUBLIC = {"/", "/recommendations/", "/products/", PREFERENCES, ALLERGIES,
          "/hepa-air-purifiers-for-hospitals/", "/how-air-purifiers-help-alleviate-allergies/"}
WIDTHS = (320, 390, 1024, 1366)
EVENT = "/events/affiliate"


class Replay:
    """An offline browser, even for URL targets. Only the API client can GET a file."""

    def __init__(self, target, client):
        self.client = client
        self.events = []
        self.errors = []
        self.cache = {}
        self.pages = set(PUBLIC)
        self.headers = {}
        self.root = None
        if "://" in target:
            self.origin = target.rstrip("/")
            if not re.fullmatch(r"https://(?:airpurify\.ing|(?:[\w-]+\.)?airpurifying\.pages\.dev)", self.origin):
                raise ValueError("Provide the Air Purifying origin or a local build directory")
        else:
            self.origin = "https://airpurify.ing"
            self.root = Path(target).resolve(strict=True)
            for file in self.root.rglob("index.html"):
                if not any(part.startswith(".") for part in file.relative_to(self.root).parts):
                    if "<main" in file.read_text(encoding="utf-8"):
                        self.pages.add("/" + file.relative_to(self.root).as_posix()[:-10])
            if (self.root / "404.html").is_file():
                self.pages.add("/404.html")
            for line in (self.root / "_headers").read_text().splitlines():
                if line.startswith(" ") and ": " in line:
                    key, value = line.strip().split(": ", 1)
                    self.headers[key] = value

    def serve(self, route):
        request = route.request
        url = urlsplit(request.url)
        path = unquote(url.path)
        if f"{url.scheme}://{url.netloc}" != self.origin:
            if url.hostname == "www.amazon.com" and request.resource_type == "document":
                return route.fulfill(content_type="text/html", body="<title>Mock store</title>")
            return route.abort("blockedbyclient")
        if path == EVENT:
            self.events.append(request)
            return route.fulfill(status=204)
        if path == "/affiliate-prices.js" and request.resource_type == "script":
            # Keep tests independent of price availability and external services.
            return route.fulfill(content_type="application/javascript", body="")
        asset = path.startswith("/assets/") and ".." not in path.split("/")
        if request.method != "GET" or not (asset or path in self.pages or path == "/search-index.json"):
            self.errors.append(f"Unexpected {request.method} {path}")
            return route.abort("blockedbyclient")
        if request.url not in self.cache:
            if self.root:
                file = (self.root / path[1:] / "index.html" if path.endswith("/") else self.root / path[1:]).resolve()
                if not file.is_relative_to(self.root) or not file.is_file():
                    self.errors.append(f"Missing file {path}")
                    return route.fulfill(status=404)
                self.cache[request.url] = dict(body=file.read_bytes(), headers=self.headers,
                    content_type=mimetypes.guess_type(file.name)[0] or "application/octet-stream")
            else:
                response = self.client.get(request.url, max_redirects=0)
                if response.status != 200:
                    self.errors.append(f"GET {path} returned {response.status}")
                    return route.fulfill(status=502)
                self.cache[request.url] = dict(response=response)
        return route.fulfill(**self.cache[request.url])

    def page(self, browser, js=True):
        context = browser.new_context(offline=True, java_script_enabled=js, service_workers="block",
                                      viewport={"width": 390, "height": 800})
        context.route("**/*", self.serve)
        page = context.new_page()
        page.on("pageerror", lambda exc: self.errors.append(f"{page.url} {exc}"))
        return page


def check_layout(site, page):
    for path in sorted(site.pages):
        page.goto(site.origin + path)
        expect(page.locator("main h1")).to_have_count(1)
        page.evaluate("""async () => {
          for (const a of document.querySelectorAll('main .shop-button')) {
            if (a.querySelector('.price-face')?.textContent !== 'View price' || !a.querySelector('small')?.textContent.startsWith('View on Amazon') || !a.getAttribute('aria-label')?.includes('Amazon'))
              throw new Error('Unclear action: ' + a.href);
          }
          const images = Array.from(document.querySelectorAll('main img'));
          images.forEach(img => img.loading = 'eager');
          await Promise.allSettled(images.map(img => img.decode()));
          for (const img of images.filter(i=>i.hasAttribute('data-asin'))) {
            if (!img.naturalWidth || img.closest('a[data-photo-link]')?.dataset.offer !== img.dataset.asin)
              throw new Error('Photo and offer must match ' + img.src);
          }
        }""")
        for width in WIDTHS:
            page.set_viewport_size({"width": width, "height": 800})
            failures = page.evaluate("""() => {
              const bad = [];
              if (document.documentElement.scrollWidth > innerWidth + 1) bad.push('page overflow');
              const guide = document.querySelector('main .recommendation-page, main .article-page');
              if (guide) {
                const cards = guide.querySelectorAll('.rec-product-card, .comparison-row');
                if (!cards.length) bad.push('no product cards');
                for (const card of cards) {
                  const link = card.querySelector('a.shop-button[data-offer], a.section-link[href^="https://"]');
                  if (!link?.getClientRects().length) bad.push('missing product link');
                }
              }
              const buttons = '.menu-toggle, .main-nav a, .btn';
              for (const el of document.querySelectorAll('a[data-offer], ' + buttons)) {
                const r = el.getBoundingClientRect();
                if (r.width && (r.left < -1 || r.right > innerWidth+1 || (el.matches(buttons) && r.height < 43.9)))
                  bad.push(el.outerHTML.slice(0,100));
              }
              return bad;
            }""")
            assert not failures, (path, width, failures[:4])


def check_shopping(site, page):
    """Check that selection and gallery controls never trigger outbound navigation."""
    page.goto(site.origin + "/")
    page.set_viewport_size({"width":390,"height":844})
    active = page.locator('.room-pick:not([hidden])')
    for key, asin in [('blue','B0BN2MGV5H'), ('core','B07VVK39F7'), ('vital','B0BGPF71Q6')]:
        page.locator(f'button[aria-controls="pick-{key}"]').click()
        expect(active).to_have_count(1)
        for link in active.locator('a[data-offer]').all():
            expect(link).to_have_attribute('href', f'https://www.amazon.com/dp/{asin}?tag=homemag-20')
        expect(active.locator('a[data-offer]')).to_have_count(2)
        frame = active.locator('[data-gallery]')
        imgs = frame.locator('a img:visible')
        expect(imgs).to_have_count(1)
        first = imgs.get_attribute('src')
        frame.locator('[data-step="1"]').click()
        assert imgs.get_attribute('src') != first
        expect(imgs).to_have_attribute('data-asin', asin)
        frame.locator('[data-step="1"]').press("ArrowLeft")
        expect(imgs).to_have_attribute('src', first)
        assert imgs.evaluate("async i=>{await i.decode();return i.naturalWidth>0}")
        frame.locator('[data-step="-1"]').click()
        assert imgs.get_attribute('src') != first
        assert imgs.evaluate("async i=>{await i.decode();return i.naturalWidth>0}")
    assert len(page.context.pages) == 1 and not site.events
    # Once on the store link, the current gallery view must keep the same SKU.
    page.evaluate("localStorage.setItem('airpurify-counts','deny')")
    with page.context.expect_page() as popup:
        active.locator('.photo-link').click()
    expect(popup.value).to_have_title("Mock store")
    assert popup.value.url == active.locator('.shop-button').get_attribute('href')
    popup.value.close()
    assert not site.events
    page.evaluate("localStorage.removeItem('airpurify-counts')")


def check_navigation(site, page):
    page.goto(site.origin + "/recommendations/")
    toggle = page.locator(".menu-toggle")
    menu = page.locator(".mega-menu")
    toggle.focus()
    page.keyboard.press("Enter")
    expect(toggle).to_have_attribute("aria-expanded", "true")
    expect(menu).to_be_visible()
    page.keyboard.press("Tab")
    field = menu.locator("input")
    expect(field).to_be_focused()
    for query in ("allergy", "allergies", "wifi", "Wi-Fi"):
        field.fill(query)
        expect(menu.locator("[data-rec-item]:visible")).to_have_count(1)
    page.keyboard.press("Escape")
    expect(toggle).to_be_focused()
    expect(menu).to_be_hidden()
    expect(toggle).to_have_attribute("aria-expanded", "false")
    page.keyboard.press("Tab")
    expect(page.locator('.main-nav a[href="/products/"]')).to_be_focused()
    search = page.locator("[data-site-search-input]")
    search.fill("Core300")
    hit = page.locator(".search-hit").first
    expect(hit).to_contain_text(re.compile(r"core[ -]?300", re.I))
    search.press("ArrowDown")
    expect(hit).to_be_focused()
    page.keyboard.press("Escape")
    expect(page.locator("[data-site-search-results]")).to_be_hidden()


def check_catalog(site, page):
    page.goto(site.origin + "/products/")
    visible = page.locator("[data-product-item]:visible")
    total = visible.count()
    visible.last.scroll_into_view_if_needed()
    notice = page.locator("main .affiliate-notice")
    expect(notice).to_be_in_viewport()
    expect(notice).to_contain_text("As an Amazon Associate")
    page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
    # Each listing must open its own product, even outside the comparison grid.
    mismatches = visible.evaluate_all("""cards => cards.filter(card => {
        const links = card.querySelectorAll('a[data-offer][data-position="catalog"]');
        if (card.querySelectorAll('a.shop-button[data-offer]').length !== 1) return true;
        if (links.length !== 1 + card.querySelectorAll('[data-gallery]').length) return true;
        if ([...links].some(a => a.href !== links[0].href)) return true;
        const id = links[0].dataset.offer;
        return !card.dataset.productSearch.split(' ').includes(id.toLowerCase()) ||
               links[0].href !== 'https://www.amazon.com/dp/' + id + '?tag=homemag-20';
    }).map(card => card.querySelector('h3').innerText)""")
    assert not mismatches, f"Missing or mismatched catalog links: {mismatches[:5]}"
    if page.locator('.filter-toggle').is_visible():
        page.locator('.filter-toggle').click()
    photos = page.locator("[data-with-photos]")
    photos.check()
    with_photos = visible.count()
    assert 0 < with_photos < total
    expect(visible.locator("[data-gallery]")).to_have_count(with_photos)
    page.reload()
    expect(photos).to_be_checked()
    expect(visible).to_have_count(with_photos)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
    page.locator("input[data-product-search]").fill("nonexistent-999999")
    page.locator("[data-clear-all]").click()
    expect(photos).not_to_be_checked()
    expect(visible).to_have_count(total)
    if page.locator('.filter-toggle[aria-expanded="false"]').is_visible():
        page.locator('.filter-toggle').click()
    page.locator("[data-product-use-case]").select_option("filter")
    count = visible.count()
    assert 0 < count < total, "Accessory filter did not narrow the catalog"
    expect(page.locator("[data-product-heading]:visible")).to_have_count(1)
    page.reload()
    expect(visible).to_have_count(count)
    page.locator("input[data-product-search]").fill("nonexistent-999999")
    expect(page.locator("[data-product-empty]")).to_be_visible()
    page.locator("[data-product-reset]").click()
    expect(visible).to_have_count(total)
    return total


def check_room_calculator(site, page):
    page.goto(site.origin + "/air-purifier-buying-guide/#room-size")
    panel = page.locator("[data-room-panel]")
    for field, value in zip(panel.locator("input").all(), ("12", "15", "8"), strict=True):
        field.fill(value)
    expect(panel.locator("output")).to_contain_text("116 CFM")
    matches = panel.locator("[data-room-area]:visible")
    expect(matches.first).to_be_visible()
    for model in matches.all():
        assert float(model.get_attribute("data-room-area")) >= 180
    panel.locator("input").first.fill("")
    expect(panel.locator("[data-matches]")).to_be_hidden()

    costs = page.locator("[data-filter-cost]")
    for field, value in zip(costs.locator("input").all(), ("23.25", "6", "2"), strict=True):
        field.fill(value)
    expect(costs.locator("output")).to_contain_text("$93.00 per year")
    costs.locator("input").nth(1).fill("0")
    expect(costs.locator("output")).to_contain_text("Enter a positive price")


def check_preferences(site, page):
    assert not site.events, "Unexpected count before any click"
    for choice in ("deny", "allow", "privacy-signal"):
        if choice == "privacy-signal":
            # Signal overrides a previously stored opt-in.
            page.add_init_script("Object.defineProperty(navigator, 'globalPrivacyControl', {value: true})")
        page.goto(site.origin + PREFERENCES)
        if choice == "privacy-signal":
            expect(page.locator("[data-counts-options] button[value=allow]")).to_be_disabled()
        else:
            option = page.locator(f"[data-counts-options] button[value={choice}]")
            option.click()
            page.reload()
            expect(option).to_have_attribute("aria-pressed", "true")
        page.goto(site.origin + "/products/")
        category = {"deny": "directory", "allow": "filter", "privacy-signal": "comparison"}[choice]
        if page.locator('.filter-toggle[aria-expanded="false"]').is_visible():
            page.locator('.filter-toggle').click()
        page.locator("[data-product-use-case]").select_option(category)
        link = page.locator("a[data-offer][data-position]:visible").first
        href = urlsplit(link.get_attribute("href"))
        assert href.hostname == "www.amazon.com" and parse_qs(href.query).get("tag") == ["homemag-20"]
        with page.context.expect_page() as popup:
            link.click()  # A real browser input. The popup is intercepted by the context.
        expect(popup.value).to_have_title("Mock store")
        popup.value.close()
        if choice != "allow":
            expected = 0 if choice == "deny" else 1
            assert len(site.events) == expected, f"Unexpected count after {choice}"
            continue
        assert len(site.events) == 1, f"Expected one count, saw {len(site.events)}"
        event = site.events[0]
        assert event.url == site.origin + EVENT
        assert event.header_value("origin") == site.origin, event.header_value("origin")
        assert event.method == "POST" and event.resource_type == "fetch"
        assert not event.header_value("referer") and not event.header_value("cookie")
        assert event.post_data_json == dict(page="/products/", product=link.get_attribute("data-offer"),
                                            placement=link.get_attribute("data-position"), choice="allow",
                                            surface="photo" if link.locator("img").count() else "action", automation=True)


def check_without_js(site, page, total):
    page.goto(site.origin + "/products/")
    expect(page.locator("[data-product-item]:visible")).to_have_count(total)
    expect(page.locator("a[data-offer]").first).to_be_visible()
    expect(page.locator(".product-filter-controls")).to_be_hidden()
    expect(page.locator("[data-site-search]")).to_be_hidden()
    page.locator('.main-nav a[href="/recommendations/"]').click()
    expect(page.locator("main [data-rec-item]").first).to_be_visible()
    expect(page.locator("main [data-rec-search]")).to_be_hidden()
    page.locator(f'main [data-rec-item][href="{ALLERGIES}"]').click()
    cards = page.locator("main .model-results .rec-product-card:visible")
    expect(cards).to_have_count(2)
    for card, rating in zip(cards.all(), ("277", "450"), strict=True):
        expect(card.locator(".pick-note")).to_contain_text(rating)
        expect(card.locator(".shop-button")).to_be_visible()
        expect(card.locator(".photo-link")).to_have_attribute("href", card.locator(".shop-button").get_attribute("href"))
    page.goto(site.origin + PREFERENCES)
    expect(page.locator("[data-counts-options]")).to_be_hidden()
    assert len(site.events) == 1, "Unexpected extra click counts"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="Build directory or Air Purifying HTTPS origin")
    parser.add_argument("--channel", help="e.g. chrome (default: Playwright Chromium)")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O so assertions are enabled")
    with sync_playwright() as pw:
        site = Replay(args.target, pw.request.new_context())
        browser = pw.chromium.launch(channel=args.channel, args=["--host-resolver-rules=MAP * ~NOTFOUND"])
        try:
            page = site.page(browser)
            check_layout(site, page)
            check_navigation(site, page)
            check_shopping(site, page)
            page.set_viewport_size({"width": 390, "height": 800})
            if site.root:
                check_room_calculator(site, page)
            total = check_catalog(site, page)
            check_preferences(site, page)
            check_without_js(site, site.page(browser, js=False), total)
            assert not site.errors, site.errors[:10]
            print(f"PASS {len(site.pages)} routes × {len(WIDTHS)} widths, room picker, galleries, keyboard, search, {total} "
                  "catalog cards, opt-out, privacy signal, one simulated click count, no-JS navigation.")
        finally:
            browser.close()
            site.client.dispose()


if __name__ == "__main__":
    main()
