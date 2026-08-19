# -*- coding: utf-8 -*-
"""Ingest WeChat morning-report JSONs into the Obsidian vault."""
import glob
import json
import os
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(r"C:\Users\admin\Desktop\素材积累\自动化素材积累\2")
GZH = ROOT / "公众号信息收集"
LIB = ROOT / "素材库"
TMP = Path(r"C:\Users\admin\AppData\Local\Temp")

EXISTING_NODES = {
    "虚拟货币洗钱", "虚拟货币诈骗", "资金盘", "网络赌博", "黑客攻击",
    "USDT", "BTC", "ETH", "TRON", "钱包", "跨链桥", "DeFi",
    "资金追踪", "地址分析", "电子数据取证", "北鸣科技", "图链系统",
    "风险标签识别", "公安培训", "涉币案件侦查", "诈骗", "黑灰产", "混币器",
}

COMP = {"七星实验室", "Beosin", "Bitrace", "BlockSec", "成都链安", "慢雾科技",
        "Certik", "派盾", "零时科技", "链析加密实验室", "无糖反网络犯罪研究中心",
        "中科链源", "比特丛林", "库珀恒安科技"}


def clean_content(content):
    if not content:
        return ""
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", content)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\*\*", "", text)
    text = text.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    lines = [ln.strip() for ln in text.splitlines()]
    out = []
    for ln in lines:
        if not ln:
            if out and out[-1] != "":
                out.append("")
            continue
        out.append(ln)
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out)


def make_theme(title):
    t = re.split(r"[，。；;|,]", title)[0]
    t = re.sub(r"^【.*?】", "", t)
    t = t.replace("：", "_").replace(":", "_")
    t = re.sub(r'["\'<>\\/*?|]', "_", t)
    t = re.sub(r"\s+", "", t)
    if len(t) > 20:
        t = t[:20]
    return t


def detect_crime(title, text):
    s = title + " " + text[:400]
    out = []
    if re.search(r"洗钱|跑分|地下钱庄", s): out.append("虚拟货币洗钱")
    if re.search(r"诈骗|杀猪盘|反诈|电诈|引流", s): out.append("诈骗")
    if re.search(r"赌博|网赌|博彩|赌球", s): out.append("网络赌博")
    if re.search(r"资金盘|传销|非法集资", s): out.append("资金盘")
    if re.search(r"黑客|攻击|入侵|漏洞|盗|窃密|木马", s): out.append("黑客攻击")
    return out


def detect_tech(title, text):
    s = title + " " + text[:400]
    out = []
    if re.search(r"跨链|THORChain|桥", s): out.append("跨链桥")
    if re.search(r"Tornado|混币", s): out.append("混币器")
    if re.search(r"DeFi|借贷池|闪电贷|智能合约|预言机|稳定币", s): out.append("DeFi")
    if re.search(r"钱包|私钥|助记词|签名|链上", s): out.append("钱包")
    if re.search(r"追踪|资金流|链上分析|调证|取证", s): out.append("资金追踪")
    if re.search(r"地址|标签", s): out.append("地址分析")
    return out


def detect_coins(title, text):
    s = title + " " + text[:300]
    out = []
    for c in ["USDT", "USDC", "BTC", "ETH"]:
        if re.search(r"(?<![A-Za-z0-9])" + c + r"(?![A-Za-z0-9])", s):
            out.append(c)
    return out


def detect_chains(title, text):
    s = title + " " + text[:400]
    out = []
    for c in ["TRON", "Ethereum", "以太坊", "BSC", "Solana", "Cardano", "Bitcoin", "比特币"]:
        if c in s:
            out.append(c)
    return list(dict.fromkeys(out))


def link_nodes(crime, tech, coins, chains, title, text):
    s = title + " " + text[:400]
    links = []
    for c in crime:
        if c == "诈骗":
            links.append("诈骗")
            if re.search(r"虚拟货币|USDT|BTC|ETH|加密", s):
                links.append("虚拟货币诈骗")
        else:
            links.append(c)
    for t in tech:
        if t == "跨链桥": links.append("跨链桥")
        elif t == "混币器": links.append("混币器")
        elif t == "DeFi": links.append("DeFi")
        elif t == "钱包": links.append("钱包")
        elif t == "资金追踪": links.append("资金追踪")
        elif t == "地址分析": links.append("地址分析")
    for c in chains:
        if c == "TRON" or c == "波场": links.append("TRON")
        if c in ("Ethereum", "以太坊"): links.append("ETH")
        if c in ("Bitcoin", "比特币"): links.append("BTC")
    for c in coins:
        if c in ("USDT", "BTC", "ETH"): links.append(c)
    if re.search(r"黑灰产|跑分|外挂|接码|引流", s): links.append("黑灰产")
    if re.search(r"图链|北鸣", s):
        links.append("图链系统")
        links.append("北鸣科技")
    if re.search(r"培训|课程|教学", s): links.append("公安培训")
    if re.search(r"侦查|研判|办案", s): links.append("涉币案件侦查")
    if re.search(r"取证|证据", s): links.append("电子数据取证")
    if re.search(r"标签", s): links.append("风险标签识别")
    seen = []
    for l in links:
        if l in EXISTING_NODES and l not in seen:
            seen.append(l)
    return seen


