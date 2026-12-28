# Sonda: resultado da busca pública de emendas federais no Portal da Transparência do MA (só estrutura e contagem).
import requests, re, urllib3, json
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
s = requests.Session(); s.headers.update(H)
b = "https://www.transparencia.ma.gov.br/app/v2/emendasfederais"
p = s.get(b, timeout=60, verify=False).text
out = []
sel = re.findall(r'<select[^>]*name="(\w+)"[^>]*>(.*?)</select>', p, re.S)
for n, body in sel: out.append(f"select {n}: " + ", ".join(re.findall(r'<option[^>]*value="([^"]*)"', body)[:15]))
for meth in ["get", "post"]:
    try:
        d = {"ano": "2024", "tipo": "", "autor": "", "limite": "100"}
        r = s.get(b + "/pesquisar", params=d, timeout=90, verify=False) if meth == "get" else s.post(b + "/pesquisar", data=d, timeout=90, verify=False)
        t = r.text
        th = [re.sub(r"<[^>]+>|\s+", " ", x).strip() for x in re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)]
        ncnpj = len(re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", t)); ntr = len(re.findall(r"<tr", t))
        out.append(f"{meth}: {r.status_code} {len(t)} bytes · colunas: {th[:25]} · linhas: {ntr} · CNPJs: {ncnpj}")
        out.append("links de exportar/detalhe: " + str(sorted(set(re.findall(r'href="([^"]*(?:json|csv|xls|detalh|export)[^"]*)"', t, re.I)))[:10]))
    except Exception as e:
        out.append(f"{meth} erro {e}")
open("relatorios/sondar_ma_emendas.md", "w").write("\n".join(out)); print("\n".join(out))
