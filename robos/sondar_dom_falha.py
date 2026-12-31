# Diagnostico das falhas dos diarios: o que o calendario e o arquivo respondem. So estrutura.
import requests, re, datetime as dt
H={"User-Agent":"Mozilla/5.0 (dados publicos; cadeaemenda)"}
out=[]
for cod in ["bahia","amurc","fgm","amr","aprece"]:
    s=requests.Session(); s.headers.update(H); base=f"https://www.diariomunicipal.com.br/{cod}/"
    try:
        t=s.get(base,timeout=90).text
        c=dict(re.findall(r'name="(calendar\[[^\]]+\])"[^>]*?value="([^"]*)"',re.search(r'<form name="calendar".*?</form>',t,re.S).group(0)))
        for n in range(8):
            d=dt.date(2026,6,17)-dt.timedelta(days=n)
            c.update({"calendar[day]":str(d.day),"calendar[month]":str(d.month),"calendar[year]":str(d.year)})
            x=s.post(base+"materia/calendario",data=c,timeout=90)
            linha=f"{cod} {d} cal st={x.status_code} {x.headers.get('content-type','')[:20]}"
            if "json" in x.headers.get("content-type",""):
                j=x.json(); linha+=" chaves=%s n=%d"%(sorted(j), len(j.get("edicao") or []))
                for e in (j.get("edicao") or [])[:1]:
                    u=j["url_arquivos"]+e["link_diario"]+".pdf"
                    p=s.get(u,timeout=120); linha+=f" | pdf st={p.status_code} {p.headers.get('content-type','')[:30]} len={len(p.content)} ini={p.content[:5]!r} url={u}"
            else: linha+=" "+" ".join(re.sub("<[^>]+>"," ",x.text).split())[:120]
            out.append(linha)
    except Exception as e: out.append(f"{cod} ERRO {type(e).__name__} {str(e)[:120]}")
open("relatorios/sondar_dom_falha.md","w").write("\n".join(out))
