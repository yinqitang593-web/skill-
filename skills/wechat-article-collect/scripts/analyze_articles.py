#!/usr/bin/env python3
"""
公众号文章分析脚本
用法: python3 analyze_articles.py [--crypto-only] [--output report.txt]

从Data Table读取数据, 进行虚拟币筛选、分类统计、生成报告。
"""
import json, sys, urllib.request, argparse
from datetime import datetime

N8N_URL = "http://localhost:5678"
EMAIL = "3138580844@qq.com"
PASSWORD = "807821tyqT"
PROJECT_ID = "JysAHuy9qvF5KHxM"
TABLE_ID = "NL1Rn4kbgdHQZB0G"

CRYPTO_KEYWORDS = r"比特币|以太坊|虚拟币|区块链|加密货币|数字货币|BTC|ETH|USDT|挖矿|矿机|币圈|山寨币|稳定币|DeFi|NFT|web3|空投"

def login():
    """登录n8n并返回cookie"""
    data = json.dumps({"emailOrLdapLoginId": EMAIL, "password": PASSWORD}).encode()
    req = urllib.request.Request(f"{N8N_URL}/rest/login", data=data,
        headers={"Content-Type": "application/json"})
    resp = urllib.request.urlopen(req)
    cookie = resp.headers.get_all('Set-Cookie')[0].split(';')[0]
    return cookie

def read_table(cookie):
    """读取Data Table全部行"""
    req = urllib.request.Request(
        f"{N8N_URL}/rest/projects/{PROJECT_ID}/data-tables/{TABLE_ID}/rows",
        headers={"Cookie": cookie, "Accept": "application/json"})
    resp = urllib.request.urlopen(req)
    data = json.loads(resp.read())
    rows = data.get("data", {}).get("data", data.get("data", []))
    return [r for r in rows if r.get("source") or r.get("title")]

def classify_crypto_type(text):
    """对虚拟币相关内容进行二级分类"""
    text = text.lower()
    categories = []
    if any(w in text for w in ["洗钱","换汇","对敲","资金通道"]):
        categories.append("洗钱/非法换汇")
    if any(w in text for w in ["网赌","赌博","投注"]):
        categories.append("网络赌博")
    if any(w in text for w in ["盗窃","被盗","黑客","钓鱼","私钥"]):
        categories.append("盗窃/黑客")
    if any(w in text for w in ["毒品","贩毒","毒资","涉毒"]):
        categories.append("毒品犯罪")
    if any(w in text for w in ["色情","涉黄"]):
        categories.append("色情犯罪")
    if any(w in text for w in ["矿机","走私","海关"]):
        categories.append("走私/矿机")
    if any(w in text for w in ["司法","裁判","司法解释","案例"]):
        categories.append("司法案例")
    if any(w in text for w in ["稳定币","脱锚"]):
        categories.append("稳定币风险")
    if not categories:
        categories.append("其他")
    return categories[0]

def main():
    parser = argparse.ArgumentParser(description="公众号文章分析工具")
    parser.add_argument("--crypto-only", action="store_true", help="只显示虚拟币相关内容")
    parser.add_argument("--output", type=str, help="输出文件路径")
    args = parser.parse_args()

    print("正在登录n8n...")
    cookie = login()
    
    print("读取Data Table...")
    rows = read_table(cookie)
    print(f"共 {len(rows)} 条记录\n")
    
    # 按来源统计
    sources = {}
    for r in rows:
        src = r.get("source", "未知")
        sources[src] = sources.get(src, 0) + 1
    
    print("=== 按来源统计 ===")
    for src, count in sorted(sources.items(), key=lambda x: -x[1]):
        print(f"  {src}: {count} 篇")
    
    # 虚拟币筛选
    crypto_rows = []
    for r in rows:
        text = (r.get("title","") + " " + r.get("summary","") + " " + (r.get("content","") or "")[:2000]).lower()
        if __import__("re").search(CRYPTO_KEYWORDS.lower(), text):
            crypto_rows.append(r)
    
    print(f"\n=== 涉虚拟币文章: {len(crypto_rows)} 篇 ===")
    
    if crypto_rows:
        # 按犯罪类型分类
        by_type = {}
        for r in crypto_rows:
            text = r.get("title","") + " " + (r.get("content","") or "")[:2000]
            ctype = classify_crypto_type(text)
            if ctype not in by_type: by_type[ctype] = []
            by_type[ctype].append(r)
        
        print("\n分类统计:")
        for ctype, articles in sorted(by_type.items(), key=lambda x: -len(x[1])):
            print(f"  [{ctype}] {len(articles)} 篇")
            for a in articles:
                print(f"    - {a.get('source','')}: {a.get('title','')[:40]}")
    
    if args.crypto_only and crypto_rows:
        lines = []
        lines.append(f"涉虚拟币文章报告 ({datetime.now().strftime('%Y-%m-%d')})")
        lines.append(f"共 {len(crypto_rows)} 篇\n")
        for r in crypto_rows:
            lines.append(f"【{r.get('source','')}】{r.get('title','')}")
            lines.append(f"  链接: {r.get('link','')}")
            lines.append(f"  日期: {r.get('date','')} {r.get('time','')}")
            lines.append("")
        report = "\n".join(lines)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"\n报告已保存到: {args.output}")
        else:
            print(f"\n{report}")

if __name__ == "__main__":
    main()
