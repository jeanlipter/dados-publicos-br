"""Testa, a partir da maquina no Brasil, as fontes que bloqueavam acesso de fora do pais."""
import requests, time
FONTES = {
    "MG dados abertos": "https://dados.mg.gov.br/api/3/action/package_show?id=portal_emendas_federais",
    "MG emendas PIX (pagamentos)": "https://dados.mg.gov.br/dataset/9e3deefc-d3ef-440e-837b-d1dbcbefb104/resource/f6e520ae-4b12-4dcb-bf13-cb93a126ae45/download/pagamentos.csv",
    "MG TCE": "https://www.tce.mg.gov.br/",
    "RS TCE dados": "https://dados.tce.rs.gov.br/api/3/action/package_search?rows=1",
    "RS empenhos municipais": "https://dados.tce.rs.gov.br/dados/municipal/empenhos/",
    "SC dados abertos": "https://dados.sc.gov.br/api/3/action/package_search?rows=1",
    "SC TCE": "https://www.tcesc.tc.br/",
    "SC transparencia": "https://www.transparencia.sc.gov.br/",
    "TO TCE": "https://www.tceto.tc.br/",
    "TO transparencia": "https://www.transparencia.to.gov.br/",
    "AP dados abertos": "https://dados.ap.gov.br/",
    "Macapa transparencia": "https://macapa.ap.gov.br/",
    "GO TCM": "https://www.tcmgo.tc.br/",
    "MA TCE": "https://www.tcema.tc.br/",
}
H = {"User-Agent": "Mozilla/5.0 (cade-a-emenda; dados publicos)"}
linhas = ["# Fontes testadas a partir do Brasil", "", f"Data: {time.strftime('%Y-%m-%d %H:%M')} (UTC)", "",
          "| Fonte | Resultado | Tamanho | Tempo |", "|---|---|---|---|"]
try:
    ip = requests.get("https://api.ipify.org", timeout=15).text
    linhas.insert(3, f"IP de saida: {ip}\n")
except Exception:
    pass
for nome, url in FONTES.items():
    t = time.time()
    try:
        r = requests.get(url, headers=H, timeout=40, stream=True)
        tam = len(r.raw.read(200_000, decode_content=True))
        res = f"HTTP {r.status_code}"
    except Exception as e:
        res, tam = f"erro: {type(e).__name__}", 0
    linhas.append(f"| {nome} | {res} | {tam:,} | {time.time()-t:.1f}s |")
    print(linhas[-1], flush=True)
open("relatorios/sondar_brasil.md", "w").write("\n".join(linhas) + "\n")
