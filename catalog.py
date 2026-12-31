"""Curated comparisons and a separate, unranked directory for legacy imports.

The editorial catalog is keyed by the exact US ASIN already present in the
export. Unknown records may be browsed, but never inherit a recommendation.
"""
import re
import guide_picks
from listing_notes import NOTES as LISTING_NOTES
from html import escape
from urllib.parse import urlsplit
from bs4 import BeautifulSoup

CSS = """
main .product-card.no-media, main .recommendation-page .recommendation-products .rec-product-card.no-media,
main .article-related-products .rec-product-card.no-media {grid-template-columns:minmax(0,1fr)}
main .product-card.no-media > * {grid-column:1; min-width:0}
main .catalog-note {font-size:.95rem; line-height:1.55; margin:0}
main [data-product-heading] {margin:1.5rem 0 .75rem; font-size:1.3rem}
main .catalog-reference {margin:1.6rem 0; overflow-wrap:anywhere}
main .catalog-reference summary {cursor:pointer; padding-block:.7rem; font-weight:600}
main .catalog-reference li {margin-block:.7rem}
main .product-card[hidden], main [data-product-heading][hidden] {display:none!important}
"""

# ASIN, familiar comparison key, product name and reference model, 4.8 ACH
# floor area (ft²), source, buyer tradeoff, specification notes, filters.
MODELS = {
    "core": ("B07VVK39F7", "Levoit Core 300-P", "Core 300", 222,
        "https://levoit.com/products/core300-p-air-purifier",
        "An 8.7-inch square footprint fits a tight corner. Leave space around the intake and measure the room before choosing it for a larger space.",
        "The timer runs from two to eight hours. Levoit lists a clean air delivery rate of 143 cubic feet per minute and a sound range of 24–54.5 dB. The lower figure reflects a quieter setting, so allow for more noise at higher airflow.",
        "timer"),
    "coway": ("B08LSC9HLS", "Coway Airmega 200M", "AP-1518R", 361,
        "https://cowaymega.com/products/airmega-200m",
        "Three manual fan speeds plus Auto and Eco modes make it easy to switch between steady airflow and sensor control. Budget for two types of replacement filter.",
        "Coway lists clean air delivery rates of 246 for smoke, 249 for dust and 277 for pollen. Its expected filter intervals differ, with six months for deodorization and twelve months for the particle filter. Check the bipolar device controls if you prefer mechanical filtration alone.",
        "sensor|indicator"),
    "vital": ("B0BGPF71Q6", "Levoit Vital 200S-P", "LAP-V201S-WUS", 388,
        "https://levoit.com/products/vital-200s-p-smart-air-purifier",
        "A washable prefilter and an extra intake make this a practical option for homes with shedding pets. Leave room to pull the prefilter out for cleaning.",
        "Levoit lists 250 cubic feet per minute of clean air delivery. An infrared dust sensor drives Auto mode. The VeSync app can schedule operation and show remaining filter life. Only the prefilter is identified here as washable. Follow the manual for the main filter.",
        "app|sensor|washable|indicator"),
    "everest": ("B0B252LDH7", "Levoit EverestAir-P", "LAP-EL551S-AUS", 549,
        "https://levoit.com/products/everestair-p-smart-air-purifier",
        "Adjustable vents let you direct the outlet away from a sofa or desk. Check that the 18.9-inch width and the path of the airflow suit your layout.",
        "Levoit lists 354 cubic feet per minute of clean air delivery. You can choose from four outlet angles. The display offers PM1.0, PM2.5 and PM10 readings, and the app shows filter life. Treat the built-in sensor as a guide to changes around the unit.",
        "app|sensor|indicator"),
    "large": ("B09BJMY8HL", "Levoit Core 600S-P", "LAP-C601S-WUS", 606,
        "https://levoit.com/products/core-600s-p-smart-air-purifier",
        "A tall, narrow body suits an open room with limited floor space. Its PM2.5 display and filter indicator help you monitor everyday operation.",
        "Levoit lists a 12.3-inch square footprint, a height of 23.6 inches and a clean air delivery rate of 391 cubic feet per minute. The published sound range is 26–55 dB. Check the sound at the speed you plan to use before committing to a bedroom placement.",
        "app|sensor|indicator"),
    "blue": ("B0BN2MGV5H", "Blueair Blue Pure 211i Max", "Blue Pure 211i Max", 674,
        "https://www.blueair.com/products/blue-pure-211i-max",
        "Four speeds, Auto and Night modes offer control in a large living area. HEPASilent combines mechanical and electrostatic filtration, which may affect your choice.",
        "Blueair lists smoke, dust and pollen clean air delivery rates of 435, 452 and 450 cubic feet per minute respectively. Its 23–53 dB range spans low and high fan speeds. The outer fabric prefilter can be washed. Check the replacement main filter separately.",
        "sensor|washable"),
}
ACCESSORIES = {
    "B0CHVML8M6": "PureZone PEAIRFIL replacement filter pack",
    "B0CF1GLSYS": "CHIVALZ HY4866 replacement filters",
    "B0055521W0": "GermGuardian Filter B replacement filter",
    "B000CQT56M": "Honeywell HRF-F1 Filter F replacement",
    "B0CHVWVJRY": "Replacement filter for Levoit LV-H133",
    "B07FJTDJQB": "Nikken KenkoAir 1 filter pack 1445",
    "B0C8BB78B8": "PU-P05 / AC201B replacement filter",
    "B09ZTMVB2V": "PUREBURG JL-AP-TB01 replacement filters",
}
# Short identifiers taken from the imported listing, never the listing's
# room size, health or performance promises.
NAMES = dict(row.split(" ", 1) for row in """
B09QZDKQLF White air purifiers, two-pack
B0C9ZV8FFD CHIVALZ air purifiers, two-pack
B0B6BQ3BSK Druiap KJ80 two-pack, black
B0BFF6WLXT Druiap KJ80 two-pack, white
B09R1HFR5S Abestorm air scrubber with UV-C
B09N91PKZP Abestorm stackable air scrubber
B08YT4TNJD Afloia purifier and humidifier
B08PCXJVFH Afloia Kilo
B0BYF188JD MELEDEN compact air purifier
B0B4ZSKPNL FULMINARE air purifier with night light
B0BRSJJW7J KOIOS USB air purifier
B0C1NGDL9P MOOKA M01
B0CSXTTYLT ZXBEER air purifier with remote
B0B9678Z4L Honeyuan air purifier, white
B0B9SN1B19 AC400 air purifier
B0CP3LHJBM Honeyuan air purifier with LCD
B0CJYC2V34 MOOKA M03
B09MM1LX4P E-300L air purifier
B0C4PBLS49 VEWIOR air purifier with night light
B0B2K6X9T9 VEWIOR air purifier with air quality light
B0CLV2N1SV Aircillin air purifiers, two-pack
B0CGPTRQR2 Airspark air purifier
B09S2W8VBB AROEVE MK04
B0852WHL15 AZEUS air purifier with UV
B08KPJCDN6 Blueair Blue Pure 511
B0BHKRHHXZ CADPXS Shield-550 air scrubber
B098C92GSK Clorox 11010 large room air purifier
B09P1TRMHL Clorox 11030 medium room air purifier
B09N5B7VW1 Clorox 11011 smart large room air purifier
B0C6RHGZNK Conair rechargeable air purifier
B0CDKHKBHD Coway Airmega 100
B077JSQR6Q Crane air purifier with UV
B0BFB54CPR Dayette AP301 air purifier
B0C7VVRSRR Dayette AP402 Wi-Fi air purifier
B0C236ZB9T FULMINARE portable air purifier
B0CNV95DJT FULMINARE air purifier with timer
B07GBL679N GermGuardian AC4825W
B0C3QQMMRJ GoveeLife Mini H7126
B000R2WEJQ Hamilton Beach TrueAir
B075ZZND8B HATHASPACE HSP001
B08XWQ5XG6 HATHASPACE HSP003
B07Z1S4SY4 Air purifier with air quality sensor
B09Q8X774X Homvana air purifier
B0CRZDS45X Hunter HP800
B0BRCXL53N Jafända JF100 tabletop air purifier
B0B461L34Z Jafända JF260 air purifier
B0BS33VXS7 Kenmore PM4030 Smart 2300e
B09S39ZJX9 KIKI PURE M1
B08BR1CR78 Levoit tabletop air purifier
B09NBXDXJW Levoit Core 200S, black
B09GTRVJQM Levoit Core Mini-P
B08L73QL1V Levoit Core 300S-P
B071D58ZY5 Levoit air purifier with optional night light
B07X25BNBR Levoit Vital 100
B08131HFSG Levoit Core P350
B0BYDD9DPL MELEDEN GL2103
B07T8ZQHN2 MIKO air purifier
B08PJQ3MWB MOOKA B-D02L air purifier
B0CKVYDF32 MOOKA M02
B0C1MPDTG7 MORENTO HY4866 air purifier
B0CMTMJ5TV MORENTO HY4866-WF Wi-Fi air purifier
B08ND7C7P4 MSA3 air purifier
B0BRQRJMWG NuWave portable air purifier
B07QPW9HL6 NuWave OxyPure
B0C1KWYZ57 Printfinish air purifier
B081D5N289 PURO²XYGEN P500i
B0C3FXZLZ5 PuroAir 400
B0998FWTHP PuroAir air purifier
B0C5Y3PHLV Raycon room air purifier
B09V1SS74T Shark Clean Sense HP102
B0CBQRTQ6D Shark NeverChange HP302
B0CRH7516X AIRJOWSET Wi-Fi air purifier
B0C52YV63X JOWSET Wi-Fi air purifier
B0BV23Z26D Tailulu air purifier
B09CPFXRLQ TCL Wi-Fi air purifier
B07C7H2MRN Tenergy Sorbi purifier and dehumidifier
B0BR8YFYSN ToLife portable air purifier
B0CF5D4BQJ ToLife air purifier with sensors
B09FJTV5L6 ULTTY CR022D tower fan and purifier
B0C6X2RDTF VEVOR air scrubber
B09WHV1NJL VEWIOR air purifier with fragrance sponge
B0CPY3N5LM VEWIOR three-speed air purifier
B01D8DAYII Winix 5500-2
""".strip().splitlines())
NAMES.update(ACCESSORIES)
NAMES.update({record[0]: record[1] for record in MODELS.values()})
BY_ID = {record[0]: key for key, record in MODELS.items()}
# Empty by default. A topic gets a commercial grid only with an explicit match.
SELECTIONS = {
    "for-bedrooms": "core vital",
    "for-small-rooms": "core",
    "for-offices": "core coway",
    "for-large-rooms": "large blue everest",
    "for-living-rooms": "vital everest blue",
    "for-pets": "vital",
    "for-pet-dander": "vital",
    "for-dust": "coway blue",
    "for-pollen": "coway blue",
    "for-smoke": "coway blue",
    "with-adjustable-fan-speeds": "coway blue",
    "with-multiple-fan-speeds": "blue coway",
    "with-timer-function": "core",
    "with-automatic-sensors": "vital everest coway",
    "with-easy-maintenance": "vital blue",
    "with-filter-replacement-indicators": "coway large",
    "with-high-cadr-ratings": "blue large",
    "with-low-noise-levels": "core blue",
    "with-night-mode": "blue",
    "with-sleep-mode": "vital large",
    "with-smart-features": "vital everest large",
    "with-wi-fi-connectivity": "vital large",
    "with-sleek-design": "everest core",
    "quiet-hepa-air-purifiers": "blue core",
    "air-purifier-buying-guide": "core vital blue",
    "a-breath-of-fresh-air-the-lowdown-on-air-purifiers": "core coway",
    "the-best-rated-bedroom-air-purifiers-on-amazon-right-now": "core vital",
    "blue-pure-211i-max-air-purifier-review-breathe-clean-and-fresh-air": "blue",
    "coway-airmega-200m-air-purifier-a-reliable-solution-for-clean-indoor-air": "coway",
    "levoit-everestair-smart-air-purifier-review": "everest",
    "what-is-the-best-air-purifier-on-the-market-today": "core vital blue",
    "is-it-worth-it-to-buy-an-air-purifier": "core coway",
}
HELD = "/products/medify-ma-112-air-purifier/"
ROUTES, ASINS, DUPLICATES, PHOTOS = {}, {}, {}, {}