def concrete_tags(crime, tech, coins, chains, kind):
    tags = []
    if kind == "archive":
        tags.append("#公众号")
    else:
        tags.append(kind)
    for c in crime:
        tags.append("#" + c)
    for t in tech:
        tags.append("#" + t)
    for c in coins:
        tags.append("#" + c)
    for c in chains:
        if c == "TRON" or c == "波场": tags.append("#TRON")
        elif c in ("Ethereum", "以太坊"): tags.append("#Ethereum")
        elif c == "BSC": tags.append("#BSC")
        elif c == "Solana": tags.append("#Solana")
        elif c == "Cardano": tags.append("#Cardano")
        elif c in ("Bitcoin", "比特币"): tags.append("#Bitcoin")
    tags.append("#公安培训")
    tags.append("#公众号文章")
    seen = []
    for t in tags:
        if t not in seen:
            seen.append(t)
    return seen


def yaml_list(items):
    if not items:
        return " []"
    return "\n" + "\n".join(f" - {x}" for x in items)


def subcat_gzh(item, text):
    src = item["source"]
    t = item["title"]
    s = t + " " + text[:300]
    if src in COMP:
        return "竞品公众号"
    if re.search(r"政策|通知|通报|监管|规范|指导意见|专项行动|工作要点", s):
        return "最新政策"
    if re.search(r"司法解释|罪名|司法认定|犯罪认定|案例传真|指导性案例|法检|检察|审判|法院|判决|法律", s):
        return "法律相关"
    if re.search(r"涉币|虚拟货币|加密货币|比特币|USDT|链上|数字货币|加密资产", s) and re.search(r"破获|抓获|查处|判决|起诉|洗钱|诈骗|赌博|资金|走私", s):
        return "国内涉币案件披露"
    if re.search(r"黑灰产|黑产|跑分|接码|外挂|地下钱庄|四方支付|引流|洗钱|资金盘|产业链", s):
        return "黑灰产犯罪模式"
    return "官方媒体犯罪模式披露"


def importance(item, text):
    s = item["title"] + " " + text[:500]
    if re.search(r"涉案.*亿|损失.*亿|冻结.*亿|洗钱.*亿|获刑|一审判|破获.*万|抓获.*名", s):
        return "五星"
    if re.search(r"涉币|虚拟货币|加密货币|USDT|比特币|加密资产|监管|司法解释|司法解释|指导性案例", s):
        return "四星"
    return "三星"


def refine_kind(item, text, sub):
    t = item["title"]
    s = t + " " + text[:600]
    if re.search(r"涉币|虚拟货币|加密货币|比特币|USDT|链上|数字货币", s) and re.search(r"破获|抓获|查处|判决|起诉|洗钱|诈骗|赌博|资金|走私|案件", s):
        return "案例素材"
    if sub in ("最新政策", "法律相关") and re.search(r"监管|政策|司法解释|通知|指导性案例|专项", s):
        return "政策素材"
    if re.search(r"攻击分析|漏洞|恶意扩展|后门|窃密木马|私钥|跨链|DeFi|合约|链上分析|战法", s) and item["source"] in COMP:
        return "技术原理素材"
    if re.search(r"报告|统计|同比增长|损失|金额|数据", s) and item["source"] in COMP:
        return "数据素材"
    if re.search(r"趋势|观点|格局|生态|监管进展|解读|分析", s):
        return "行业观点素材"
    return ""


def first_quote(text, title):
    for ln in text.splitlines():
        ln = ln.strip()
        if len(ln) >= 20 and not re.match(r"^原创|^\d{4}[-/]\d{1,2}[-/]\d{1,2}|^[\d:：\s]+$|^[上下]午", ln):
            return ln[:220]
    return title


def existing_links():
    links = set()
    for p in GZH.rglob("*.md"):
        content = p.read_text(encoding="utf-8")
        m = re.search(r"来源链接:\s*(\S+)", content)
        if m:
            links.add(m.group(1).rstrip())
    return links


counts = {"archive": 0, "refine": 0, "skip": 0}
seen = set()
used_names = {}

