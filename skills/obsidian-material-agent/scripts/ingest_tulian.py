# -*- coding: utf-8 -*-
"""Generate Obsidian notes from tulian handoff cache per unified instruction."""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(r"C:\Users\admin\Desktop\素材积累\自动化素材积累\2")
NEWS = ROOT / "行业快讯"
LIB = ROOT / "素材库"
CACHE = Path(r"C:\Users\admin\AppData\Local\Temp\obsidian-material-agent\tulian_cache2.json")
HANDOFF = Path(r"D:\早报\图链早报抓取\get_news\handoff")

data = json.loads(CACHE.read_text(encoding="utf-8"))

# Existing knowledge node files (links must point to these only).
EXISTING_NODES = {
    "虚拟货币洗钱", "虚拟货币诈骗", "资金盘", "网络赌博", "黑客攻击",
    "USDT", "BTC", "ETH", "TRON", "钱包", "跨链桥", "DeFi",
    "资金追踪", "地址分析", "电子数据取证", "北鸣科技", "图链系统",
    "风险标签识别", "公安培训", "涉币案件侦查", "诈骗", "黑灰产", "混币器",
}


def clean_text(t):
    t = t.replace("&quot;", '"').replace("&amp;", "&").replace("&gt;", ">").replace("&lt;", "<")
    return re.sub(r"\s+", " ", t).strip()


def strip_prefix(title):
    title = re.sub(r"^(派盾|BlockSec|慢雾|PeckShield|CertiK|SlowMist|TenArmor|ZachXBT|Specter|Coinkite|WEMIX|OpenAI|Ostium)：?", "", title)
    return title


def make_theme(title):
    t = strip_prefix(title)
    t = re.split(r"[，。；;|,]", t)[0]
    t = t.replace("：", "_").replace(":", "_")
    t = re.sub(r'["\'<>\\/*?|]', "_", t)
    if len(t) > 20:
        t = t[:20]
    return t


def find_sentence(text, title):
    text = clean_text(text)
    m = re.search(r"(深潮|BlockBeats|Odaily|金色财经|消息，|据).{20,260}", text)
    if m:
        return m.group(0).strip()
    if text:
        return text[:220]
    return f"正文抓取失败，仅保留标题：{title}"


def detect_crime(title, text):
    s = title + " " + text[:400]
    out = []
    if re.search(r"洗钱|跑分|地下钱庄", s): out.append("虚拟货币洗钱")
    if re.search(r"诈骗|杀猪盘|钓鱼邮件|假钱包|假面试", s): out.append("诈骗")
    if re.search(r"赌博|网赌|博彩", s): out.append("网络赌博")
    if re.search(r"资金盘|传销|非法集资", s): out.append("资金盘")
    if re.search(r"攻击|黑客|入侵|漏洞|盗|勒索", s): out.append("黑客攻击")
    return out


def detect_tech(title, text):
    s = title + " " + text[:400]
    out = []
    if re.search(r"跨链|THORChain|桥", s): out.append("跨链桥")
    if re.search(r"Tornado|混币|龙卷风", s): out.append("混币器")
    if re.search(r"DeFi|借贷池|闪电贷|智能合约|预言机|稳定币", s): out.append("DeFi")
    if re.search(r"钱包|私钥|助记词|签名", s): out.append("钱包")
    if re.search(r"追踪|资金流|链上分析|调证", s): out.append("资金追踪")
    if re.search(r"地址|标签", s): out.append("地址分析")
    return out


def detect_coins(title, text):
    s = title + " " + text[:300]
    out = []
    for c in ["USDT", "USDC", "BTC", "ETH", "ADA", "B2", "NIGHT", "WEMIX", "LULA", "BLC"]:
        if c == "B2" and ("B²" in s or re.search(r"\bB2\b", s)):
            out.append(c)
        elif re.search(r"(?<![A-Za-z0-9])" + c + r"(?![A-Za-z0-9])", s):
            out.append(c)
    return out


