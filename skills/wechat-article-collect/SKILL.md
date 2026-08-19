---
name: wechat-article-collect
description: "微信公众号文章采集、分析与虚拟币相关内容筛选。管理n8n工作流、对接ezpovnwd数据源、Data Table读写、虚拟币关键词过滤、订阅管理。"
---

# 公众号文章采集与分析 (WeChat Article Collector)

## 概述

本技能用于自动化采集微信公众号文章、存入n8n Data Table、按虚拟币关键词筛选、生成分析报告。
整套系统依赖 n8n 工作流 + ezpovnwd 数据源。

## 系统架构

```
用户(表单输入起始时间) → n8n Form Trigger → HTTP请求获取订阅列表
    → 循环处理每个公众号 → HTTP请求获取文章
    → 拆分文章 → 转Markdown → 字段映射(含日期过滤+虚拟币标记)
    → Insert row → n8n Data Table

数据分析流程:
n8n Data Table → 读取行 → 虚拟币筛选 → 从链接提取阅读量
    → 生成分析表格 → 推送给用户
```

## 关键参数

- **n8n地址**: http://localhost:5678
- **n8n登录**: email=3138580844@qq.com / password=807821tyqT
- **ezpovnwd token**: EwV2nQ3zIB
- **Data Table ID**: NL1Rn4kbgdHQZB0G (新表, 已配好映射)
- **旧表ID**: XHpnpyFbJgnXBkcQ (有116行空数据)
- **工作流ID**: sasyvP4Yw2bRWwEN
- **项目ID**: JysAHuy9qvF5KHxM (个人项目)
- **微信文章短链接**: https://mp.weixin.qq.com/s/{short_id}

## n8n Workflow 节点结构

工作流包含9个节点:

1. **On form submission** (Form Trigger)
   - 字段: time_after (格式YYYYMMDD, 如20260701)
   - webhookId: 23fe63bf-ef02-4853-b581-f0284fc5f717

2. **获取订阅列表1** (HTTP Request)
   - URL: `https://ezpovnwd.sealoshzh.site/list?k=EwV2nQ3zIB`

3. **Split Out2** (SplitOut)
   - 拆分字段: `data`

4. **Loop Over Items1** (SplitInBatches)
   - 每批处理2个
   - Output 0 → 字段映射节点 (最终结果)
   - Output 1 → HTTP Request1 (循环体)

5. **HTTP Request1** (HTTP Request)
   - URL: `https://ezpovnwd.sealoshzh.site/api/query?k=EwV2nQ3zIB&bid={{ $json.id }}&after={{ $('On form submission').item.json.time_after }}`

6. **Split Out3** (SplitOut)
   - 拆分字段: ` data` (注意前面有空格!)

7. **Markdown1** (Markdown)
   - HTML字段: `={{ $json.content }}`
   - 输出Key: `MarkDown_data`

8. **字段映射与虚拟币过滤** (Code)
   - 映射字段: biz_name→source, title→title, created→date/time, MarkDown_data→content, desc→summary, link→link
   - 日期过滤: created >= time_after (用户输入)
   - 虚拟币标记: 检测标题/摘要/内容关键词
   - 关键词: 比特币|以太坊|虚拟币|区块链|加密货币|数字货币|BTC|ETH|USDT|挖矿|矿机|币圈|山寨币|稳定币|DeFi|NFT|web3
   - 输出字段: source, title, date, time, content, link, summary, reads, likes, favs, is_crypto

9. **Insert row** (Data Table)
   - 表ID: NL1Rn4kbgdHQZB0G
   - 列名: source, title, date, time, content, link, summary, reads, likes, favs, is_crypto
   - value映射: source=$json.source, title=$json.title, date=$json.date, time=$json.time, content=$json.content, link=$json.link, summary=$json.summary, reads=$json.reads, likes=$json.likes, favs=$json.favs, is_crypto=$json.is_crypto

## ezpovnwd API 参考

| 端点 | 方法 | 说明 |
|------|------|------|
| `/list?k={token}` | GET | 获取已订阅公众号列表 |
| `/api/query?k={token}&bid={biz_id}&after={date}` | GET | 查询文章 (date格式YYYYMMDD) |
| `/addurl?k={token}&url={article_url}` | GET | 通过文章链接订阅公众号 |
| `/add/{biz_id}?k={token}` | GET | 通过biz_id订阅公众号 |
| `/pause/{biz_id}?k={token}&status=true/false` | GET | 暂停/恢复订阅 |
| `/feed/{biz_id}.xml` | GET | RSS feed |
| `/config` | GET | 获取配置 |

## n8n REST API 参考

| 端点 | 方法 | 说明 |
|------|------|------|
| `/rest/login` | POST | 登录获取cookie |
| `/rest/workflows/{id}` | GET | 获取工作流详情 |
| `/rest/workflows/{id}` | PATCH | 更新工作流 (需push-ref头) |
| `/rest/workflows/{id}/activate` | POST | 激活工作流 |
| `/rest/workflows/{id}/deactivate` | POST | 关闭工作流 |
| `/rest/workflows/{id}/run` | POST | 手动执行 |
| `/rest/executions?workflowId={id}` | GET | 获取执行记录 |
| `/rest/projects/{pid}/data-tables` | GET | 列表Data Tables |
| `/rest/projects/{pid}/data-tables/{tid}/rows` | GET | 读取Data Table行 |
| `/rest/projects/{pid}/data-tables` | POST | 创建Data Table |

