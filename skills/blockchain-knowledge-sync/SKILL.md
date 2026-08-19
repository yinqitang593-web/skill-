---
name: blockchain-knowledge-sync
description: 监控 OKX、TokenPocket、TokenIM、Bybit、Bitget、Binance、Bitpie 等区块链教育网站的内容更新，与用户已撰写的区块链知识库文章进行去重比对，识别新增内容并推荐归入对应板块。当用户要求"检查这些网站有没有新文章""看看知识库有什么需要补充""监控区块链网站更新"或提供类似更新监测需求时使用。
---

# 区块链知识库同步

## 工作流程

### 1. 加载知识库基线

读取 [references/baseline.md](references/baseline.md) 获取用户已覆盖的 7 个板块与全部知识点。该文件已沉淀用户文章内容，无需用户重新粘贴。

板块主题映射见 [references/sections.md](references/sections.md)。

### 2. 抓取各网站最新内容

运行 [scripts/fetch_sources.js](scripts/fetch_sources.js) 批量抓取 7 个来源：

```bash
NODE_PATH=<codex-runtime>/dependencies/node/node_modules node <skill>/scripts/fetch_sources.js --output <工作目录>
```

脚本自动完成：

- 跨源去重：同一主题只保留内容最完整的来源
- 增量比对：读取 `last_state.json`，只列出本轮新增文章
- 失败记录：被 Cloudflare 拦截的来源写入报告，不静默丢失
- 报告落盘：生成 `<工作目录>/update_report_YYYY-MM-DD.md` 和 `sources_latest.json`

各网站访问方式和翻页策略见 [references/sources.md](references/sources.md)。脚本失败时按其中替代方案重试。

### 3. 基线比对与分类推荐

将报告中的"本轮新增文章"与 baseline.md 语义比对：

- **完全重复**：与已有章节高度重合 → "已覆盖"
- **部分重复**：已有章节覆盖主题但缺细节 → "可补充"，标注缺失子主题
- **全新内容**：主题不存在 → "新增"

比对原则：

- 优先按主题概念比对，而非标题文字
- 同一概念跨来源出现时，只保留内容最完整的一篇
- 基线已覆盖的段落和知识点不再重复推荐
- 新增/可补充文章按 sections.md 关键词映射归入对应板块，涉及多个板块则全部标注

### 4. 输出最终报告

在脚本报告基础上补充语义结论，覆盖保存到 `<工作目录>/update_report_YYYY-MM-DD.md`：

```markdown
## 知识库更新报告

### 新增内容（建议补充）

| 文章标题 | 来源 | 建议归入板块 | 理由 |
|---|---|---|---|
| ... | ... | 板块二：虚拟币有哪些类型 | 主题为稳定币发行机制，知识库现有内容未覆盖 |

### 已覆盖（无需处理）

| 文章标题 | 来源 | 对应已有章节 |
|---|---|---|
| ... | ... | 板块一：区块链基础知识 - 三、区块链的四大核心技术 |

### 可补充细节（可选）

| 文章标题 | 来源 | 建议补充到 | 缺失细节 |
|---|---|---|---|
| ... | ... | 板块四：DeFi 生态 - 四、DeFi 借贷 | 缺少 MakerDAO 具体借贷流程 |
```

报告中给出明确建议：新增到哪个板块、是否需要新增章节、补充在哪个已有章节之后。

## 注意事项

- 抓取内容只用于比对，不直接替换用户已撰写的文章
- 推荐归入板块时结合 baseline.md 的章节粒度，避免过度细分
- 如果用户提供了知识库链接（如飞书），先尝试读取；无法读取时使用 baseline.md
- `last_state.json` 记录上次已见过的文章，后续运行只报增量；用户修改知识库结构后删除该文件全量重跑
