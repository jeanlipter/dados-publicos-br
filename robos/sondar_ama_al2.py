# Usa o proprio formulario publico de calendario do diario de Alagoas para achar a edicao de um dia. So estrutura.
import requests, re
H={"User-Agent":"Mozilla/5.0 (dados publicos; cadeaemenda)"}
s=requests.Session(); s.headers.update(H)
t=s.get("https://www.diariomunicipal.com.br/ama/",timeout=90).text
f=re.search(r'<form name="calendar".*?</form>',t,re.S).group(0)
campos=dict(re.findall(r'name="(calendar\[[^\]]+\])"[^>]*?value="([^"]*)"',f))
campos.update({"calendar[day]":"24","calendar[month]":"4","calendar[year]":"2026"})
x=s.post("https://www.diariomunicipal.com.br/ama/materia/calendario",data=campos,timeout=90)
out=[f"campos={sorted(campos)}",f"st={x.status_code} tipo={x.headers.get('content-type')} len={len(x.content)} final={x.url}", x.text[:800] if "json" in x.headers.get("content-type","") else str(sorted(set(re.findall(r'download/edicao/(\w+)',x.text)))[:10])]
open("relatorios/sondar_ama_al2.md","w").write("\n".join(out))
