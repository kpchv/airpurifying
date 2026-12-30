// The builder emits only routes, placements and assets present in this export.
const canonical = 'airpurify.ing';
const aliases = new Set(['www.airpurify.ing', 'airpurifying.pages.dev']);
const redirects = /* ROUTES */ {};
const assets = new Set(/* ASSETS */ []);
const placements = /* OFFERS */ {};
const missing = /* NOT_FOUND */ '';
const own = (map, key) => Object.hasOwn(map, key);
const privateMode = request => request.headers.get('Sec-GPC') === '1' || request.headers.get('DNT') === '1';

async function count(request, url, env) {
  const end = status => new Response(null, {status, headers: {'cache-control':'no-store'}});
  if (request.method !== 'POST') return end(405);
  if (request.headers.get('Origin') !== url.origin ||
      ![null, 'same-origin'].includes(request.headers.get('Sec-Fetch-Site'))) return end(403);
  const bytes = Number(request.headers.get('Content-Length'));
  if (!Number.isInteger(bytes) || bytes < 1 || bytes > 520 ||
      request.headers.get('Content-Type') !== 'application/json') return end(400);
  const {page, product, placement, choice} = await request.json().catch(() => null) || {};
  if (![page, product, placement, choice].every(value => typeof value === 'string') ||
      !['default','allow'].includes(choice) || !own(placements, page) ||
      !placements[page].includes(product + '/' + placement)) return end(400);
  if (privateMode(request) || (choice !== 'allow' && request.cf?.country !== 'US')) return end(204);
  if (!env.CLICKS) return end(503);
  // Never send cookies, referrers, IPs, browser identifiers or free text to the dataset.
  const source = url.hostname === canonical ? 'live' : 'preview';
  env.CLICKS.writeDataPoint({indexes:[page], blobs:[page, product, placement, source], doubles:[1]});
  return end(204);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const production = url.hostname === canonical || aliases.has(url.hostname);
    let redirect = false;
    if (production && (url.hostname !== canonical || url.protocol !== 'https:')) {
      url.host = canonical;
      url.protocol = 'https:';
      redirect = true;
    }
    if (url.pathname.endsWith('/index.html')) {
      url.pathname = url.pathname.slice(0, -10);
      redirect = true;
    }
    if (own(redirects, url.pathname)) {
      url.pathname = redirects[url.pathname];
      redirect = true;
    } else if (url.pathname.startsWith('/reviews/') && assets.has(url.pathname.replace('/reviews/', '/products/').replace(/\/?$/, '/'))) {
      url.pathname = url.pathname.replace('/reviews/', '/products/').replace(/\/?$/, '/');
      redirect = true;
    } else if (assets.has(url.pathname + '/')) {
      url.pathname += '/';
      redirect = true;
    }
    if (redirect) return Response.redirect(url, 301);
    if (url.pathname === '/events/affiliate') return count(request, url, env);
    if (!assets.has(url.pathname)) {
      return new Response(request.method === 'HEAD' ? null : missing, {status:404,headers:{
        'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store','X-Robots-Tag':'noindex',
        'Content-Security-Policy':"default-src 'self'; base-uri 'none'; frame-ancestors 'self'; object-src 'none'; img-src 'self' data:; style-src 'self' 'unsafe-inline'",
        'X-Content-Type-Options':'nosniff'
      }});
    }
    const result = await env.ASSETS.fetch(request);
    if (production) {
      if (result.status !== 200 || !result.headers.get('Content-Type')?.includes('text/html')) return result;
      const response = new Response(result.body, result);
      response.headers.set('Cache-Control', 'private, no-store');
      response.headers.delete('ETag');
      if (request.cf?.country !== 'US' || privateMode(request)) return response;
      return new HTMLRewriter().on('body', {element(node) {
        node.setAttribute('data-counts-default', '');
      }}).transform(response);
    }
    const output = new Response(result.body, result);
    output.headers.set('X-Robots-Tag','noindex');
    return output;
  }
};
