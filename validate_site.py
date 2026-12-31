#!/usr/bin/env python3
"""Check generated search discovery, canonical routes, and affiliate markup."""

from collections import Counter, deque
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import parse_qsl, quote_plus, unquote, urljoin, urlsplit
from urllib.robotparser import RobotFileParser
import xml.etree.ElementTree as ET

DOMAIN = "https://airpurify.ing"
SITE_NAME = "Air Purifying"
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.canonicals = []
        self.description = ""
        self.site_name = ""
        self.robots = ""
        self.h1s = 0
        self.links = []
        self.guide = False
        self.model_cards = 0
        self.schema = []
        self.schema_text = None
        self.title = ""
        self.in_title = False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = set(attrs.get("class", "").split())
        if tag == "article" and classes & {"recommendation-page", "article-page"}:
            self.guide = True
        if classes & {"rec-product-card", "comparison-row"}:
            self.model_cards += 1
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs.get("href", ""))
        if tag == "meta":
            if attrs.get("property") == "og:site_name":
                self.site_name = attrs.get("content", "")
            if attrs.get("name") == "description":
                self.description = attrs.get("content", "")
            if attrs.get("name") == "robots":
                self.robots = attrs.get("content", "")
        if tag == "h1":
            self.h1s += 1
        if tag == "a" and "href" in attrs:
            self.links.append(attrs)
        if tag == "title":
            self.in_title = True
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.schema_text = ""

    def handle_data(self, data):
        if self.schema_text is not None:
            self.schema_text += data
        if self.in_title:
            self.title += data

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "script" and self.schema_text is not None:
            self.schema.append(json.loads(self.schema_text))
            self.schema_text = None