for jf in sorted(glob.glob(str(TMP / "morning_report_*.json"))):
    date = Path(jf).stem.replace("morning_report_", "")
    items = json.loads(Path(jf).read_text(encoding="utf-8"))
    for item in items:
        link = item.get("link", "")
        if date == "2026-08-06":
            counts["skip"] += 1
            continue
        if link and link in seen:
            counts["skip"] += 1
            continue
        body = clean_content(item.get("content", ""))
        if not body:
            body = item.get("summary") or "正文缺失"
        sub = subcat_gzh(item, body)
        theme = make_theme(item["title"])
        base = theme
        n = used_names.get((date, theme), 0) + 1
        used_names[(date, theme)] = n
        if n > 1:
            theme = f"{base}-{n}"
        fname = f"{date}_{theme}.md"
        crime = detect_crime(item["title"], body)
        tech = detect_tech(item["title"], body)
        coins = detect_coins(item["title"], body)
        chains = detect_chains(item["title"], body)
        links = link_nodes(crime, tech, coins, chains, item["title"], body)
        tags = concrete_tags(crime, tech, coins, chains, "archive")
        quote = first_quote(body, item["title"])
        imp = importance(item, body)
        source = item.get("source", "微信公众号")
        md = f"""---
标题: {theme}
来源: {source}
来源链接: {link}
发布时间: {item.get('date', date)}
采集时间: {date}
一级分类: 公众号信息收集
二级分类: {sub}
关键词:{yaml_list([theme, source])}
标签:{yaml_list(tags)}
涉及犯罪:{yaml_list(crime)}
涉及技术:{yaml_list(tech)}
涉及币种:{yaml_list(coins)}
涉及链:{yaml_list(chains)}
重要程度: {imp}
适用场景:
 - 公众号文章
 - 公安培训
关联内容:{yaml_list(['[[' + l + ']]' for l in links])}
---

# {theme}

## 核心要点

- 原始标题：{item['title']}
- 来源公众号：{source}
- 发布时间：{item.get('date', date)}
- 重要程度：{imp}

## 关键信息

- 原始标题：{item['title']}
- 来源分类：{sub}
- 发布时间：{item.get('date', date)}

## 可引用内容

"{quote}"

## 原文

{body}

原文链接：{link}
"""
        if sub == "竞品公众号":
            md += """
## 竞品分析

- 文章标题：%s
- 发布时间：%s
- 阅读量：暂无数据
- 文章结构：围绕标题主题展开，正文见原文
- 选题方向：%s
- 可借鉴点：标题简洁直接，主题聚焦涉币犯罪/安全研究
""" % (item["title"], item.get("date", date), theme)
        p = GZH / sub / fname
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(md, encoding="utf-8")
        counts["archive"] += 1
        if link:
            seen.add(link)

        rkind = refine_kind(item, body, sub)
        if rkind:
            rtags = concrete_tags(crime, tech, coins, chains, "#" + rkind)
            kind_tag = {"案例素材": "#案例素材", "政策素材": "#政策素材",
                        "技术原理素材": "#技术原理素材", "数据素材": "#数据素材",
                        "行业观点素材": "#行业观点素材"}[rkind]
            rtags = [kind_tag] + [t for t in rtags if not t.startswith("#公众号")]
            rmd = f"""---
标题: {theme}
来源: {source}
来源链接: {link}
发布时间: {item.get('date', date)}
采集时间: {date}
一级分类: 素材库
二级分类: {rkind}
关键词:{yaml_list([theme, rkind])}
标签:{yaml_list(rtags)}
涉及犯罪:{yaml_list(crime)}
涉及技术:{yaml_list(tech)}
涉及币种:{yaml_list(coins)}
涉及链:{yaml_list(chains)}
重要程度: {imp}
适用场景:
 - 公众号文章
 - 公安培训
 - 行业研究
关联内容:{yaml_list(['[[' + l + ']]' for l in links] + [f'[[{date}_{theme}]]'])}
---

# {theme}

## 核心要点

- 原始标题：{item['title']}
- 来源公众号：{source}
- 提炼方向：{rkind}
- 重要程度：{imp}

## 关键信息

- 原始标题：{item['title']}
- 发布时间：{item.get('date', date)}
- 来源分类：{sub}

## 可引用内容

"{quote}"

## 原文

提炼自公众号文章 [[{date}_{theme}]]，原文链接：{link}
"""
            rp = LIB / rkind / f"{date}_{theme}.md"
            rp.parent.mkdir(parents=True, exist_ok=True)
            rp.write_text(rmd, encoding="utf-8")
            counts["refine"] += 1

print("DONE", counts)