def prepare(documents: dict):
    """Snapshot destinations before transforming any linked page."""
    for mapping in (ROUTES, ASINS, DUPLICATES, PHOTOS):
        mapping.clear()
    # Short editorial routes take priority over imported same-ASIN pages.
    for path in sorted(documents, key=len):
        if not re.fullmatch(r"/products/[^/]+/", path) or path == HELD:
            continue
        doc = documents[path]
        links = {m.group(1) for a in doc.select("main a[href]")
                 if urlsplit(a["href"]).hostname in {"amazon.com", "www.amazon.com"}
                 and (m := re.search(r"/(?:dp|gp/product)/([A-Z0-9]{10})\b", a["href"]))}
        if len(links) != 1:
            raise ValueError(f"Check catalog destination for {path}")
        asin = links.pop()
        ASINS[path] = asin
        if asin in ROUTES:
            DUPLICATES[path] = ROUTES[asin]
        else:
            ROUTES[asin] = path
            img = doc.select_one("figure.featured img")
            if asin in BY_ID and img and img.get("src","").startswith("/assets/"):
                PHOTOS[asin] = str(img)
    if not BY_ID.keys() <= ROUTES.keys():
        raise ValueError(f"Missing comparison products {BY_ID.keys() - ROUTES.keys()}")


