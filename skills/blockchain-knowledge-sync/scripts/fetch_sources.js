const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const DEFAULT_STATE = path.join(__dirname, '..', 'last_state.json');
const DEFAULT_OUT = process.cwd();

// Parse args: --state <path> --output <dir>
function parseArgs() {
  const argv = process.argv.slice(2);
  const args = { state: DEFAULT_STATE, output: DEFAULT_OUT };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--state' && argv[i + 1]) args.state = argv[i + 1];
    if (argv[i] === '--output' && argv[i + 1]) args.output = argv[i + 1];
  }
  return args;
}

async function launchBrowser() {
  return chromium.launch({
    channel: 'msedge',
    headless: true,
    args: ['--no-sandbox', '--disable-blink-features=AutomationControlled'],
  });
}

async function newPage(browser) {
  const ctx = await browser.newContext({
    userAgent:
      'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    locale: 'zh-CN',
  });
  await ctx.addInitScript(() => {
    Object.defineProperty(navigator, 'webdriver', { get: () => false });
  });
  return ctx.newPage();
}

async function gotoPage(page, url, wait = 2000) {
  try {
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
  } catch (_) {}
  await page.waitForTimeout(wait);
}

function normalizeTitle(t) {
  return (t || '')
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .replace(/[^a-z0-9\u4e00-\u9fff]/g, '')
    .trim();
}

// Cross-source dedup: keep one entry per normalized title
function dedupByTitle(articles) {
  const seen = new Map();
  const priority = ['OKX', 'TokenPocket', 'TokenIM', 'Bitget', 'Bybit', 'Binance', 'Bitpie'];
  for (const a of articles) {
    const key = normalizeTitle(a.title);
    if (!key) continue;
    if (!seen.has(key)) {
      seen.set(key, a);
      continue;
    }
    const prev = seen.get(key);
    const prevP = priority.indexOf(prev.source);
    const curP = priority.indexOf(a.source);
    if (curP < prevP || prevP === -1) seen.set(key, a);
  }
  return Array.from(seen.values());
}

// OKX: 4 pages, parse #appState JSON
async function fetchOkx(browser) {
  const page = await newPage(browser);
  const items = [];
  for (let p = 1; p <= 4; p++) {
    const url =
      p === 1
        ? 'https://www.okx.com/zh-hans/learn/category/blockchain-course'
        : `https://www.okx.com/zh-hans/learn/category/blockchain-course/page/${p}`;
    await gotoPage(page, url);
    try {
      const rows = await page.evaluate(() => {
        const el = document.getElementById('appState');
        if (!el) return [];
        const data = JSON.parse(el.textContent);
        const posts = data?.appContext?.serverSideProps?.posts?.rows || [];
        return posts.map((r) => ({ title: r.title, slug: r.slug }));
      });
      items.push(...rows);
    } catch (_) {}
  }
  await page.close();
  return items.map((r) => ({
    source: 'OKX',
    title: r.title,
    url: `https://www.okx.com/zh-hans/learn/${r.slug}`,
  }));
}

// TokenPocket: site-index JSON via browser fetch (bypasses GitBook CDN block)
async function fetchTokenPocket(browser) {
  const page = await newPage(browser);
  await gotoPage(page, 'https://help.tokenpocket.pro/en/blockchain-basics/what-is-blockchain', 3000);
  const data = await page.evaluate(async () => {
    const r = await fetch('https://help.tokenpocket.pro/en/~gitbook/site-index', {
      headers: { Accept: 'application/json' },
    });
    if (!r.ok) return null;
    return r.json();
  });
  await page.close();
  if (!data) throw new Error('site-index fetch failed');
  const pages = (data.pages || []).filter((p) => {
    const pathname = p.pathname || '';
    return (
      pathname.startsWith('/en/blockchain-basics/') ||
      pathname.startsWith('/en/security-knowledge/')
    );
  });
  return pages.map((p) => ({
    source: 'TokenPocket',
    title: p.title || p.pathname,
    url: `https://help.tokenpocket.pro${p.pathname}`,
  }));
}

