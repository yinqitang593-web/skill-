# 数据源与访问方式

## 1. OKX 白话区块链

- 列表页：`https://www.okx.com/zh-hans/learn/category/blockchain-course`
- 翻页：`/page/2`、`/page/3`、`/page/4`（共 4 页，89 篇）
- 访问方式：Playwright stealth，`domcontentloaded` + 2 秒等待
- 数据提取：页面 `#appState` script 中的 `appContext.serverSideProps.posts.rows`，每项含 `title` 和 `slug`
- 文章 URL：`https://www.okx.com/zh-hans/learn/{slug}`
- 正文提取：`document.body.textContent` 中从"今天我们要讲的内容是"开始的部分

## 2. TokenPocket 帮助中心

- GitBook 站点：`https://help.tokenpocket.pro`
- 板块：Blockchain Basics、Security Knowledge
- 访问方式：直接 HTTP GET，URL 后加 `.md` 导出正文
- 示例：`https://help.tokenpocket.pro/en/blockchain-basics/what-is-defi.md`
- 站点索引：`https://help.tokenpocket.pro/en/~gitbook/site-index`（返回 JSON，含所有页面 pathname）
- 注意：GitBook 页面正文是客户端渲染，headless 下 body 只有侧边栏；必须用 `.md` 导出

## 3. TokenIM 客服中心

- 分类页：`https://support.token.im/hc/zh-cn/categories/360000923793-区块链知识`
- 访问方式：Zendesk API 绕过 Cloudflare
- 先用 Playwright 打开任意 TokenIM 页面通过验证，再用页面内 `fetch()` 调 API：
  `https://support.token.im/api/v2/help_center/articles/{article_id}.json`
- 分类下有 4 个 section：名词解释、DApp 使用攻略、区块浏览器、NFT 概念
- 注意：直接用 Node `https.get` 会被 Cloudflare 拦截，必须在浏览器上下文内 fetch

## 4. Bybit 学院

- 加密貨幣基礎課程：`https://www.bybit.com/zh-TW/learn/course/crypto-basics`
- 访问方式：Playwright stealth，`domcontentloaded` + 2 秒等待
- 文章链接：`a[href*="/zh-TW/learn/"]`
- 正文提取：`document.body.innerText`
- 注意：部分文章标题含繁体中文，比对时按语义匹配

## 5. Bitget Academy

- 分类列表：`https://web3.bitget.com/en/academy/category/beginners-guides`
- 翻页：`/2` 到 `/9`（共 9 页，77 篇）
- 访问方式：Playwright stealth 或 Python urllib（urllib 时灵时不灵，优先 Playwright）
- 数据提取：`__NEXT_DATA__` JSON 中 `props.pageProps.listData.items`，每项含 `id`、`title`、`pathSuffix`
- 文章 URL：`https://web3.bitget.com/en/academy/{id}`（用数字 id，不用 pathSuffix）
- 注意：`/en/academy/article/{pathSuffix}` 是 404，必须用数字 id

## 6. Binance Developer Academy

- 页面：`https://www.binance.com/en/academy/developer-academy`
- 访问方式：Playwright stealth，`domcontentloaded` + 3 秒等待
- 课程链接：`a[href*="/en/academy/articles/"]`
- 注意：AWS WAF 会拦截 curl 和 Node https，必须用 Playwright

## 7. Bitpie Zendesk

- 分类页：`https://bitpie.zendesk.com/hc/zh-cn/categories/360000578855-使用指南`
- 访问方式：Playwright stealth，`domcontentloaded` + 2 秒等待
- 文章提取：`.article-body` 或 `body.textContent`
- 注意：Cloudflare 拦截严格，失败时用 Zendesk API（同 TokenIM 方案）重试

## 通用技巧

- Playwright 启动参数：`channel: 'msedge'`、`args: ['--no-sandbox', '--disable-blink-features=AutomationControlled']`
- 注入脚本：`Object.defineProperty(navigator, 'webdriver', { get: () => false })`
- 先打开网站首页通过验证，再访问子页面，成功率更高
- 每个 Playwright 执行建议控制在 60-120 秒内，防止超时