## 常用操作流程

### 1. 创建/更新Data Table

Data Table列名只支持英文字母和下划线(不支持中文)。
创建时需指定 projectId:
```json
POST /rest/projects/{projectId}/data-tables
Body: {
  "name": "表名",
  "columns": [
    {"name":"source","type":"string"},
    ...
  ]
}
```

### 2. 读取Data Table数据

```
GET /rest/projects/{projectId}/data-tables/{tableId}/rows
```

返回格式: `{"data":{"count":N,"data":[{"source":"...","title":"...","content":"...","id":1,...}]}}`

### 3. 虚拟币内容筛选

关键词检测逻辑 (正则):
```javascript
/比特币|以太坊|虚拟币|区块链|加密货币|数字货币|BTC|ETH|USDT|挖矿|矿机|币圈|山寨币|稳定币|DeFi|NFT|web3|空投/i
```

在Code节点中:
- 检测标题(title) → 高置信度匹配
- 检测内容(content) + 摘要(summary) → 低置信度匹配(需要更精确的关键词)

### 4. 订阅新公众号

方式1: 通过文章链接订阅 (推荐)
```
GET /addurl?k=EwV2nQ3zIB&url=https://mp.weixin.qq.com/s/{short_id}
```

方式2: 通过biz_id订阅
```
GET /add/{biz_id}?k=EwV2nQ3zIB
```

### 5. 获取公众号biz_id

方法: 获取文章完整URL(含__biz参数) → base64解码
```javascript
// __biz 是 base64 编码的公众号ID
var bizId = Buffer.from('__biz值', 'base64').toString();
// 反向: biz_id → __biz
var __biz = Buffer.from(String(bizId)).toString('base64') + '==';
```

但由于 `/s/` 短链接会被微信拦截(CAPTCHA), 优先使用 `/addurl` 方式订阅。

### 6. 获取当前订阅列表

```
GET /list?k=EwV2nQ3zIB
```
返回活跃订阅的公众号列表(含biz_id、name、feed链接)。

## 微信文章阅读数据获取说明

阅读量(read_count)、点赞(like_count)、收藏(collect_count)、转发(share_count)等统计数据
**无法通过纯HTTP请求获取**——微信页面通过JavaScript动态加载，并会触发验证码拦截。

获取方式:
- ✅ ezpovnwd API提供 → 可直接用
- ❌ 纯HTTP请求 → 被微信拦截
- ⚠️ 浏览器渲染 → 可行但需要浏览器环境
- 🔒 微信开放平台API → 需企业认证

## 数据列说明

| 列名 | 中文含义 | 数据来源 |
|------|---------|---------|
| source | 情报来源(公众号名称) | API的biz_name字段 |
| title | 文章标题 | API的title字段 |
| date | 发布日期 | API的created字段(提取日期部分) |
| time | 发布时间 | API的created字段(提取时间部分) |
| content | 原文内容(Markdown) | Markdown1节点输出 |
| link | 原文链接 | API的link字段 |
| summary | 文章摘要 | API的desc字段 |
| reads | 阅读量 | (待填充) |
| likes | 点赞数 | (待填充) |
| favs | 收藏数 | (待填充) |
| is_crypto | 是否虚拟币相关 | Code节点自动标记'是'/'否' |

## 注意事项

1. Data Table列名只能用英文字母和下划线
2. Insert row的value映射必须显式配置,否则数据为空
3. 每次工作流运行都是追加数据,不会覆盖
4. ezpovnwd API key=EwV2nQ3zIB 是查询参数k的值
5. 更新工作流时需设置 push-ref 头避免409冲突
6. 激活工作流前需先获取最新versionId和checksum
7. 微信短链接(/s/{id})在程序化访问时会被重定向到验证码页面
8. Code节点中使用Buffer全局对象(无需require)可处理base64编解码
9. n8n 2.28.x中WriteBinaryFile、ExecuteCommand等节点被标记为hidden无法使用
10. SplitInBatches的Output 0是最终汇总结果, Output 1是循环体入口
11. 微信文章API返回的" data"字段名前有一个空格
12. Form Trigger的Webhook不接收直接POST,需通过浏览器表单提交
13. claude-mem插件已安装至D:\claude-mem, 可跨会话持久化记忆
14. web-access技能已安装, 可用于浏览器自动化场景

## 当前订阅列表

| 公众号 | biz_id | __biz |
|--------|--------|-------|
| 最高人民法院 | 3072107639| MzA3MjEwNzYzOQ== |
| 七星实验室 | 3917271285 | MzkxNzI3MTI4NQ== |
| 最高人民检察院 | 3082493215 | MzA4MjQ5MzIxNQ== |
| 四川检察 | 3213161928 | MzIxMzE2MTkyOA== |

## 参考文件

- `references/ezpovnwd-api.md` — ezpovnwd API详细文档
- `scripts/analyze_articles.py` — 数据分析脚本