// TokenIM: Zendesk API via browser fetch
async function fetchTokenIm(browser) {
  const page = await newPage(browser);
  await gotoPage(
    page,
    'https://support.token.im/hc/zh-cn/categories/360000923793',
    3000
  );
  const ids = [
    360034721614, 360034721994, 900000089886, 44508115324185,
    40175482193433, 360034722654, 900001688166, 900000089906,
    360021422094, 22673387009689, 12300003943065, 12300397509273,
    12171824296089, 12171067128601, 12136804579865, 12173032454681,
    12114395979289, 12033924875161, 12027609699353, 12021116841241,
    360039447354, 360003124553, 360004489934, 12301154760089,
    56580188819609, 58667420205465, 58079039507865, 55653169141401,
    54797657495833, 54024516109593, 54023929526681, 51128864341145,
    50293017289881, 49470436022041, 47926941164185, 39429644852249,
    37321215580057, 36055702491673, 36702982047257, 27669064968729,
    26120309524377, 10873638306969, 10871904197529, 20995734137369,
    900002421483, 900002410563,
  ];
  const results = [];
  for (const id of ids) {
    try {
      const info = await page.evaluate(async (aid) => {
        const r = await fetch(
          `https://support.token.im/api/v2/help_center/articles/${aid}.json`,
          { headers: { Accept: 'application/json' } }
        );
        if (!r.ok) return null;
        const d = await r.json();
        return {
          title: d.article?.title,
          url: d.article?.html_url,
        };
      }, id);
      if (info?.title) results.push({ source: 'TokenIM', ...info });
    } catch (_) {}
  }
  await page.close();
  return results;
}

// Bybit: course page links
async function fetchBybit(browser) {
  const page = await newPage(browser);
  await gotoPage(
    page,
    'https://www.bybit.com/zh-TW/learn/course/crypto-basics',
    3000
  );
  const links = await page.evaluate(() => {
    const out = [];
    document.querySelectorAll('a[href*="/zh-TW/learn/"]').forEach((a) => {
      const text = a.textContent.trim();
      const href = a.href;
      if (text && text.length > 3 && href.includes('/learn/')) {
        out.push({ title: text.substring(0, 120), url: href });
      }
    });
    return out;
  });
  await page.close();
  return links.map((l) => ({ source: 'Bybit', ...l }));
}

// Bitget: 9 pages, __NEXT_DATA__
async function fetchBitget(browser) {
  const page = await newPage(browser);
  const items = [];
  for (let p = 1; p <= 9; p++) {
    const url = `https://web3.bitget.com/en/academy/category/beginners-guides/${p}`;
    await gotoPage(page, url);
    try {
      const rows = await page.evaluate(() => {
        const html = document.documentElement.outerHTML;
        const m = html.match(/__NEXT_DATA__[^>]*>(.*?)<\/script>/s);
        if (!m) return [];
        const data = JSON.parse(m[1]);
        return data?.props?.pageProps?.listData?.items || [];
      });
      items.push(...rows);
    } catch (_) {}
  }
  await page.close();
  return items.map((r) => ({
    source: 'Bitget',
    title: r.title,
    url: `https://web3.bitget.com/en/academy/${r.id}`,
  }));
}

// Binance Developer Academy
async function fetchBinance(browser) {
  const page = await newPage(browser);
  await gotoPage(
    page,
    'https://www.binance.com/en/academy/developer-academy',
    3000
  );
  const links = await page.evaluate(() => {
    const seen = new Set();
    const out = [];
    document.querySelectorAll('a[href*="/en/academy/articles/"]').forEach((a) => {
      const text = a.textContent.trim().split('\n')[0].trim();
      const href = a.href;
      if (text && text.length > 5 && !seen.has(href)) {
        seen.add(href);
        out.push({ title: text.substring(0, 120), url: href });
      }
    });
    return out;
  });
  await page.close();
  return links.map((l) => ({ source: 'Binance', ...l }));
}

