# Air Purifying publishing guide

The GitHub repository contains the rendered static site. Cloudflare Pages uses the repository root and an advanced-mode Worker. Preview branches get a different click dataset and noindex responses. The canonical host is `airpurify.ing`.

## Build and verify

Use a virtual environment with the pinned Python dependencies, Node 22+ and, for browser checks, Playwright and Chrome. The importer requires the original WordPress backup at the configured path and reuses local uploads. Keep the backup private. Start from a clean checkout. Use a new empty preview folder for each new build.

```sh
python3 -m pip install -r requirements.txt
python3 build_site.py --output-dir /tmp/airpurify-preview --uploads-dir "$PWD/assets/uploads"
python3 validate_site.py /tmp/airpurify-preview
python3 -m pip install playwright
python3 browser_checks.py /tmp/airpurify-preview --channel chrome
```

Generate the checked-in export with `python3 build_site.py`, then run `python3 validate_site.py`, `node edge_checks.mjs` and `python3 browser_checks.py . --channel chrome` before pushing a preview branch. Inspect the diff, the Pages preview, critical redirects and the live deployment. Roll back to the previous Cloudflare deployment if necessary and reconcile Git before another release.

The build imports content in `build_site.py`, applies edited material in `editorial.py`, curated models in `catalog.py`, publisher notices in `publisher.py` and navigation in `ui.py`. The postprocessor `publish_site.py` synchronizes metadata, search, sitemaps, feed and the Worker. Maintain these sources instead of editing exported pages or the generated Worker. Update the editorial revision date on substantive content releases and preserve unchanged publication dates. Verify a model’s US variant, listing ID, evidence and image rights before adding it. Keep the tag `homemag-20`. Hold unverified offers, including Medify MA-112.

For new comparisons, add the exact page path to `guide_picks.PICKS` with a heading and a reason for each model. Use model keys from `catalog.MODELS`. Specialist comparisons with manufacturer links belong in `guide_picks.EQUIPMENT`. The site validator checks every recommendation guide and article for cards, and the browser checks verify visible destinations.

## Product photography

Keep the photo order in `product_photos.py` and the Coway editorial photo sources in `coway-press.json`. Check the model, color, region and rights before adding a view. Keep the unmodified file in `assets/models/`. The two Coway launch galleries are served from this site and displayed by the separate announcements Worker. Keep the filenames in sync.

`storefront.py` uses each existing Amazon button as the source for its photo link. Keep gallery controls outside the link. Product pages without a suitable image retain a text action. Preserve the `home-latest` section for news insertion. Update the shared private inventory after page, asset or placement changes. Its audit counts both photo links and buttons. A placement total is independent of actual human clicks.

## Click counts

Each Amazon link opens directly. A separate POST to `/events/affiliate` must match a published page, model or labeled search and placement. Browser settings and privacy signals can suppress counts. Only US traffic is eligible by default. Page requests with missing country data use the opt-in path. Counts are approximate and do not represent unique shoppers, purchases or commissions.

Preview events use `airpurify_preview`. Production events use `airpurify_clicks`. A dataset first appears on an accepted write. Use an approved Cloudflare account with analytics read access and the [Analytics Engine SQL API](https://developers.cloudflare.com/analytics/analytics-engine/sql-api/). Never save credentials here.

```sql
SELECT blob1 AS page, blob2 AS product, blob3 AS placement,
       SUM(_sample_interval * double1) AS clicks
FROM airpurify_clicks
WHERE blob4 = 'live' AND timestamp >= NOW() - INTERVAL '28' DAY
GROUP BY page, product, placement
ORDER BY clicks DESC
LIMIT 100
```

Compare outcomes over matching dates with Search Console. Keep Amazon order and commission figures at the shared tracking-ID level. The browser test intercepts all Amazon and analytics requests, including when reading deployed pages.
