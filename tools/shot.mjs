// node tools/shot.mjs имя "sun=.7&dist=300" [ШxВ] ... — кадры игры в docs/shots (или OUT=)
import { chromium } from 'playwright';
import { createServer } from 'vite';
const out = process.env.OUT || 'docs/shots', a = process.argv.slice(2), jobs = [];
for (let i = 0; i < a.length;) { const j = { n: a[i++], q: a[i++], w: 1280, h: 720 }; if (/^\d+x\d+$/.test(a[i] || '')) [j.w, j.h] = a[i++].split('x').map(Number); jobs.push(j); }
const srv = await createServer({ server: { port: 0 }, logLevel: 'error' }); await srv.listen(); const url = srv.resolvedUrls.local[0];
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
await Promise.all([0, 1, 2].map(async () => { let j; while ((j = jobs.shift())) {
  const p = await b.newPage({ viewport: { width: j.w, height: j.h } }), t = Date.now(); const log = [];
  p.on('console', (m) => ['error', 'warning'].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text()) && log.push(m.text().slice(0, 1500))); p.on('pageerror', (e) => log.push('EXC ' + e.stack.slice(0, 900)));
  await p.goto(`${url}?shot=${j.n}&${j.q}`); await p.waitForFunction('window.__ready', undefined, { timeout: 240000 }).catch(() => log.push('не дождался кадра'));
  await p.screenshot({ path: `${out}/${j.n}.jpg`, quality: 82, type: 'jpeg' }).catch((e) => log.push(e.message.slice(0, 200)));
  console.log(j.n, ((Date.now() - t) / 1000).toFixed(0) + 'с', JSON.stringify(await p.evaluate('window.__info')), [...new Set(log)].slice(0, 4).join('\n')); await p.close(); } }));
await b.close(); await srv.close(); process.exit(0);
