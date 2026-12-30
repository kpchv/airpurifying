import {readFile} from 'node:fs/promises';
import {strict as assert} from 'node:assert';
const js=await readFile(new URL('_worker.js', import.meta.url));
const {default:worker}=await import('data:text/javascript;base64,'+js.toString('base64'));
const results=[];
const env={ASSETS:{fetch:async r=>new Response('<body></body>',{headers:{'content-type':r.url.endsWith('/')?'text/html':'text/plain'}})},
  CLICKS:{writeDataPoint:p=>results.push(p)}};
const site='https://airpurify.ing';
async function test(url,config={},country) {
  const request=new Request(new URL(url,site),config);
  Object.defineProperty(request,'cf',{value:{country}});
  return worker.fetch(request,env);
}
for (const path of ['/', '/products/','/articles/','/search-index.json','/sitemap.xml','/assets/site.js','/assets/styles.css','/assets/air-purifying-logo.svg','/robots.txt']) {
  assert.equal((await test(path)).status,200,path);
}
for (const path of ['/build_site.py','/wrangler.toml','/README.md','/build-report.json','/not-a-page/','/.git/config','/_worker.js','/assets/uploads/wc-logs/']) {
  assert.equal((await test(path)).status,404,path);
}
for (const [path,correct] of [
  ['https://www.airpurify.ing/products?q=lamp','/products/?q=lamp'],
  ['https://airpurifying.pages.dev/blog/','/articles/'],
  ['/sitemap_index.xml','/sitemap.xml'],
  ['/assets/uploads/2024/01/airpurifying-systems-logo.svg','/assets/air-purifying-logo.svg'],
  ['/index.html','/'],
  ['/product/levoit-core-300-air-purifier/','/products/levoit-core-300-air-purifier/'],
  ['/reviews/levoit-core-300-air-purifier','/products/levoit-core-300-air-purifier/'],
]) {
  const res=await test(path);
  assert.equal(res.status,301);
  assert.equal(res.headers.get('Location'),site+correct);
}
assert.equal((await test('https://preview.airpurifying.pages.dev/')).headers.get('X-Robots-Tag'),'noindex');
const event='/events/affiliate';
const data={page:'/',product:'B07VVK39F7',placement:'home',choice:'default'};
function post(headers={},changes={},country='US') {
  const body=JSON.stringify({...data,...changes});
  return test(event,{method:'POST',body,headers:{'content-length':String(body.length),'content-type':'application/json',origin:site,...headers}},country);
}
assert.equal((await test(event)).status,405);
assert.equal((await post({origin:'https://example.com'})).status,403);
assert.equal((await post({}, {product:'unknown'})).status,400);
assert.equal((await post({'Sec-GPC':'1'})).status,204);
assert.equal((await post({DNT:'1'},{choice:'allow'})).status,204);
assert.equal((await post({},{},'GB')).status,204);
assert.equal(results.length,0);
assert.equal((await post()).status,204);
assert.equal((await post({},{choice:'allow'},'GB')).status,204);
assert.equal(results.length,2);
assert.deepEqual(results[0].blobs,['/','B07VVK39F7','home','live']);
console.log('PASS page and asset routing, production redirects, previews, 404s, event validation, opt-out and privacy signals.');
