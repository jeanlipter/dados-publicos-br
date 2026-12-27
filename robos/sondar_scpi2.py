# Sonda: como a exportação pública do SCPI responde (tipo, tamanho, cabeçalho) — sem guardar nomes.
import requests, re, urllib3
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
b = "https://altoalegre.scpiweb.com.br/transparencia"
def todos(t):
    d = {}
    for tag in re.findall(r"<input[^>]*>", t):
        n = re.search(r'name="([^"]+)"', tag); v = re.search(r'value="([^"]*)"', tag)
        if n and not re.search(r'type="(submit|image|button)"', tag): d[n.group(1)] = v.group(1) if v else ""
    return d
out = []
s = requests.Session(); s.headers.update(H)
p = s.get(f"{b}/DespesasPorEntidade.aspx", timeout=90, verify=False)
f = todos(p.text)
btn = re.findall(r"<[^>]*btnExportarCSV[^>]*>", p.text)[:3]
out.append("botão: " + " || ".join(x[:300] for x in btn))
for nome, data in [("A campo", {**f, "btnExportarCSV": "CSV"}), ("B target", {**f, "__EVENTTARGET": "btnExportarCSV", "__EVENTARGUMENT": ""}),
                   ("C image", {**f, "btnExportarCSV.x": "5", "btnExportarCSV.y": "5"}), ("D target Click", {**f, "__EVENTTARGET": "btnExportarCSV", "__EVENTARGUMENT": "Click"})]:
    r = s.post(f"{b}/DespesasPorEntidade.aspx", data=data, timeout=120, verify=False)
    ct = r.headers.get("content-type", ""); cd = r.headers.get("content-disposition", "")
    ini = r.content[:200].decode("utf-8", "replace")
    linhas = r.content.count(b"\n")
    out.append(f"{nome}: {r.status_code} {ct} {cd} · {len(r.content)} bytes · {linhas} linhas · html? {'<html' in ini.lower()} · primeira linha: {ini.splitlines()[0][:120] if not '<html' in ini.lower() and ini else ''}")
open("relatorios/sondar_scpi2.md", "w").write("\n".join(out)); print("\n".join(out))
