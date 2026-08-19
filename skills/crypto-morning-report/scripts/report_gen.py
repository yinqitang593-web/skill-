import json, urllib.request, http.cookiejar, sys, re
sys.stdout.reconfigure(encoding='utf-8')
TARGET_DATE = sys.argv[1] if len(sys.argv) > 1 else "2026-07-21"
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
login = json.dumps({"emailOrLdapLoginId":"3138580844@qq.com","password":"807821tyqT"}).encode()
opener.open(urllib.request.Request("http://localhost:5678/rest/login",data=login,headers={"Content-Type":"application/json"},method="POST"))
auth_c = None
for c in cj:
    if c.name == "n8n-auth": auth_c = c.value; break
req = urllib.request.Request("http://localhost:5678/rest/projects/JysAHuy9qvF5KHxM/data-tables/NL1Rn4kbgdHQZB0G/rows")
req.add_header("Cookie",f"n8n-auth={auth_c}")
all_a = json.loads(opener.open(req).read().decode())["data"]["data"]
COMP = {"七星实验室","Beosin","Bitrace","BlockSec","成都链安","慢雾科技","Certik","派盾","零时科技","链析加密实验室","无糖反网络犯罪研究中心","中科链源","比特丛林","库珀恒安科技"}
PROC = {"最高人民检察院","四川检察","成都检察","重庆检事儿","检察日报","中国检察官"}
P1 = {"最高人民检察院","最高人民法院","公安部","公安部刑侦局","公安部网安局","公安部经侦局","公安部新闻传媒","中国禁毒"}
def st(src):
    if src in COMP: return "竞品公众号"
    if src in PROC: return "检察院体系公众号"
    if src in P1: return "公安体系公众号"
    if "禁毒" in src: return "公安体系公众号"
    if "反诈" in src or "反电信网络诈骗" in src or "终结诈骗" in src: return "反诈公众号"
    if any(k in src for k in ["公安","警方"]): return "公安体系公众号"
    return "其他分类"
CRIME = r"诈骗|电信诈骗|网络诈骗|刷单诈骗|刷单返利|杀猪盘|资金盘|杀洋盘|博彩诈骗|投资诈骗|虚假投资|虚拟币诈骗|币圈诈骗|NFT诈骗|空投诈骗|钱包诈骗|授权诈骗|假钱包|假交易所|冒充客服|冒充公检法|贷款诈骗|兼职诈骗|征婚诈骗|婚恋诈骗|退款诈骗|机票退改签|快递理赔|AI换脸诈骗|AI语音诈骗|养老诈骗|网络赌博|境外赌博|私彩|百家乐|六合彩|赌球|私彩平台|赌博平台|菠菜|赌场|博彩|网赌|赌博|跑分|跑分平台|第四方支付|四方支付|地下钱庄|地下结算|涉诈资金|非法资金|虚拟币洗钱|USDT洗钱|OTC洗钱|现金兑换|银行卡洗钱|代收代付|卡农|洗钱团伙|转账团伙|黑灰产|黑产|灰产|黑色产业|灰色产业|犯罪团伙|犯罪集团|黑工作室|黑客团伙|诈骗团伙|洗钱团伙|引流团伙|技术团伙|卡商|料商|号商|码商|接码平台|发卡平台|批量注册|引流软件|短信群发|电话轰炸|群控|GOIP|VOIP|短信平台|短信接口|批量营销|营销号|账号交易|账号买卖|账号租赁|账号出租|账号回收|实名账号|实名卡|实名手机卡|银行卡买卖|银行卡出租|手机卡买卖|电话卡|两卡犯罪|断卡|断流|黑卡|白卡|数据泄露|个人信息|公民信息|信息泄露|撞库|拖库|数据交易|数据买卖|暗网交易|非法获取|非法出售|隐私数据|实名信息|网络犯罪|跨境犯罪|跨境电诈|缅北|妙瓦底|柬埔寨诈骗|菲律宾诈骗|金三角|诈骗园区|回流人员|境外犯罪|刑侦|经侦|网安|反诈中心|国家反诈中心|打击治理|专项打击|打击整治|集中收网|刑拘|移送审查|勒索软件|Ransomware|APT|恶意合约|恶意签名|恶意授权|供应链攻击|RPC污染|钓鱼攻击|闪电贷|重入攻击|私钥泄露|权限劫持|安全事件|漏洞利用|被盗|资产被盗|攻击事件|破获|抓获|查处|打掉|告破|侦破|逮捕|起诉|审判|判刑|立案|专项行动|打击|犯罪|作案手法|洗钱|网赌|赌博|毒品|贩毒|黑客|盗取|非法集资|地下钱庄|走私|反诈|预警|涉案|水军|刷单|刷量|引流|猫池|接码|数据泄露|撞库|社工|养号|爬虫|网络黑产|侵犯隐私|违法|电诈|警情|案情|嫌犯|嫌疑人|在逃|通缉|落网|抓捕|伏法|拘留|取保候审|搜查|扣押|冻结|查封|赃款|赃物|追缴|退赔|涉案资金"
CRYPTO = r"虚拟货币|加密货币|数字货币|比特币|以太坊|USDT|BTC|ETH|区块链|链上|矿机|挖矿|涉币|加密资产|Defi|NFT|USDC|TRC20|ERC20|TRON|BSC"
EXCL = r"见义勇为|良法善治|要素填进去|勇攀高峰|征文选登|招聘|辅警|气象|天气|防汛|救灾|救援|溺水|行情分析|BTC行情|ETH行情|价格预测|技术分析|K线|山寨币|币价|ETF|牛市|空投教程|项目融资|融资公告|新品发布|路线图|生态建设|交易策略|投资建议|DeFi收益|Staking|GameFi|RWA"
def ct(title):
    if "诈骗" in title or "杀猪盘" in title or "冒充客服" in title or "冒充公检法" in title or "刷单" in title: return "诈骗"
    if "洗钱" in title or "跑分" in title or "非法换汇" in title or "对敲" in title or "第四方支付" in title or "四方支付" in title or "代收代付" in title or "地下钱庄" in title: return "洗钱"
    if "网赌" in title or "赌博" in title or "博彩" in title or "私彩" in title or "赌球" in title or "百家乐" in title or "六合彩" in title: return "网络赌博"
    if "传销" in title or "资金盘" in title or "非法集资" in title: return "传销/非法集资"
    if "毒品" in title or "贩毒" in title: return "毒品犯罪"
    if "走私" in title or "矿机" in title: return "走私"
    if "黑灰产" in title or "黑产" in title or "灰产" in title or "个人信息" in title or "数据泄露" in title or "暗网" in title or "撞库" in title or "接码" in title or "猫池" in title or "黑卡" in title: return "黑灰产"
    if "盗窃" in title or "调包" in title: return "盗窃"
    return "其他"