// Bitpie: category + section pages
async function fetchBitpie(browser) {
  const page = await newPage(browser);
  await gotoPage(
    page,
    'https://bitpie.zendesk.com/hc/zh-cn/categories/360000578855',
    3000
  );
  const sections = await page.evaluate(() => {
    const out = [];
    document.querySelectorAll('.section-tree .section-tree-title a').forEach((a) => {
      out.push({ title: a.textContent.trim(), url: a.href });
    });
    return out;
  });
  const items = [];
  for (const s of sections) {
    await gotoPage(page, s.url, 2000);
    try {
      const arts = await page.evaluate(() => {
        const out = [];
        document
          .querySelectorAll('.article-list .article-list-link')
          .forEach((a) =>
            out.push({ title: a.textContent.trim(), url: a.href })
          );
        return out;
      });
      items.push(...arts);
    } catch (_) {}
  }
  await page.close();
  return items.map((l) => ({ source: 'Bitpie', ...l }));
}

async function main() {
  const args = parseArgs();
  const browser = await launchBrowser();
  const sources = [
    { name: 'OKX', fn: () => fetchOkx(browser) },
    { name: 'TokenPocket', fn: () => fetchTokenPocket(browser) },
    { name: 'TokenIM', fn: () => fetchTokenIm(browser) },
    { name: 'Bybit', fn: () => fetchBybit(browser) },
    { name: 'Bitget', fn: () => fetchBitget(browser) },
    { name: 'Binance', fn: () => fetchBinance(browser) },
    { name: 'Bitpie', fn: () => fetchBitpie(browser) },
  ];

  const all = [];
  const failures = [];
  for (const s of sources) {
    try {
      const items = await s.fn();
      all.push(...items);
      console.log(`OK ${s.name}: ${items.length} articles`);
    } catch (e) {
      failures.push({ source: s.name, error: e.message || 'unknown' });
      console.error(`FAIL ${s.name}: ${e.message}`);
    }
  }
  await browser.close();

  const deduped = dedupByTitle(all);

  // Load previous state
  let previous = {};
  try {
    previous = JSON.parse(fs.readFileSync(args.state, 'utf8'));
  } catch (_) {}
  const prevUrls = new Set(Object.keys(previous.articles || {}));

  const now = new Date().toISOString();
  const seen = {};
  const newArticles = [];
  for (const a of deduped) {
    if (!seen[a.url]) seen[a.url] = { title: a.title, source: a.source, firstSeen: now };
    if (!prevUrls.has(a.url)) {
      newArticles.push(a);
    }
  }

  // Save state
  const state = {
    lastRun: now,
    articleCount: deduped.length,
    articles: seen,
  };
  fs.mkdirSync(args.output, { recursive: true });
  fs.writeFileSync(args.state, JSON.stringify(state, null, 2), 'utf8');
  fs.writeFileSync(
    path.join(args.output, 'sources_latest.json'),
    JSON.stringify(deduped, null, 2),
    'utf8'
  );

  // Build report markdown
  const date = now.slice(0, 10);
  const lines = [];
  lines.push(`# 区块链知识库更新报告 ${date}`);
  lines.push('');
  lines.push(`- 抓取时间：${now}`);
  lines.push(`- 抓取总数：${deduped.length} 篇（跨源去重后）`);
  lines.push(`- 本轮新增：${newArticles.length} 篇`);
  lines.push(`- 抓取失败来源：${failures.length ? failures.map((f) => f.source).join('、') : '无'}`);
  lines.push('');
  if (failures.length) {
    lines.push('## 抓取失败来源');
    lines.push('');
    lines.push('| 来源 | 原因 |');
    lines.push('|---|---|');
    for (const f of failures) lines.push(`| ${f.source} | ${f.error} |`);
    lines.push('');
  }
  lines.push('## 本轮新增文章');
  lines.push('');
  if (!newArticles.length) {
    lines.push('无新增文章。');
  } else {
    lines.push('| 文章标题 | 来源 | 链接 |');
    lines.push('|---|---|---|');
    for (const a of newArticles) lines.push(`| ${a.title} | ${a.source} | ${a.url} |`);
  }
  lines.push('');
  lines.push('> 去重比对与板块归类的语义判断由 Codex 依据 references/baseline.md 完成。');
  const reportPath = path.join(args.output, `update_report_${date}.md`);
  fs.writeFileSync(reportPath, lines.join('\n'), 'utf8');

  console.log(`Saved ${deduped.length} articles (${newArticles.length} new) to ${args.output}`);
  console.log(`Report: ${reportPath}`);
}

main().catch((e) => {
  console.error('Fatal:', e.message);
  process.exit(1);
});
