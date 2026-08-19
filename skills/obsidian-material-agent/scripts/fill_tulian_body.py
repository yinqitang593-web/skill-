# -*- coding: utf-8 -*-
"""Fill empty tulian bodies from the earlier full-page text cache using body slicing."""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

work = Path(r"C:\Users\admin\AppData\Local\Temp\obsidian-material-agent")
work.mkdir(parents=True, exist_ok=True)
new = json.loads((work / "tulian_cache2.json").read_text(encoding="utf-8"))
old = json.loads((work / "tulian_cache.json").read_text(encoding="utf-8"))

STARTS = ["深潮 TechFlow 消息", "BlockBeats 消息", "Odaily星球日报消息", "Odaily 星球日报", "消息，", "PANews", "Foresight News"]
ENDS = ["原文链接", "添加收藏", "分享社交媒体", "AI 解读", "相关阅读", "推荐阅读", "免责声明", "更多&", "点击查看"]


def slice_body(text):
    text = re.sub(r"\s+", " ", text)
    pos = [text.find(m) for m in STARTS]
    pos = [p for p in pos if p >= 0]
    if not pos:
        return ""
    start = min(pos)
    end = len(text)
    for m in ENDS:
        p = text.find(m, start)
        if p >= 0:
            end = min(end, p)
    body = text[start:end].strip(" ,，。;；")
    return body


filled = 0
for d, items in new.items():
    old_items = old.get(d, [])
    for i, it in enumerate(items):
        if it.get("body_len", 0) > 50:
            continue
        oi = old_items[i] if i < len(old_items) else {}
        old_text = oi.get("text", "")
        if old_text and "FETCH_ERR" not in old_text and len(old_text) > 120:
            body = slice_body(old_text)
            if len(body) >= 60:
                it["body"] = body
                it["quote"] = body[:180]
                it["body_len"] = len(body)
                it["err"] = ""
                filled += 1
                continue
        it["err"] = it.get("err") or "正文抓取失败"
        it["quote"] = it["title"]

(work / "tulian_cache2.json").write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
print("FILLED", filled, "total", sum(len(v) for v in new.values()))