def inc(art):
    t, src = art["title"], art["source"]
    tp = st(src)
    if tp == "竞品公众号": return True
    if re.search(EXCL, t): return False
    hc = bool(re.search(CRIME, t))
    if src in P1: return hc
    if tp == "反诈公众号": return hc
    if tp == "检察院体系公众号": return hc
    return hc and bool(re.search(CRYPTO, t))
def gs(a):
    s = a.get("summary","")
    if s and s != "点击阅读" and len(s) >= 80: return s[:150] if len(s)>150 else s
    c = a.get("content","")
    t = re.sub(r'!\[.*?\]\(.*?\)',"",c); t = re.sub(r'\[(.*?)\]\(.*?\)',r"\1",t)
    t = re.sub(r'[#*]',"",t); t = re.sub(r'\n+',"\n",t).strip()
    ps = [p.strip() for p in t.split("\n") if p.strip() and len(p.strip())>20]
    for p in ps:
        if p and len(p)>=80: return p[:150] if len(p)>150 else p
    cb = " ".join(ps)
    return (cb[:147]+"...") if len(cb)>150 else (cb if cb else a["title"])
def is_crypto(art):
    return bool(re.search(CRYPTO, art["title"])) or st(art["source"]) == "竞品公众号"
TD = TARGET_DATE
day_a = [a for a in all_a if a["date"] == TD]
tr = len(day_a)
matched = [a for a in day_a if inc(a)]
seen = set()
deduped = []
for a in matched:
    if a["link"] not in seen: seen.add(a["link"]); deduped.append(a)
arts = deduped
with open(rf"C:\Users\admin\AppData\Local\Temp\morning_report_{TD}.json", "w", encoding="utf-8") as _f:
    json.dump(arts, _f, ensure_ascii=False, indent=2)
if len(arts) == 0:
    lines = ["《涉币相关公众号早报》","",f"日期：{TD[:4]} 年 {int(TD[5:7])} 月 {int(TD[8:10])} 日","",f"采集概况：总读取文章数 {tr}，筛选推送文章数 0，涉及公众号 0 个","","来源分类统计："]
    for cat in ["竞品公众号","公安体系公众号","检察院体系公众号","反诈公众号","其他分类"]:
        lines.append(f"  {cat}：0 篇")
    lines.extend(["","内容主题统计：","  涉币犯罪：0 篇","  监管政策：0 篇","  链上安全：0 篇","  行业动态：0 篇","  技术研究：0 篇","  风险提示：0 篇","","【涉币犯罪】","暂无相关内容。","","【其他涉币内容】","暂无相关内容。"])
    print("\n".join(lines))
    exit()
ca = arts
oa = []
stc = {}
for a in arts:
    t = st(a["source"]); stc[t] = stc.get(t,0) + 1
srcs = set(a["source"] for a in arts)
lines = ["《涉币相关公众号早报》","",f"日期：{TD[:4]} 年 {int(TD[5:7])} 月 {int(TD[8:10])} 日","",f"采集概况：总读取文章数 {tr}，筛选推送文章数 {len(arts)}，涉及公众号 {len(srcs)} 个","","来源分类统计："]
for cat in ["竞品公众号","公安体系公众号","检察院体系公众号","反诈公众号","其他分类"]:
    lines.append(f"  {cat}：{stc.get(cat,0)} 篇")
lines.extend(["","内容主题统计：",f"  涉币犯罪：{len(ca)} 篇","  监管政策：0 篇","  链上安全：0 篇","  行业动态：0 篇","  技术研究：0 篇","  风险提示：0 篇",""])
lines.append("【涉币犯罪】"); lines.append("")
for a in ca:
    lines.append(f"标题：《{a['title']}》")
    lines.append(f"来源公众号：{a['source']}")
    lines.append(f"来源类别：{st(a['source'])}")
    lines.append(f"发布时间：{a['date']}")
    lines.append(f"犯罪类型：{ct(a['title'])}")
    lines.append(f"内容简述：{gs(a)}")
    lines.append(f"文章链接：{a['link']}")
    lines.append("")
lines.append("【其他涉币内容】")
crypto_oa = [a for a in arts if is_crypto(a) and ct(a["title"]) == "其他"]
if crypto_oa:
    lines.append("")
    for a in crypto_oa:
        lines.append(f"标题：《{a['title']}》")
        lines.append(f"来源公众号：{a['source']}")
        lines.append(f"来源类别：{st(a['source'])}")
        lines.append(f"发布时间：{a['date']}")
        lines.append(f"内容简述：{gs(a)}")
        lines.append(f"文章链接：{a['link']}")
        lines.append("")
else:
    lines.append("暂无相关内容。")
print("\n".join(lines))