def put(parent, fragment):
    parsed = BeautifulSoup(fragment, "html.parser")
    for child in list(parsed.contents):
        parent.append(child.extract())


def shopping(asin):
    if asin not in NAMES:
        return ""
    return (f'<p><a class="btn" href="https://www.amazon.com/dp/{asin}?tag=homemag-20" '
            'rel="sponsored nofollow noopener" target="_blank">View on Amazon</a></p>')


def card(asin, rec=False):
    route = escape(ROUTES[asin])
    label = escape(NAMES.get(asin, f"Catalog item {asin}"))
    info = ""
    category = "filter" if asin in ACCESSORIES else "directory"
    room = features = ""
    if asin in BY_ID:
        _, _, model, area, _, advice, _, features = MODELS[BY_ID[asin]]
        category = "comparison"
        room = "small" if area < 300 else "medium" if area < 500 else "large"
        info = (f'<p class="catalog-note rec-product-info"><strong>{area} ft² at 4.8 ACH.</strong> '
                f'{advice}</p>')
    else:
        model = ""
    photo = PHOTOS.get(asin)
    cls = "" if photo else " no-media"
    media = (f'<figure><a class="image-link" href="{route}">{photo}</a></figure>' if photo else "")
    title = f'<h3><a href="{route}">{label}</a></h3>'
    if rec:
        return (f'<article class="rec-product-card{cls}">{media}<div class="rec-product-copy">'
                f'{title}{info}{shopping(asin)}</div></article>')
    hint = "Replacement filter" if category == "filter" else "Air purifier"
    search = f"{label} {model} {asin} {hint} {features}".lower()
    action = "Compare specifications" if category == "comparison" else "Check compatibility" if category == "filter" else "View listing details"
    return (f'<article class="product-card{cls}" data-product-item data-product-search="{search}" '
            f'data-product-use-cases="{category}" data-product-rooms="{room}" data-product-features="{features}">'
            f'{media}{title}{info}<p><a class="section-link" href="{route}">{action}</a></p>'
            f'{shopping(asin)}</article>')