def detect_chains(title, text):
    s = title + " " + text[:400]
    out = []
    for c in ["TRON", "Ethereum", "以太坊", "BSC", "BNB Chain", "Solana", "Cardano", "Bitcoin", "比特币", "Arbitrum", "Zcash"]:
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
        elif c == "虚拟货币洗钱":
            links.append("虚拟货币洗钱")
        elif c == "网络赌博":
            links.append("网络赌博")
        elif c == "资金盘":
            links.append("资金盘")
        elif c == "黑客攻击":
            links.append("黑客攻击")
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
        if c == "USDT": links.append("USDT")
        if c == "BTC": links.append("BTC")
        if c == "ETH": links.append("ETH")
    if re.search(r"黑灰产|跑分|外挂|接码", s): links.append("黑灰产")
    if re.search(r"图链|北鸣", s):
        links.append("图链系统")
        links.append("北鸣科技")
    seen = []
    for l in links:
        if l in EXISTING_NODES and l not in seen:
            seen.append(l)
    return seen


def subcat_news(item):
    cat = item["category"]
    s = item["title"]
    if cat == "中国相关案件":
        return "国内涉币案件披露"
    if cat == "中国相关政策":
        return "全球最新政策"
    if re.search(r"绑架|抢劫|囚禁|暴力|扳手", s):
        return "物理暴力案件类"
    if re.search(r"钓鱼|假钱包|假面试|恶意会议|钓鱼邮件", s):
        return "钓鱼诈骗类"
    if re.search(r"法案|立法|监管|政策|冻结|没收|制裁", s):
        return "全球最新政策"
    if re.search(r"起诉|法院|裁定|定罪|司法|诉讼", s):
        return "法律相关"
    if re.search(r"黑客|攻击|入侵|漏洞|盗|私钥|挖矿|勒索", s):
        return "黑客类"
    return "官方媒体犯罪模式披露"


def importance(score):
    return {5: "五星", 4: "四星", 3: "三星", 2: "两星"}.get(score, "三星")


def yaml_list(items):
    if not items:
        return " []"
    return "\n" + "\n".join(f" - {x}" for x in items)


def concrete_tags(crime, tech, coins, chains, kind):
    tags = []
    if kind == "archive":
        tags.append("#行业快讯")
    else:
        tags.append(kind)
    for c in crime:
        if c == "虚拟货币洗钱": tags.append("#虚拟货币洗钱")
        elif c == "诈骗": tags.append("#诈骗")
        elif c == "网络赌博": tags.append("#网络赌博")
        elif c == "资金盘": tags.append("#资金盘")
        elif c == "黑客攻击": tags.append("#黑客攻击")
    for t in tech:
        if t == "跨链桥": tags.append("#跨链桥")
        elif t == "混币器": tags.append("#混币器")
        elif t == "DeFi": tags.append("#DeFi")
        elif t == "钱包": tags.append("#钱包")
        elif t == "资金追踪": tags.append("#链上分析")
        elif t == "地址分析": tags.append("#地址分析")
    for c in coins:
        tags.append("#" + c)
    for c in chains:
        if c == "TRON" or c == "波场": tags.append("#TRON")
        elif c in ("Ethereum", "以太坊"): tags.append("#Ethereum")
        elif c in ("BSC", "BNB Chain"): tags.append("#BSC")
        elif c == "Solana": tags.append("#Solana")
        elif c == "Cardano": tags.append("#Cardano")
        elif c in ("Bitcoin", "比特币"): tags.append("#Bitcoin")
        elif c == "Arbitrum": tags.append("#Arbitrum")
        elif c == "Zcash": tags.append("#Zcash")
    tags.append("#公众号文章")
    tags.append("#行业研究")
    seen = []
    for t in tags:
        if t not in seen:
            seen.append(t)
    return seen


