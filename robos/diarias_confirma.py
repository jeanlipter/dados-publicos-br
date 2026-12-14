"""Confirma no arquivo anual do TCE-SP (com elemento e histórico) o que são os pagamentos aos prefeitos."""
import os, io, re, zipfile, requests, unicodedata, time
import pandas as pd
ANO = int(os.environ["ANO"]); UA = {"User-Agent": "Mozilla/5.0"}
def n(s): return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
NOMES = r"REGINALDO ELOY MARCOMINI|RODRIGO MARCOMINI DOS REIS|ANDRE GIOVANNI PESSUTO CANDIDO|JOAO PAULO SALES CANTARELLA"
url = f"https://transparencia.tce.sp.gov.br/sites/default/files/conjunto-dados/despesas-{ANO}.zip"
arq = f"/tmp/d{ANO}.zip"; tam = int(requests.head(url, headers=UA, timeout=60).headers.get("Content-Length", 0))
for t in range(30):
    feito = os.path.getsize(arq) if os.path.exists(arq) else 0
    if tam and feito >= tam: break
    try:
        with requests.get(url, headers={**UA, "Range": f"bytes={feito}-"}, stream=True, timeout=600) as r, open(arq, "ab") as f:
            for c in r.iter_content(1 << 20): f.write(c)
    except Exception as e: print("retoma", feito, e); time.sleep(5)
z = zipfile.ZipFile(arq); nome = z.namelist()[0]
partes = []
for ch in pd.read_csv(z.open(nome), sep=";", encoding="latin-1", dtype=str, chunksize=500000):
    cm = [c for c in ch.columns if "municipio" in c.lower()][0]
    ch = ch[ch[cm].map(n).isin(["MACEDONIA", "FERNANDOPOLIS"])]
    if len(ch): partes.append(ch)
d = pd.concat(partes); cols = list(d.columns)
cf = next(c for c in cols if c.lower() in ("ds_despesa",) or "fornecedor" in c.lower() or "credor" in c.lower())
x = d[d[cf].map(n).str.contains(NOMES)]
out = [f"# Confirmação {ANO} — pagamentos aos prefeitos (arquivo anual TCE-SP)\n", f"Colunas: {cols}", f"Linhas: {len(x)}"]
ce = next((c for c in cols if "elemento" in c.lower()), None); ch_ = next((c for c in cols if "historico" in c.lower()), None)
ct = next((c for c in cols if c.lower().startswith("tp_despesa")), None); cv = next(c for c in cols if c.lower().startswith("vl_"))
cm = [c for c in cols if "municipio" in c.lower()][0]
x = x.assign(v=pd.to_numeric(x[cv].str.replace(".", "", regex=False).str.replace(",", "."), errors="coerce"))
if ct: x = x[x[ct].map(n).str.contains("PAG")]
for (mun, nomep), g in x.groupby([cm, cf]):
    out.append(f"\n## {mun} — {nomep}: pago R$ {g.v.sum():,.2f} em {len(g)} pagamentos")
    if ce: out.append(g.groupby(ce).v.agg(["sum", "count"]).to_markdown(floatfmt=",.2f"))
    out.append("Valores mais comuns: " + ", ".join(f"R$ {k:,.2f} ×{c}" for k, c in g.v.value_counts().head(8).items()))
    if ch_: out.append("\nHistóricos (amostra):\n" + "\n".join("- " + re.sub(r"\d{3}\.\d{3}\.\d{3}-\d{2}", "[CPF oculto]", str(h))[:300] for h in g[ch_].dropna().unique()[:15]))
open(f"relatorios/diarias_confirma_{ANO}.md", "w").write("\n".join(out))