def catalog(doc):
    root = doc.select_one("[data-product-filter-root]")
    root.select_one(".product-grid").decompose()
    root.find_previous_sibling("p").string = (
        "Compare models using manufacturer specifications at 4.8 air changes per hour (ACH). "
        "Room and feature filters apply to these comparisons. The separate directory and replacement filters are searchable by name and listing ID.")
    root.select_one("input[data-product-search]")["placeholder"] = "Search by brand, model or listing ID"
    for selector, heading, options in [
        ("product-use-case", "Type", {"":"All listings","comparison":"Compared models","directory":"Other equipment","filter":"Replacement filters"}),
        ("product-room", "Room at 4.8 ACH", {"":"All sizes","small":"Under 300 ft²","medium":"300–499 ft²","large":"500 ft² and up"}),
        ("product-feature", "Feature", {"":"All features","timer":"Timer","app":"App control","sensor":"Particle sensor","washable":"Washable prefilter","indicator":"Filter reminder"}),
    ]:
        select = root.find(id=selector)
        select.find_previous_sibling("span").string = heading
        select.clear()
        for value, name in options.items():
            put(select, f'<option value="{value}">{name}</option>')
    root.select_one("[data-product-summary]").string = f"Showing all {len(ROUTES)} products."
    for heading, items in [
        ("Compare room coverage", list(BY_ID)),
        ("Other purifiers and air equipment", sorted(ROUTES.keys() - BY_ID.keys() - ACCESSORIES.keys(), key=lambda a: NAMES.get(a,a).lower())),
        ("Replacement filters and accessories", sorted(ACCESSORIES.keys() & ROUTES.keys(), key=NAMES.get)),
    ]:
        cards = "".join(card(a) for a in items)
        put(root, f'<h2 data-product-heading>{heading}</h2><div class="product-grid">{cards}</div>')
    refs = "".join(f'<li><a href="{path}">{NAMES[ASINS[path]]} alternate listing</a></li>' for path in DUPLICATES)
    put(root, f'<details class="catalog-reference"><summary>Other listing references</summary><ul>'
              f'<li><a href="{HELD}">Medify MA-112 identification guide</a></li>{refs}</ul></details>')


