"""Static publisher information, purchase notices and local browser controls."""
from bs4 import BeautifulSoup

SITE_NAME = 'Air Purifying'
STATEMENT = 'As an Amazon Associate I earn from qualifying purchases.'
EMAIL = '<a href="mailto:mail@airpurify.ing">mail@airpurify.ing</a>'
PREFERENCES = '<a href="/opt-out-preferences/">Change click preferences</a>'
CHOICES = """
<h2>Amazon link counts</h2>
<p>Choose whether to contribute to our counts of Amazon links opened from this site. This choice applies to this browser and does not change where a link takes you or what Amazon does on its site.</p>
<p data-counts-status role="status">No counts are sent when JavaScript is disabled.</p>
<div hidden data-counts-options><button type="button" class="btn" value="deny">Turn off click counts</button>
<button type="button" class="btn ghost" value="allow">Allow click counts</button></div>
<p>We save your choice in local storage on this device. Clearing site data restores the default. By default, only US visits are eligible for counting. We honor Global Privacy Control and Do Not Track even if you previously chose to allow counts.</p>
<p>For details on hosting, processing and other requests, see our <a href="/privacy-policy/">privacy notice</a>.</p>"""
STORAGE = f"""
<p>Our page search, room comparisons and product filters run in your browser. The site does not need an account or advertising cookie to show its guides.</p>
<h2>Local settings</h2>
<p>When you choose a click preference, we store only “allow” or “deny” under <code>airpurify-counts</code> in this browser until you change it or clear site data. We do not set a visitor identifier for click counts. {PREFERENCES}.</p>
<h2>Other services</h2>
<p>Cloudflare may use <a href="https://developers.cloudflare.com/fundamentals/reference/policies-compliances/cloudflare-cookies/">security cookies</a> when protecting this website. The sites you open, including Amazon, have their own cookie settings. You can review or clear stored data in your browser.</p>"""
PRIVACY = f"""
<p>We run {SITE_NAME} (airpurify.ing) from Bulgaria. For privacy questions or requests, email {EMAIL}.</p>
<h2>Browsing, security and email</h2>
<p>Cloudflare delivers the site and processes connection information such as IP addresses, request headers and the page requested to deliver and protect the service. See <a href="https://www.cloudflare.com/privacypolicy/">Cloudflare’s privacy information</a>. Search and filter matching run on your device. If you email us, we use the address and message to answer you and handle corrections. Please leave medical details and order information out of messages.</p>
<h2>Affiliate links and choices</h2>
<p>{STATEMENT} Amazon and other websites process requests under their own privacy policies when you follow a link. Amazon links include our publisher tag. Amazon may use cookies or similar technology to attribute a purchase. See the Privacy Notice in the footer of Amazon’s website and our <a href="/disclaimer/">affiliate disclosure</a>.</p>
<p>We use Cloudflare Analytics Engine to count eligible Amazon link activations. Records include the page path, product or search label, link position, site environment and time. The event dataset has no visitor ID, IP address, personal search text or referral URL. These counts help us evaluate placement and product interest. We also store daily totals by page, product and placement in Cloudflare D1 for up to 90 days. These totals have no visitor identifiers. Cloudflare <a href="https://developers.cloudflare.com/analytics/analytics-engine/limits/">retains Analytics Engine events for three months</a>.</p>
<p>Default counting is limited to US visits. Elsewhere we request your permission for these optional counts. We respect Global Privacy Control and Do Not Track. You can withdraw permission or turn counts off at any time. {PREFERENCES}. The choice is stored only on this device until changed or cleared.</p>
<h2>Processing and your rights</h2>
<p>We rely on our interest in running and securing this website and responding to inquiries, and on consent for optional counts where required. We keep correspondence as needed to address the request or meet applicable obligations. Our hosting and email providers may process information outside your country.</p>
<p>Contact us about access, correction, deletion, objection, restriction or portability. Rights depend on your location. You may also contact your local data protection authority. See <a href="https://commission.europa.eu/law/law-topic/data-protection/information-individuals_en">EU data protection information</a>.</p>"""
PAGES = {
    '/disclaimer/': ('Affiliate disclosure and review method', f"""
<p>{STATEMENT} If you buy through a marked link to Amazon, we may receive a commission. Your purchase is made with the retailer. It sets the price and handles fulfilment, returns and warranties.</p>
<h2>How we compare products</h2>
<p>Our comparison cards use published manufacturer specifications. We compare room sizes at the same air change rate where possible and explain limitations such as noise, filter maintenance and model differences. The directory also includes listings without verified performance data. A directory entry is not an endorsement.</p>
<p>Unless a guide describes a hands-on test and its method, it is based on research. Check the exact model and included filter before ordering. Prices and stock can change. See our <a href="/terms-and-conditions/">terms</a> and <a href="/privacy-policy/">privacy notice</a>.</p>
<h2>Corrections</h2><p>Send the page, model number and a link to the source to {EMAIL} so we can investigate a discrepancy.</p>"""),
    '/contact/': (f'Contact {SITE_NAME}', f"""
<p>For a correction, a privacy request or a question about a guide, email {EMAIL}. The link opens your email app.</p>
<h2>Report a model change</h2><p>Include the page address, product model and a link to a current manufacturer document if you have one. Leave out personal health details and order numbers.</p>
<p>For shipping, returns and warranty issues, contact the retailer or manufacturer directly. Read <a href="/disclaimer/">how we compare products and earn commissions</a>.</p>"""),
    '/terms-and-conditions/': ('Terms of use', f"""
<p>{SITE_NAME} publishes general product research and buying guides. Specifications and available models change. Check the manufacturer’s current instructions before selecting, installing or maintaining equipment.</p>
<h2>Scope of the guides</h2>
<p>For medical questions, seek advice from a qualified health professional. Consult a qualified building or ventilation specialist for facility requirements. Product descriptions do not establish that equipment meets a specific health or building standard.</p>
<h2>Retail purchases</h2>
<p>We link to independent retailers. Any purchase, delivery, return or warranty is handled under the retailer’s or manufacturer’s terms. See our <a href="/disclaimer/">affiliate disclosure</a> and <a href="/privacy-policy/">privacy notice</a>.</p><p>Send questions or corrections to {EMAIL}.</p>"""),
    '/privacy-policy/': ('Privacy notice', PRIVACY),
    '/opt-out-preferences/': ('Privacy choices', CHOICES),
}
for region, name in [('ca','Canada'),('uk','United Kingdom'),('eu','European Union'),('us','United States')]:
    if region != 'us':
        PAGES[f'/cookie-policy-{region}/'] = (f'Cookies and browser storage ({name})', STORAGE)
    PAGES[f'/privacy-statement-{region}/'] = (f'Privacy information ({name})',
        f'<p>The <a href="/privacy-policy/">{SITE_NAME} privacy notice</a> explains our use of data, service providers, retention and available choices for readers in the {name} and elsewhere.</p>'.replace('the Canada','Canada') +
        f'<p>Email {EMAIL} to make a privacy request. Review or change your setting below.</p>' + CHOICES)
