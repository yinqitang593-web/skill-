import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")

with open(r"C:\Users\admin\AppData\Local\Temp\all_articles.json","r",encoding="utf-8") as f:
    all_a=json.load(f)

COMP={"七星实验室","Beosin","Bitrace","BlockSec","成都链安","慢雾科技","Certik","派盾","零时科技","链析加密实验室","无糖反网络犯罪研究中心","中科链源","比特丛林","库珀恒安科技"}
PROC={"最高人民检察院","四川检察","成都检察","重庆检事儿","检察日报","中国检察官"}
P1_SET={"最高人民检察院","最高人民法院","公安部","公安部刑侦局","公安部网安局","公安部经侦局","公安部新闻传媒","中国禁毒"}

def cls(src):
    if src in COMP: return "竞品公众号"
    if src in PROC: return "检察院体系公众号"
    if "禁毒" in src: return "公安体系公众号"
    if "反诈" in src or "反电信网络诈骗" in src or "终结诈骗" in src: return "反诈公众号"
    if any(k in src for k in ["公安","警方"]): return "公安体系公众号"
    return "其他分类"

CRIME=r"破获|抓获|查处|打掉|告破|侦破|逮捕|起诉|审判|判刑|立案|专项行动|打击|犯罪|作案手法|诈骗|洗钱|网赌|赌博|毒品|贩毒|黑客|盗取|非法集资|地下钱庄|跑分|走私|反诈|预警|涉案|黑灰产|黑产|暗网|水军|刷单|刷量|引流|号商|猫池|接码|数据泄露|撞库|社工|养号|爬虫|网络黑产|个人信息|侵犯隐私|违法|电诈|警情|案情|嫌犯|嫌疑人|在逃|通缉|落网|抓捕|伏法"
CRYPTO=r"虚拟货币|加密货币|数字货币|比特币|以太坊|USDT|BTC|ETH|区块链|链上|矿机|挖矿|涉币|加密资产|Defi|NFT|USDC|TRC20|ERC20|TRON|BSC"
EXCL=r"见义勇为|良法善治|要素填进去|勇攀高峰|征文选登|招聘|辅警|气象|天气|防汛|救灾|救援|溺水"

def ctype(t):
    if "诈骗" in t: return "诈骗"
    if "洗钱" in t or "非法换汇" in t or "对敲" in t: return "洗钱"
    if "网赌" in t or "赌博" in t or "博彩" in t: return "网络赌博"
    if "传销" in t or "资金盘" in t or "非法集资" in t: return "传销/非法集资"
    if "毒品" in t or "贩毒" in t: return "毒品犯罪"
    if "走私" in t or "矿机" in t: return "走私"
    if "个人信息" in t or "数据泄露" in t: return "黑灰产"
    if "盗窃" in t or "调包" in t: return "盗窃"
    return "其他"

def inc(a):
    t,s=a["title"],a["source"]
    tp=cls(s)
    if tp=="竞品公众号": return True
    if re.search(EXCL,t): return False
    hc=bool(re.search(CRIME,t))
    if s in P1_SET: return hc
    if tp=="反诈公众号": return hc
    if tp=="检察院体系公众号": return hc
    return hc and bool(re.search(CRYPTO,t))

def is_cr(a):
    return bool(re.search(CRYPTO,a["title"])) or cls(a["source"])=="竞品公众号"

def gs(a):
    s=a.get("summary","")
    if s and s!="点击阅读" and len(s)>=80:
        return s[:150] if len(s)>150 else s
    c=a.get("content","")
    t=re.sub(r"!\[.*?\]\(.*?\)","",c)
    t=re.sub(r"\[(.*?)\]\(.*?\)",r"\1",t)
    t=re.sub(r"[#*]","",t)
    t=re.sub(r"\n+","\n",t).strip()
    ps=[p.strip() for p in t.split("\n") if p.strip() and len(p.strip())>20]
    for p in ps:
        if p and len(p)>=80:
            return p[:150] if len(p)>150 else p
    cb=" ".join(ps)
    if len(cb)>150: return cb[:147]+"..."
    if cb: return cb
    return a["title"]

for TD in ["2026-08-18","2026-08-19"]:
    da=[a for a in all_a if a["date"]==TD]
    tr=len(da)
    ma=[a for a in da if inc(a)]
    seen=set()
    de=[]
    for a in ma:
        if a["link"] not in seen: seen.add(a["link"]);de.append(a)
    arts=de
    ym=int(TD[5:7]);dd=int(TD[8:10])
    lines=[f"《涉币相关公众号早报》","",f"日期：{TD[:4]} 年 {ym:02d} 月 {dd:02d} 日","",
        f"采集概况：总读取文章数 {tr}，筛选推送文章数 {len(arts)}，涉及公众号 {len(set(a['source'] for a in arts))} 个","",
        "来源分类统计："]
    sc={}
    for a in arts:
        t=cls(a["source"]);sc[t]=sc.get(t,0)+1
    for c in ["竞品公众号","公安体系公众号","检察院体系公众号","反诈公众号","其他分类"]:
        lines.append(f"  {c}：{sc.get(c,0)} 篇")
    lines.extend(["","内容主题统计：",f"  涉币犯罪：{len(arts)} 篇",
        "  监管政策：0 篇","  链上安全：0 篇","  行业动态：0 篇","  技术研究：0 篇","  风险提示：0 篇","",
        "【涉币犯罪】"])
    if arts:
        lines.append("")
        for a in arts:
            lines.append(f"标题：《{a['title']}》")
            lines.append(f"来源公众号：{a['source']}")
            lines.append(f"来源类别：{cls(a['source'])}")
            lines.append(f"发布时间：{a['date']}")
            lines.append(f"犯罪类型：{ctype(a['title'])}")
            lines.append(f"内容简述：{gs(a)}")
            lines.append(f"文章链接：{a['link']}")
            lines.append("")
    else:
        lines.append("暂无相关内容。")
        lines.append("")
    lines.append("【其他涉币内容】")
    coa=[a for a in arts if is_cr(a) and ctype(a['title'])=="其他"]
    if coa:
        lines.append("")
        for a in coa:
            lines.append(f"标题：《{a['title']}》")
            lines.append(f"来源公众号：{a['source']}")
            lines.append(f"来源类别：{cls(a['source'])}")
            lines.append(f"发布时间：{a['date']}")
            lines.append(f"内容简述：{gs(a)}")
            lines.append(f"文章链接：{a['link']}")
            lines.append("")
    else:
        lines.append("暂无相关内容。")
    print("\n".join(lines))
    if TD=="2026-08-18": print("")