def recommendations(doc, route):
    section = doc.select_one(".recommendation-products,.article-related-products")
    slug = route.strip("/").removeprefix("hepa-air-purifiers-")
    topic = guide_picks.PICKS.get(route)
    choices = topic[1] if topic else SELECTIONS.get(slug, "").split()
    if not section and not choices:
        return
    legacy_intro = doc.select_one(".recommendation-intro")
    if legacy_intro and legacy_intro.get_text(strip=True).startswith("Use-case focused picks"):
        legacy_intro.decompose()
    if not choices:
        section.decompose()
        return
    # Curated selections are independent of whether the import found any products.
    if section is None:
        section = doc.new_tag("section", attrs={"class": "recommendation-products"})
        doc.select_one(".content-header").insert_after(section)
        put(section, '<div class="rec-product-grid"></div>')
    grid = section.select_one(".rec-product-grid")
    grid.clear()
    if topic:
        section["aria-labelledby"] = "model-choices"
        heading = doc.new_tag("h2", id="model-choices")
        heading.string = topic[0]
        grid.insert_before(heading)
    put(grid, "".join(card(MODELS[key][0], True) for key in choices))


def homepage(doc):
    section = doc.select_one(".home-products")
    section.h2.string = "Compare by room size"
    section.select_one(".section-intro").string = (
        "Measure the area of one room. These manufacturer figures use the same airflow target of 4.8 air changes per hour (ACH).")
    grid = section.select_one(".product-grid")
    grid.clear()
    put(grid, "".join(card(MODELS[key][0]) for key in ("core", "vital", "blue")))
    for cell in doc.select(".hero-metrics div"):
        if cell.span and cell.span.get_text(strip=True) == "Products":
            cell.strong.string = str(len(ROUTES))
            cell.span.string = "Listings"