REGIONAL = {r for r in PAGES if r.startswith(('/cookie-policy-', '/privacy-statement-'))}

def fragment(html):
    return BeautifulSoup(html, 'html.parser')

def apply(doc, route):
    if route in PAGES:
        title, html = PAGES[route]
        doc.h1.string = title
        content = doc.select_one('main .prose')
        content.clear()
        content.append(fragment(html))
        if route in REGIONAL:
            doc.select_one('meta[name="robots"]')['content'] = 'noindex,follow'
    if route == '/privacy-policy/':
        links = ' · '.join(f'<a href="{r}">{PAGES[r][0]}</a>' for r in sorted(REGIONAL))
        doc.select_one('main .prose').append(fragment('<h2>Regional information</h2><p>'+links+'</p>'))
    footer = doc.select_one('footer .footer-grid')
    if footer:
        footer.clear()
        footer.append(fragment(f"""<p>{SITE_NAME} · Air purifier guides and comparisons</p>
<p>{STATEMENT}</p>
<nav aria-label="Site information"><a href="/air-purifier-buying-guide/">Buying guide</a> · <a href="/articles/feed.xml">Article feed</a> · <a href="/contact/">Contact</a> · <a href="/disclaimer/">Disclosure and method</a> · <a href="/privacy-policy/">Privacy</a> · <a href="/opt-out-preferences/">Privacy choices</a> · <a href="/terms-and-conditions/">Terms</a></nav>"""))
    for notice in doc.select('.affiliate-notice'):
        notice.decompose()
    if not doc.select_one('main a[data-offer]'):
        return
    doc.main.insert(0, fragment(f'<p class="affiliate-notice">{STATEMENT} <a href="/disclaimer/">How we compare products</a> · <a href="/opt-out-preferences/">Privacy choices</a></p>'))
    for a in doc.select('main a[data-offer]'):
        if a.img:
            a.unwrap()
        else:
            a['aria-label'] = a.get_text(' ',strip=True) + ' (paid link)'
            if not a.select_one('.paid-link'):
                a.append(fragment(' <small class="paid-link">(paid link)</small>'))
