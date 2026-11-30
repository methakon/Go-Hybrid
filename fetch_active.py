import json,urllib.request,datetime,re,sys
now=datetime.datetime.utcnow()
out=[]
for page in range(1,7):
    u=f"https://www.kaggle.com/api/v1/competitions/list?page={page}&sortBy=recentlyCreated"
    try:
        r=urllib.request.Request(u,headers={"User-Agent":"curl/8"})
        d=json.load(urllib.request.urlopen(r,timeout=45))
    except Exception as e:
        print("ERR page",page,type(e).__name__,e); break
    if not d: break
    for c in d:
        dl=c.get("deadline") or ""
        try:
            dt=datetime.datetime.strptime(dl[:19],"%Y-%m-%d %H:%M:%S")
        except Exception:
            continue
        if dt>now:
            out.append((dt,c.get("ref"),c.get("reward"),c.get("teamCount")))
out.sort()
print("ACTIVE_FUTURE",len(out))
for dt,ref,rw,tc in out:
    print(dt.date(),"|",ref,"|",rw,"|",tc)
json.dump([[str(a),b,c,d] for a,b,c,d in out],open("active_comps.json","w"),indent=1)