def detail(doc, route):
    article = doc.select_one(".review-article")
    prose = article.select_one(".prose")
    prose.clear()
    asin = ASINS.get(route)
    title = NAMES.get(asin, "Medify MA-112 identification guide" if route == HELD else f"Listing {asin}")
    if route in DUPLICATES:
        title += " alternate listing"
    article.h1.string = title
    crumb = article.select_one("[aria-current=page]")
    if crumb:
        crumb.string = title
    photo = article.select_one("figure.featured")
    if photo:
        if asin not in PHOTOS or route in DUPLICATES:
            photo.decompose()
        else:
            if photo.a:
                photo.a.unwrap()
            photo.img["alt"] = title
    label = article.select_one(".eyebrow")
    if route == HELD:
        label.string = "Model identification"
        put(prose, '<p>Check the rating label on your unit for the exact MA-112 model and suffix. Confirm filter compatibility and included features with Medify before ordering. We could not confirm a matching retail listing for this version.</p>'
            '<p><a href="https://medifyair.com/pages/compare-units">Compare models at Medify</a></p>')
    elif route in DUPLICATES:
        label.string = "Alternate catalog entry"
        put(prose, f'<p>This listing matches the same product ID as <a href="{DUPLICATES[route]}">{NAMES[asin]}</a>. Use that page for current model notes.</p>')
    elif asin in BY_ID:
        key = BY_ID[asin]
        _, name, model, area, url, advice, notes, _ = MODELS[key]
        label.string = "Specification guide"
        other = {"core":"coway","coway":"vital","vital":"coway","everest":"large","large":"blue","blue":"large"}[key]
        oid, oname, _, osize, *_ = MODELS[other]
        put(prose, f'<p>{advice}</p><h2>Will it fit your room?</h2>'
            f'<p>The manufacturer lists <strong>{area} ft² at 4.8 air changes per hour (ACH)</strong>. '
            'Multiply room length by width in feet and compare that result with this figure. High ceilings and open doorways can change the airflow you need.</p>'
            f'<h2>What to check before buying</h2><p>{notes}</p>'
            f'<p>Match the listing to model <strong>{model}</strong>. These figures come from the <a href="{url}">{name} manufacturer specifications</a>. '
            'Check the filter supplied with the exact version you select.</p>'
            f'{shopping(asin)}<p>Compare with <a href="{ROUTES[oid]}">{oname}</a> at {osize} ft² using the same air change rate.</p>')
    elif asin in LISTING_NOTES:
        label.string = "Model details"
        summary, source = LISTING_NOTES[asin]
        put(prose, f'<p>{escape(summary)}</p>{shopping(asin)}'
            f'<h2>Check the exact version</h2><p>Match Amazon listing ID <strong>{asin}</strong> to the '
            f'<a href="{escape(source)}">{escape(title)} manufacturer specifications</a>. Bundles and spare filters can vary.</p>'
            '<p>Compare with <a href="/products/">other purifiers and room sizes</a>.</p>')
    elif asin in ACCESSORIES:
        label.string = "Replacement filter"
        put(prose, f'<p>This listing is for a replacement filter. Match the model number on your purifier and the part code printed on the old filter to the seller’s compatibility list. Check the pack count and whether a prefilter is included.</p>'
            f'<p>Amazon listing ID <strong>{asin}</strong></p>{shopping(asin)}')
    else:
        label.string = "Directory listing"
        note = ""
        if asin=="B07QPW9HL6":
            note = ('<p>NuWave offers several OxyPure bundles. Compare the number of spare filters in the box and check the exact model against the '
                    '<a href="https://www.nuwavenow.com/products/oxypure-smart-air-purifier">NuWave OxyPure specifications</a>.</p>')
        put(prose, f'<p>Use Amazon listing ID <strong>{asin}</strong> to check the selected version of {title}. We have not verified performance for this listing.</p>{note}'
            '<p>Look up the model number, room coverage at a stated air change rate and compatible replacement filter before ordering.</p>'
            f'{shopping(asin)}<p><a href="/products/">Compare models with published coverage figures</a></p>')


def update_dom(doc, route: str):
    """Update each page once. Root templates may also emit aliases."""
    canonical = doc.select_one('link[rel="canonical"]')
    target = urlsplit(canonical.get("href","")).path if canonical else route
    if route == "/":
        homepage(doc)
    elif route == "/products/":
        catalog(doc)
    elif target in ASINS or target == HELD:
        if route != target:
            doc.main.clear()
            name = NAMES.get(ASINS.get(target), "Medify MA-112 identification guide")
            put(doc.main, f'<article class="page-article"><h1>{name}</h1><p><a href="{target}">Open the current model page</a></p></article>')
        else:
            detail(doc, target)
    else:
        recommendations(doc, route)
    if route == "/iqair-healthpro-plus-vs-alen-breathesmart-75i/":
        widget = doc.select_one(f'.prose > ul li a[href="{HELD}"]')
        if widget:
            widget.find_parent("ul").decompose()
    # The old comparison widget used the same short code as the held SKU.
    for a in doc.select('main a[href*="amzn.to/47WJKGc"]'):
        a.decompose()