def write_archive(date, item):
    theme = make_theme(item["title"])
    fname = f"{date}_{theme}.md"
    sub = subcat_news(item)
    crime = detect_crime(item["title"], item.get("body",""))
    tech = detect_tech(item["title"], item.get("body",""))
    coins = detect_coins(item["title"], item.get("body",""))
    chains = detect_chains(item["title"], item.get("body",""))
    links = link_nodes(crime, tech, coins, chains, item["title"], item.get("body",""))
    tags = concrete_tags(crime, tech, coins, chains, "archive")
    text = clean_text(item.get("body", ""))
    if not text:
        text = "正文抓取失败，保留标题、时间、分类。"
        quote = item.get("quote") or item["title"]
    else:
        quote = item.get("quote") or find_sentence(text, item["title"])
    core = ["核心事件：" + item["title"][:80]]
    if text and "FETCH_ERR" not in text:
        core.append("正文要点：" + quote[:120])
    else:
        core.append("正文抓取失败，以标题和来源分类归档。")
    if item.get("time"):
        core.append("发布时间：" + item["time"])
    while len(core) < 3:
        core.append("来源分类：" + item["category"] + "，重要程度 " + importance(item["score"]))
    md = f"""---
标题: {theme}
来源: 图链早报
来源链接: {item['url']}
发布时间: {item['time'][:10] if item.get('time') else date}
采集时间: {date}
一级分类: 行业快讯
二级分类: {sub}
关键词:{yaml_list([theme, item['category']])}
标签:{yaml_list(tags)}
涉及犯罪:{yaml_list(crime)}
涉及技术:{yaml_list(tech)}
涉及币种:{yaml_list(coins)}
涉及链:{yaml_list(chains)}
重要程度: {importance(item['score'])}
适用场景:
 - 行业研究
 - 公众号文章
关联内容:{yaml_list(['[[' + l + ']]' for l in links])}
---

# {theme}

## 核心要点

{chr(10).join('- ' + c for c in core)}

## 关键信息

- 原始标题：{item['title']}
- 来源分类：{item['category']}（score {item['score']}）
- 发布时间：{item.get('time', date)}
- 正文长度：{len(text)} 字符

## 可引用内容

"{quote}"

## 原文

{text}

原文链接：{item['url']}
"""
    p = NEWS / sub / fname
    p.parent.mkdir(parents=True, exist_ok=True)
    for old in NEWS.glob(f"*/{fname}"):
        if old != p:
            old.unlink()
    p.write_text(md, encoding="utf-8")
    return fname


# Curated refined notes: (date, title-key, 03 subcategory, refined theme, focus)
REFINE = [
    ("2026-07-17", "币想科技", "案例素材", "币想科技负责人获刑22年", "涉币案件判决"),
    ("2026-07-17", "美国司法部起诉两名中国公民", "案例素材", "杀猪盘洗钱4300万美元起诉", "跨境洗钱起诉"),
    ("2026-07-16", "美财政部冻结", "政策素材", "美财政部冻结伊朗加密钱包", "海外监管冻结"),
    ("2026-07-19", "朝鲜黑客以外包身份", "案例素材", "朝鲜黑客潜伏MetaMask事件", "定向社工渗透"),
    ("2026-07-20", "BlackCat", "政策素材", "美法院没收BlackCat勒索资产", "司法没收"),
    ("2026-07-21", "Solv", "案例素材", "Solv私钥泄露攻击", "私钥泄露攻击"),
    ("2026-07-22", "美国司法部冻结", "政策素材", "美司法部冻结2500万加密资产", "跨境执法冻结"),
    ("2026-07-23", "扳手攻击", "数据素材", "2026H1扳手攻击52起", "暴力攻击统计数据"),
    ("2026-07-23", "B² Network", "案例素材", "B²Network被盗386万美元", "链上攻击与跨链转移"),
    ("2026-07-23", "AFX", "案例素材", "AFX跨链桥被盗2415万USDC", "跨链桥攻击"),
    ("2026-07-23", "SecondFi", "案例素材", "SecondFi私钥推导漏洞", "钱包签名漏洞"),
    ("2026-07-27", "BlueNoroff", "案例素材", "朝鲜黑客BlueNoroff虚假Zoom攻击", "定向钓鱼攻击"),
    ("2026-07-28", "仁川市长", "案例素材", "韩国前市长隐匿加密货币遭搜查", "官员涉币案件"),
    ("2026-07-29", "缅甸", "政策素材", "缅甸通过反网络诈骗法", "跨境反诈立法"),
    ("2026-07-30", "冒充招聘", "技术原理素材", "冒充招聘的恶意会议软件攻击", "招聘场景社工攻击"),
    ("2026-07-30", "杀猪盘", "政策素材", "美政府起诉扣押杀猪盘地址", "涉案地址扣押"),
    ("2026-07-30", "Ostium 攻击复盘", "技术原理素材", "Ostium预言机权限被盗复盘", "预言机权限攻击"),
    ("2026-07-31", "湛江", "案例素材", "湛江打掉跑分洗钱团伙", "跑分洗钱团伙打击"),
    ("2026-07-31", "Wanchain", "案例素材", "Wanchain跨链桥NIGHT被盗", "跨链桥攻击"),
    ("2026-07-31", "马来西亚", "案例素材", "马来西亚捣毁非法比特币矿场", "非法挖矿打击"),
    ("2026-08-03", "泰国", "案例素材", "泰国佛牌跨境洗钱网络", "跨境洗钱网络"),
    ("2026-08-03", "公安大学", "技术原理素材", "公安大学比特币非法交易检测", "比特币非法交易检测"),
    ("2026-08-04", "损失超1亿美元", "数据素材", "Coldcard事件损失超1亿美元", "硬件钱包漏洞损失"),
    ("2026-08-04", "LpdFi", "案例素材", "LpdFi闪电贷操纵攻击", "闪电贷操纵"),
    ("2026-08-04", "英国法院裁定", "政策素材", "英国法院裁定加密绑架案", "涉币绑架司法裁定"),
    ("2026-08-05", "钱志敏", "案例素材", "钱志敏案钱包集群28,555BTC", "英国最大比特币洗钱案"),
    ("2026-08-05", "伦敦五人", "案例素材", "伦敦五人囚禁加密富豪定罪", "暴力胁迫获取加密资产"),
    ("2026-08-06", "Tornado Cash", "案例素材", "Coldcard资金经THORChain转Tornado", "跨链混币资金流"),
    ("2026-08-06", "比特币红队", "数据素材", "比特币红队审计390项目", "开源安全审计数据"),
    ("2026-08-06", "ZEUS", "案例素材", "ZEUS遭网络攻击下线", "平台攻击事件"),
]


