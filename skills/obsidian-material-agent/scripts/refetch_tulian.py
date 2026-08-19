# -*- coding: utf-8 -*-
"""Refetch tulian news pages and extract only article body paragraphs."""
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding="utf-8")

handoff = Path(r"D:\早报\图链早报抓取\get_news\handoff")
work = Path(r"C:\Users\admin\AppData\Local\Temp\obsidian-material-agent")
work.mkdir(parents=True, exist_ok=True)

BOILER = [
    "登录", "注册", "首页", "全部文章", "深度", "专访", "数据情报站", "7x24h快讯",
    "最新活动", "Download on the App Store", "扫码下载", "个人中心", "退出登录",
    "密码登录", "邮箱快捷登录", "验证码", "获取验证码", "忘记密码", "分享至",
    "分享文章链接", "分享图文海报", "添加收藏", "原文链接", "收藏", "更多",
    "免责声明", "原文链接", "复制链接", "推荐阅读", "相关阅读", "热门推荐",
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"})
    return urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")


def clean(s):
    s = s.replace("&quot;", '"').replace("&amp;", "&").replace("&gt;", ">").replace("&lt;", "<").replace("&nbsp;", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def extract_body(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "iframe", "nav", "header", "footer", "button", "aside"]):
        tag.decompose()
    container = soup.find("article")
    if not container:
        for div in soup.find_all("div"):
            cls = " ".join(div.get("class", []))
            if re.search(r"(article|content|detail|news|post|body)", cls, re.I):
                container = div
                break
    if not container:
        container = soup
    paras = []
    for p in container.find_all("p"):
        t = clean(p.get_text(" ", strip=True))
        if len(t) >= 25:
            paras.append(t)
    if not paras:
        for node in container.find_all(["div", "span"]):
            t = clean(node.get_text(" ", strip=True))
            if 40 <= len(t) <= 400:
                paras.append(t)
    # drop boilerplate paragraphs and trailing recommendation blocks
    kept = []
    for p in paras:
        if any(b in p for b in BOILER):
            continue
        kept.append(p)
    if not kept:
        return "", ""
    body = "\n\n".join(kept)
    quote = kept[0] if kept else ""
    return body, quote


out = {}
for jf in sorted(handoff.glob("*.json")):
    if not re.match(r"\d{4}-\d{2}-\d{2}\.json$", jf.name):
        continue
    data = json.loads(jf.read_text(encoding="utf-8"))
    d = data["date"]
    items = []
    for it in data.get("items", []):
        try:
            html = fetch(it["url"])
            body, quote = extract_body(html)
            err = ""
        except Exception as e:
            body, quote, err = "", "", f"{type(e).__name__}: {e}"
        items.append({
            "title": it["title"], "category": it["category"], "score": it["score"],
            "url": it["url"], "time": it.get("beijing_time", ""),
            "body": body, "quote": quote, "err": err, "body_len": len(body),
        })
        time.sleep(0.2)
    out[d] = items
    print(d, [("OK" if i["body_len"] > 50 else "SHORT", i["body_len"]) for i in items], flush=True)

(work / "tulian_cache2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("CACHE2_OK", sum(len(v) for v in out.values()))