def validate(root):
    errors = []
    redirects = {}
    for line in (root / "_redirects").read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        source, destination, status = line.split()
        if "*" not in source:
            redirects[source] = destination
        if source.startswith("/products/"):
            errors.append(f"Canonical product URL redirects: {source}")
        if destination.startswith("http"):
            errors.append(f"Unexpected external redirect: {source}")

    sitemap_urls = [e.text for e in ET.parse(root / "sitemap.xml").iter(NS + "loc")]
    sitemap = set(sitemap_urls)
    if len(sitemap) != len(sitemap_urls):
        errors.append("Duplicate sitemap URLs")
    image_pages = {e.text for e in ET.parse(root / "sitemap-images.xml").iter(NS + "loc")}
    if not image_pages <= sitemap:
        errors.append("Image sitemap includes noncanonical or nonindexable pages")

    def file_for(path):
        relative = unquote(path).lstrip("/")
        candidate = root / relative
        return candidate / "index.html" if path.endswith("/") or not candidate.suffix else candidate

    def resolve(path):
        visited = set()
        while path in redirects:
            if path in visited:
                raise ValueError(f"Redirect loop: {path}")
            visited.add(path)
            path = redirects[path]
        return path

    for source in redirects:
        target = resolve(source)
        if not file_for(target).is_file():
            errors.append(f"Redirect destination missing: {source} -> {target}")

    # Include browsable noindex catalog entries in link and markup checks.
    catalog_urls = {DOMAIN + "/products/" + p.parent.name + "/" for p in (root / "products").glob("*/index.html")}
    graph = {}
    product_count = affiliate_count = noindex_count = 0
    guide_count = 0
    searches = 0
    direct_ids = set()
    catalog_ids, detail_ids = Counter(), Counter()
    for url in sorted(sitemap | catalog_urls):
        path = urlsplit(url).path
        if path in redirects:
            errors.append(f"Sitemap URL redirects: {path}")
        target = file_for(path)
        if not target.is_file():
            errors.append(f"Missing sitemap page: {path}")
            continue
        html = target.read_text()
        if any(marker in html for marker in ("[cmplz-", "amzn.to/", "m.media-amazon.com/")):
            errors.append(f"Unresolved WordPress or merchant content: {path}")
        if 'data-offer=' in html and not (0 <= html.find("As an Amazon Associate I earn from qualifying purchases.") < html.index("data-offer=")):
            errors.append(f"Missing disclosure before offers: {path}")
        page = Page(html)
        if page.guide:
            guide_count += 1
            if not page.model_cards:
                errors.append(f"Missing product recommendations: {path}")
        if page.site_name != SITE_NAME or page.title.count(SITE_NAME) > 1:
            errors.append(f"Inconsistent site name or repeated title suffix: {path}")
        if path == "/":
            websites = [item for item in page.schema if item.get("@type") == "WebSite"]
            if len(websites) != 1 or websites[0].get("name") != SITE_NAME or websites[0].get("url") != url:
                errors.append("Homepage WebSite name or URL does not match the site")
        if page.canonicals != [url]:
            errors.append(f"Canonical mismatch: {path}")
        if "noindex" in page.robots and url in sitemap:
            errors.append(f"Noindex page in sitemap: {path}")
        if "noindex" in page.robots:
            noindex_count += 1
        elif url not in sitemap:
            errors.append(f"Indexable product missing from sitemap: {path}")
        if not page.title.strip() or not page.description.strip() or page.h1s != 1:
            errors.append(f"Missing title/description or incorrect H1 count ({page.h1s}): {path}")
        if not page.schema:
            errors.append(f"Missing structured data: {path}")
        graph[path] = set()
        buttons = {(a.get("data-offer"), a.get("data-position"), a["href"])
                   for a in page.links if "data-photo-link" not in a}
        for link in page.links:
            href = urlsplit(urljoin(url, link["href"]))
            photo = "data-photo-link" in link
            if photo and (link.get("data-offer"), link.get("data-position"), link["href"]) not in buttons:
                errors.append(f"Photo differs from its Amazon action: {path}")
            if href.scheme not in {"http", "https"}:
                continue
            host = href.hostname or ""
            if host in {"amazon.com", "www.amazon.com", "amzn.to"}:
                if host != "www.amazon.com" or not link.get("data-offer") or not link.get("data-position"):
                    errors.append(f"Unverified or untracked shopping path: {path}")
                if not {"nofollow","sponsored","noopener"} <= set(link.get("rel", "").split()):
                    errors.append(f"Incomplete affiliate attributes: {path}")
                offer = link.get("data-offer", "")
                if href.path == "/s" and offer.startswith("search-") and not path.startswith("/products/"):
                    query = dict(parse_qsl(href.query)).get("k", "")
                    expected = f"https://www.amazon.com/s?k={quote_plus(query)}&tag=homemag-20"
                    if not query or href.geturl() != expected or offer != "search-" + re.sub("[^a-z0-9]+", "-", query.lower()):
                        errors.append(f"Amazon search destination mismatch: {path}")
                    searches += 1
                elif re.fullmatch("[A-Z0-9]{10}", offer) and href.geturl() == f"https://www.amazon.com/dp/{offer}?tag=homemag-20":
                    direct_ids.add(offer)
                    if not photo and path == "/products/":
                        catalog_ids[offer] += 1
                    elif not photo and path.startswith("/products/"):
                        detail_ids[offer] += 1
                else:
                    errors.append(f"Unexpected Amazon destination or product mismatch: {path}")
                if path == "/products/medify-ma-112-air-purifier/":
                    errors.append("Unconfirmed Medify offer restored")
                affiliate_count += 1
                tags = [(k, v) for k, v in parse_qsl(href.query, keep_blank_values=True) if k.lower() == "tag"]
                if href.scheme != "https" or tags != [("tag", "homemag-20")]:
                    errors.append(f"Unexpected affiliate tag or scheme: {path}")
                if "sponsored" not in link.get("rel", "").split():
                    errors.append(f"Unqualified affiliate link: {path}")
            if host == "airpurify.ing":
                destination = resolve(href.path or "/")
                if not file_for(destination).is_file():
                    errors.append(f"Broken internal link: {path} -> {destination}")
                graph[path].add(destination)
        if path.startswith("/products/") and path != "/products/":
            product_count += 1
            for item in page.schema:
                if item.get("@type") == "Product":
                    if not set(item).intersection({"review","aggregateRating","offers"}):
                        errors.append(f"Ineligible product snippet: {path}")
                    if "offers" in item:
                        errors.append(f"Unverified offer data: {path}")
                    if item.get("brand", {}).get("name") == SITE_NAME:
                        errors.append(f"Publisher incorrectly used as product brand: {path}")

    for offer in sorted(direct_ids):
        if catalog_ids[offer] != 1 or detail_ids[offer] != 1:
            errors.append(f"Expected one catalog link and one product page link for {offer}, "
                          f"found {catalog_ids[offer]} and {detail_ids[offer]}")
    reachable = set()
    pending = deque(["/"])
    while pending:
        path = pending.popleft()
        if path in reachable:
            continue
        reachable.add(path)
        pending.extend(graph.get(path, set()) - reachable)
    orphan_products = {p for p in graph if p.startswith("/products/")} - reachable
    if orphan_products:
        errors.append(f"Product pages unreachable through HTML links: {len(orphan_products)}")
    for url in sitemap:
        if urlsplit(url).path not in reachable:
            errors.append(f"Indexable page unreachable from home: {url}")
    atom = "{http://www.w3.org/2005/Atom}"
    entries = ET.parse(root / "articles/feed.xml").findall(atom + "entry")
    if not entries or any(e.findtext(atom + "id") not in sitemap for e in entries):
        errors.append("Article feed has missing or noncanonical entries")
    for entry in json.loads((root / "search-index.json").read_text()):
        if urljoin(DOMAIN, entry["url"]) not in sitemap | catalog_urls:
            errors.append(f"Search index includes a noncanonical URL: {entry['url']}")

    robots_text = (root / "robots.txt").read_text()
    robots = RobotFileParser()
    robots.parse(robots_text.splitlines())
    for bot in ["Googlebot", "Bingbot", "OAI-SearchBot", "PerplexityBot", "Claude-SearchBot", "Claude-User"]:
        for path in ["/", "/articles/", "/products/levoit-core-300-air-purifier/"]:
            if not robots.can_fetch(bot, DOMAIN + path):
                errors.append(f"Search crawler blocked: {bot} {path}")
    if set(robots.site_maps() or []) != {DOMAIN + "/sitemap.xml", DOMAIN + "/sitemap-images.xml"}:
        errors.append("Robots sitemap declarations are missing or incorrect")

    if errors:
        print("FAILED:\n" + "\n".join(sorted(set(errors))))
        return 1
    print(f"PASS: {len(sitemap)} indexable canonical pages, {product_count} reachable product pages "
          f"({noindex_count} noindex catalog entries), {guide_count} guides with model cards, "
          f"{affiliate_count} qualified affiliate links ({affiliate_count - searches} direct links to "
          f"{len(direct_ids)} distinct product IDs, {searches} searches); sitemaps, redirects, JSON-LD, "
          "internal links, search index, and search crawler access checked.")
    return 0


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    sys.exit(validate(root))