def write_refined(date, item, sub, theme, focus):
    fname = f"{date}_{theme}.md"
    crime = detect_crime(item["title"], item.get("body",""))
    tech = detect_tech(item["title"], item.get("body",""))
    coins = detect_coins(item["title"], item.get("body",""))
    chains = detect_chains(item["title"], item.get("body",""))
    links = link_nodes(crime, tech, coins, chains, item["title"], item.get("body",""))
    text = clean_text(item.get("body", ""))
    if not text:
        text = "正文抓取失败，保留标题、时间、分类。"
        quote = item.get("quote") or item["title"]
    else:
        quote = item.get("quote") or find_sentence(text, item["title"])
    kind_tag = {
        "案例素材": "#案例素材", "数据素材": "#数据素材", "政策素材": "#政策素材",
        "技术原理素材": "#技术原理素材", "行业观点素材": "#行业观点素材",
    }.get(sub, "#素材库")
    tags = concrete_tags(crime, tech, coins, chains, kind_tag)
    archive_fname = f"{date}_{make_theme(item['title'])}"
    core = [
        "原始事件：" + item["title"][:80],
        "提炼方向：" + focus,
        "重要程度：" + importance(item["score"]),
    ]
    if text and "FETCH_ERR" not in text:
        core.append("正文要点：" + quote[:130])
    md = f"""---
标题: {theme}
来源: 图链早报
来源链接: {item['url']}
发布时间: {item['time'][:10] if item.get('time') else date}
采集时间: {date}
一级分类: 素材库
二级分类: {sub}
关键词:{yaml_list([theme, focus])}
标签:{yaml_list(tags)}
涉及犯罪:{yaml_list(crime)}
涉及技术:{yaml_list(tech)}
涉及币种:{yaml_list(coins)}
涉及链:{yaml_list(chains)}
重要程度: {importance(item['score'])}
适用场景:
 - 公众号文章
 - 公安培训
 - 行业研究
关联内容:{yaml_list(['[[' + l + ']]' for l in links] + [f'[[{archive_fname}]]'])}
---

# {theme}

## 核心要点

{chr(10).join('- ' + c for c in core)}

## 关键信息

- 原始标题：{item['title']}
- 来源分类：{item['category']}（score {item['score']}）
- 发布时间：{item.get('time', date)}
- 提炼主题：{focus}

## 可引用内容

"{quote}"

## 原文

提炼自图链早报 {date} 原始归档 [[{archive_fname}]]，原始链接：{item['url']}
"""
    p = LIB / sub / fname
    p.parent.mkdir(parents=True, exist_ok=True)
    for old in LIB.glob(f"*/{fname}"):
        if old != p:
            old.unlink()
    p.write_text(md, encoding="utf-8")
    return fname


counts = {"archive": 0, "refine": 0}
for date in sorted(data):
    for item in data[date]:
        write_archive(date, item)
        counts["archive"] += 1
        for d, key, sub, theme, focus in REFINE:
            if d == date and key in item["title"]:
                write_refined(date, item, sub, theme, focus)
                counts["refine"] += 1

processed = sorted(data.keys())
(HANDOFF / "processed_dates.json").write_text(json.dumps(processed, ensure_ascii=False, indent=1), encoding="utf-8")
print("DONE", counts, "dates", len(processed))
