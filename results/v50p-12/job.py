import json,urllib.request,urllib.parse,re,html
h={"User-Agent":"OmniIntelBot/1.0 (https://github.com; contact: omni@local)","Api-User-Agent":"OmniIntelBot/1.0","Accept-Language":"zh-CN,zh;q=0.9,en;q=0.8"}
u="https://github.com/trending?since=daily"
items=[]; err=""
try:
    req=urllib.request.Request(u,headers=h)
    b=urllib.request.urlopen(req,timeout=60).read()
    try: t=b.decode("utf-8")
    except: t=b.decode("latin-1","ignore")
    try: J=json.loads(t)
    except: J={}
    import re
    for m in re.finditer(r'href="/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)"',t):
      i=m.group(1)
      if i.count('/')==1: items.append({'id':i,'title':i,'url':'https://github.com/'+i})
except Exception as e:
    err=str(e)[:180]
seen=set(); out=[]
for x in items:
    if not isinstance(x,dict): continue
    k=str(x.get("id") or x.get("title") or "")
    if not k or k in seen: continue
    seen.add(k); out.append(x)
json.dump({"lane":12,"domain":"web_github_trend","category":"web","url":u,"count":len(out),"error":err if not out else "","items":out[:6000]},open("BLINDSPOT_SHARD.json","w"),ensure_ascii=False)
