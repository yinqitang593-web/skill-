#!/usr/bin/env python3
"""Write morning-report filtered articles into the Obsidian vault by category.

Usage:
  python write_to_obsidian.py                # today (Asia/Shanghai)
  python write_to_obsidian.py 2026-07-30     # specific date

Data source priority:
  1. n8n Data Table (localhost:5678)
  2. local temp file all_articles.json
"""

import http.cookiejar
import json
import os
import re
import sys
import urllib.request
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")

# ---------- Config ----------
VAULT = os.environ.get("OBSIDIAN_VAULT", r"C:\Users\admin\Desktop\素材积累\安全类文章观点积累")
MORNING_REPORT_DIR = os.environ.get("MORNING_REPORT_DIR", r"C:\Users\admin\AppData\Local\Temp")
TEMP_JSON = r"C:\Users\admin\AppData\Local\Temp\all_articles.json"
N8N_BASE = "http://localhost:5678"
N8N_LOGIN = {"emailOrLdapLoginId": "3138580844@qq.com", "password": "807821tyqT"}
N8N_TABLE = "/rest/projects/JysAHuy9qvF5KHxM/data-tables/NL1Rn4kbgdHQZB0G/rows"

OBSIDIAN_FOLDERS = [
    "行业知识",
    "defi黑客类",
    "物理攻击",
    "涉币相关法律类",
    "黑灰产业务",
    "钓鱼诈骗",
    "地址投毒",
    "盗窃相关文章",
    "纯观点积累类",
]

COMP = {
    "七星实验室", "Beosin", "Bitrace", "BlockSec", "成都链安", "慢雾科技",
    "Certik", "派盾", "零时科技", "链析加密实验室", "无糖反网络犯罪研究中心",
    "中科链源", "比特丛林", "库珀恒安科技",
}
PROC = {
    "最高人民检察院", "四川检察", "成都检察", "重庆检事儿",
    "检察日报", "中国检察官",
}
P1 = {
    "最高人民检察院", "最高人民法院", "公安部", "公安部刑侦局", "公安部网安局",
    "公安部经侦局", "公安部新闻传媒", "中国禁毒",
}

CRIME = r"破获|抓获|查处|打掉|告破|侦破|逮捕|起诉|审判|判刑|立案|专项行动|打击|犯罪|作案手法|诈骗|洗钱|网赌|赌博|毒品|贩毒|黑客|盗取|非法集资|地下钱庄|跑分|走私|反诈|预警|涉案|黑灰产|黑产|暗网|水军|刷单|刷量|引流|号商|猫池|接码|数据泄露|撞库|社工|养号|爬虫|网络黑产|个人信息|侵犯隐私|违法|电诈|警情|案情|嫌犯|嫌疑人|在逃|通缉|落网|抓捕|伏法"
CRYPTO = r"虚拟货币|加密货币|数字货币|比特币|以太坊|USDT|BTC|ETH|区块链|链上|矿机|挖矿|涉币|加密资产|Defi|DeFi|NFT|USDC|TRC20|ERC20|TRON|BSC"
EXCL = r"见义勇为|良法善治|要素填进去|勇攀高峰|征文选登|招聘|辅警|气象|天气|防汛|救灾|救援|溺水"


def cls(src):
    """Source category used by the morning-report filter."""
    if src in COMP:
        return "竞品公众号"
    if src in PROC:
        return "检察院体系公众号"
    if "禁毒" in src:
        return "公安体系公众号"
    if "反诈" in src or "反电信网络诈骗" in src or "终结诈骗" in src:
        return "反诈公众号"
    if any(k in src for k in ["公安", "警方"]):
        return "公安体系公众号"
    return "其他分类"


def ctype(title):
    """Crime type label used in morning reports."""
    if any(k in title for k in ["诈骗", "杀猪盘", "冒充客服", "冒充公检法", "刷单"]):
        return "诈骗"
    if any(k in title for k in ["洗钱", "非法换汇", "对敲", "第四方支付", "跑分", "地下钱庄"]):
        return "洗钱"
    if any(k in title for k in ["网赌", "赌博", "博彩", "赌球", "盲盒"]):
        return "网络赌博"
    if any(k in title for k in ["传销", "资金盘", "非法集资"]):
        return "传销/非法集资"
    if any(k in title for k in ["毒品", "贩毒"]):
        return "毒品犯罪"
    if any(k in title for k in ["走私", "矿机"]):
        return "走私"
    if any(k in title for k in ["个人信息", "数据泄露", "黑灰产"]):
        return "黑灰产"
    if any(k in title for k in ["盗窃", "调包"]):
        return "盗窃"
    return "其他"


