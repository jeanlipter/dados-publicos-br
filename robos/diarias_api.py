import re, requests, html, json, unicodedata
from concurrent.futures import ThreadPoolExecutor
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
S = requests.Session(); S.headers.update(UA)
def n(s): return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
out = ["# Diárias — API do TCE-SP (despesas por mês) + busca do Diário Oficial\n"]
def salva(): open("relatorios/diarias_api.md", "w").write("\n".join(out)[:400000])
PREF = {"macedonia": r"MARCOMINI", "fernandopolis": r"CANTARELLA|PESSUTO"}
def mes(a):
    mun, ano, m = a
    for t in range(3):
        try:
            r = S.get(f"https://transparencia.tce.sp.gov.br/api/json/despesas/{mun}/{ano}/{m}", timeout=180)
            if r.status_code == 200: return (mun, ano, m, r.json())
        except Exception: pass
    return (mun, ano, m, None)
tarefas = [(mu, a, m) for mu in PREF for a in [2023, 2024, 2025, 2026] for m in range(1, 13)]
with ThreadPoolExecutor(8) as ex: res = list(ex.map(mes, tarefas))
linhas = []
for mun, ano, m, js in res:
    if not js: continue
    for d in js: d.update(_mun=mun, _ano=ano, _mes=m); linhas.append(d)
out.append(f"Registros baixados: {len(linhas)} · meses sem resposta: {sum(1 for r in res if r[3] is None)}")
if linhas: out.append(f"Campos: {list(linhas[0].keys())}")
salva()
import pandas as pd
df = pd.DataFrame(linhas)
cf = next((c for c in df.columns if "fornecedor" in c.lower() and "nm" in c.lower()), None)
cv = next((c for c in df.columns if c.lower().startswith("vl")), None)
ce = next((c for c in df.columns if c.lower() == "evento"), None)
df["v"] = pd.to_numeric(df[cv].astype(str).str.replace(".", "", regex=False).str.replace(",", "."), errors="coerce").fillna(0)
for mun, rx in PREF.items():
    x = df[(df._mun == mun) & df[cf].map(n).str.contains(rx)]
    out.append(f"\n## {mun.title()}: lançamentos em nome do prefeito: {len(x)}")
    if len(x):
        g = x.groupby(["_ano", ce] if ce else ["_ano"]).v.agg(["sum", "count"])
        out.append(g.to_markdown(floatfmt=",.2f"))
        cols = [c for c in x.columns if c not in ("v",) and not c.startswith("id_")]
        out.append(x[cols].head(60).to_markdown(index=False))
    # também quem recebe "DIARIA" no nome do evento/histórico, se houver
salva()
# Diário Transparente: função loadSitePublish
r = S.get("https://diariotransparente.com.br/publicacoes", timeout=60)
srcs = re.findall(r'<script[^>]*src="([^"]+)"', r.text)
for s in srcs + ["__inline__"]:
    tx = r.text if s == "__inline__" else S.get(requests.compat.urljoin(r.url, s), timeout=60).text
    i = tx.find("loadSitePublish")
    while i != -1:
        out.append(f"\n### {s} @ {i}\n```\n{tx[max(0,i-300): i+2500]}\n```")
        i = tx.find("loadSitePublish", i + 2500)
salva()