def inc(art):
    """P0-P4 morning-report inclusion rule."""
    t, s = art["title"], art["source"]
    tp = cls(s)
    if tp == "竞品公众号":
        return True
    if re.search(EXCL, t):
        return False
    hc = bool(re.search(CRIME, t))
    if s in P1:
        return hc
    if tp in ("反诈公众号", "检察院体系公众号"):
        return hc
    return hc and bool(re.search(CRYPTO, t))


def is_crypto(art):
    return bool(re.search(CRYPTO, art["title"])) or cls(art["source"]) == "竞品公众号"


def gs(a):
    """80-150 char summary."""
    s = a.get("summary", "")
    if s and s != "点击阅读" and len(s) >= 80:
        return s[:150] if len(s) > 150 else s
    c = a.get("content", "")
    t = re.sub(r"!\[.*?\]\(.*?\)", "", c)
    t = re.sub(r"\[(.*?)\]\(.*?\)", r"\1", t)
    t = re.sub(r"[#*]", "", t)
    t = re.sub(r"\n+", "\n", t).strip()
    ps = [p.strip() for p in t.split("\n") if p.strip() and len(p.strip()) > 20]
    for p in ps:
        if p and len(p) >= 80:
            return p[:150] if len(p) > 150 else p
    cb = " ".join(ps)
    if len(cb) > 150:
        return cb[:147] + "..."
    if cb:
        return cb
    return a["title"]


def classify_obsidian(title, source):
    """Classify an article into one of the Obsidian vault folders."""
    t = re.sub(r"\s+", "", title + " " + source)
    if any(k in t for k in ["地址投毒", "地址污染", "零转账"]):
        return "地址投毒"
    if any(k in t for k in ["DeFi", "defi", "黑客", "漏洞", "跨链桥", "智能合约",
                            "攻击分析", "0day", "GitHub投毒", "恶意合约", "安全事件",
                            "Rug Pull", "rug pull", "闪电贷", "私钥", "木马", "供应链攻击"]):
        return "defi黑客类"
    if any(k in t for k in ["绑架", "抢劫", "暴力", "袭击", "非法拘禁", "勒索", "谋害", "入室"]):
        return "物理攻击"
    if any(k in t for k in ["盗窃", "调包", "偷盗"]):
        return "盗窃相关文章"
    is_law_source = any(k in source for k in ["中国检察官", "检察日报", "最高人民检察", "最高人民法", "法院", "司法"])
    is_law_enforce = is_law_source or any(k in source for k in ["公安", "警方", "禁毒", "刑侦"])
    if is_law_source and any(k in t for k in [
        "专题", "举案明法", "司法认定", "罪责", "管辖", "定性", "规制", "评议", "听证",
        "犯罪记录", "再犯", "审查逮捕", "羁押", "司法解释", "辨析", "效力", "困境与对策",
    ]):
        return "涉币相关法律类"
    if any(k in t for k in ["洗钱", "赌博", "赌球", "跑分", "黑灰产", "毒品", "贩毒",
                            "涉毒", "铲毒", "电子烟", "替来他明", "第四方支付", "地下钱庄",
                            "盲盒", "庄家", "落网", "抓捕", "缅北", "非法集资", "资金盘",
                            "传销", "电信网络诈骗犯罪", "博彩"]):
        return "黑灰产业务"
    if is_law_enforce and any(k in t for k in ["执法", "破获", "命案", "刑侦", "积案", "在逃", "通缉", "嫌犯", "嫌疑人"]):
        return "涉币相关法律类"
    if any(k in t for k in ["诈骗", "反诈", "冒充公检法", "彩票", "刷单", "杀猪盘",
                            "电诈", "被骗", "代写代发", "SCI论文", "免费开店", "电话卡",
                            "假彩票", "冒充", "求职陷阱", "换汇诈骗", "劝阻", "预警"]):
        return "钓鱼诈骗"
    if any(k in t for k in ["观点", "评论", "通报", "纪实", "思考"]):
        return "纯观点积累类"
    if is_law_source:
        return "涉币相关法律类"
    if any(k in t for k in ["刑法", "司法", "法律", "管辖", "定性", "认定", "规制",
                            "审判", "判决", "司法解释", "监管", "执法", "罪责"]):
        return "涉币相关法律类"
    if any(k in source for k in ["Beosin", "BlockSec", "七星实验室", "Bitrace", "慢雾",
                                 "CertiK", "链析", "库珀", "成都链安", "无糖", "中科链源",
                                 "比特丛林", "派盾", "零时科技"]):
        return "行业知识"
    if any(k in t for k in ["合作", "联盟", "共建", "战略", "报告", "趋势", "行业", "动态"]):
        return "行业知识"
    return "行业知识"


def extract_content(a):
    """Full text with image proxies and markdown image syntax removed."""
    c = a.get("content", "")
    c = re.sub(r"!\[.*?\]\(.*?\)", "", c)
    c = re.sub(r"https?://ezpovnwd\.sealoshzh\.site/(img|link)-proxy/[^\s\)]+", "", c)
    c = re.sub(r"\n{3,}", "\n\n", c).strip()
    if not c or len(c) < 50:
        return a.get("summary", "")
    lines = c.split("\n")
    cleaned = [l for l in lines if "link-proxy" not in l and "img-proxy" not in l]
    return "\n".join(cleaned).strip()


def safe_filename(title):
    name = re.sub(r'[\\/:*?"<>|]', "_", title)
    name = re.sub(r"\s+", " ", name).strip()
    if len(name) > 80:
        name = name[:77] + "..."
    return name + ".md"


def fetch_from_n8n():
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    login = json.dumps(N8N_LOGIN).encode()
    opener.open(
        urllib.request.Request(
            N8N_BASE + "/rest/login",
            data=login,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
    )
    auth_c = None
    for c in cj:
        if c.name == "n8n-auth":
            auth_c = c.value
            break
    req = urllib.request.Request(N8N_BASE + N8N_TABLE)
    req.add_header("Cookie", f"n8n-auth={auth_c}")
    payload = json.loads(opener.open(req).read().decode())["data"]["data"]
    return payload


def load_articles():
    """Try n8n first, fall back to the local temp JSON."""
    try:
        arts = fetch_from_n8n()
        print("[data] loaded from n8n:", len(arts), "articles")
        return arts
    except Exception as e:
        print("[data] n8n unavailable:", e)
    if os.path.exists(TEMP_JSON):
        with open(TEMP_JSON, "r", encoding="utf-8") as f:
            arts = json.load(f)
        print("[data] loaded from temp file:", len(arts), "articles")
        return arts
    print("[data] no data source available", file=sys.stderr)
    sys.exit(1)


def build_existing_titles():
    existing = set()
    for folder in OBSIDIAN_FOLDERS:
        fp = os.path.join(VAULT, folder)
        if not os.path.exists(fp):
            continue
        for fname in os.listdir(fp):
            if not fname.endswith(".md"):
                continue
            try:
                with open(os.path.join(fp, fname), "r", encoding="utf-8") as f:
                    first = f.readline().strip()
                    if first.startswith("# "):
                        existing.add(first[2:].strip())
            except Exception:
                pass
    return existing


def title_exists(title, existing):
    if title in existing:
        return True
    for e in existing:
        if e.strip() == title.strip():
            return True
        if len(e) > 20 and len(title) > 20 and e[:25] == title[:25]:
            return True
    return False


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else date.today().isoformat()
    saved_path = os.path.join(MORNING_REPORT_DIR, f"morning_report_{target}.json")
    if os.path.exists(saved_path):
        with open(saved_path, "r", encoding="utf-8") as f:
            deduped = json.load(f)
        print(f"[data] loaded saved morning report: {len(deduped)} articles")
    else:
        all_articles = load_articles()
        day_articles = [a for a in all_articles if a.get("date") == target]
        print(f"[filter] date={target}, raw={len(day_articles)}")

        matched = [a for a in day_articles if inc(a)]
        seen = set()
        deduped = []
        for a in matched:
            link = a.get("link", "")
            if link and link in seen:
                continue
            seen.add(link)
            deduped.append(a)
        print(f"[filter] after P0-P4 + dedup: {len(deduped)}")

    existing = build_existing_titles()
    written = 0
    skipped_dup = 0
    by_folder = {}

    for a in deduped:
        title = a["title"]
        source = a["source"]
        folder = classify_obsidian(title, source)
        if title_exists(title, existing):
            print(f"[skip-dup] {title[:50]}")
            skipped_dup += 1
            continue

        content = extract_content(a)
        link = a.get("link", "")
        summary = a.get("summary", "")
        filename = safe_filename(title)
        filepath = os.path.join(VAULT, folder, filename)
        os.makedirs(os.path.join(VAULT, folder), exist_ok=True)

        md = f"# {title}\n\n"
        md += f"**来源公众号**：{source}\n\n"
        md += f"**发布日期**：{target}\n\n"
        md += f"**文章链接**：[{link}]({link})\n\n"
        if summary and summary != "点击阅读" and len(summary) >= 20:
            md += f"**原文摘要**：{summary}\n\n"
        md += "---\n\n"
        md += content if content else "(内容为空)"

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(md)
        written += 1
        by_folder[folder] = by_folder.get(folder, 0) + 1
        print(f"[write] [{folder}] {filename[:50]}")

    print()
    print("===== 写入完成 =====")
    print(f"日期: {target}")
    print(f"筛选文章: {len(deduped)} 篇")
    print(f"新写入: {written} 篇 | 跳过重复: {skipped_dup} 篇")
    if by_folder:
        print("分类分布:")
        for folder in OBSIDIAN_FOLDERS:
            if by_folder.get(folder):
                print(f"  {folder}: {by_folder[folder]} 篇")
    print(f"知识库路径: {VAULT}")


if __name__ == "__main__":
    main()
