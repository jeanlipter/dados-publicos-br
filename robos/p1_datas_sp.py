"""Pergunta 1 (SP): data exata de cada pagamento às empresas punidas × período da punição (API do TCE-SP)."""
import requests, re, unicodedata, pandas as pd
from concurrent.futures import ThreadPoolExecutor
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120"}
def slug(s): return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()).strip("-")
def dig(s): return re.sub(r"\D", "", str(s))
p1 = pd.read_csv("dl/dados-pontos/p1_empresa_punida.csv.gz", sep=";", dtype={"cnpj": str})
p1 = p1[p1.uf == "SP"].copy(); p1["cnpj"] = p1.cnpj.map(dig).str.zfill(14)
p1["ini_d"] = pd.to_datetime(p1.inicio, dayfirst=True, errors="coerce"); p1["fim_d"] = pd.to_datetime(p1.fim, dayfirst=True, errors="coerce")
alvos = {(slug(m), a) for m, anos in zip(p1.mun, p1.anos.astype(str)) for a in re.findall(r"\d{4}", anos)}
def mes(t):
    m, a, k = t
    for _ in range(3):
        try:
            r = requests.get(f"https://transparencia.tce.sp.gov.br/api/json/despesas/{m}/{a}/{k}", headers=UA, timeout=180)
            if r.status_code == 200: return [dict(x, _mun=m) for x in r.json()]
        except Exception: pass
    return []
with ThreadPoolExecutor(10) as ex:
    linhas = [x for l in ex.map(mes, [(m, a, k) for m, a in alvos for k in range(1, 13)]) for x in l]
d = pd.DataFrame(linhas)
d["cnpj"] = d.id_fornecedor.map(dig).str.zfill(14)
d = d[d.cnpj.isin(set(p1.cnpj)) & d.evento.astype(str).str.contains("Pag", case=False)]
d["data"] = pd.to_datetime(d.dt_emissao_despesa, dayfirst=True, errors="coerce")
d["v"] = pd.to_numeric(d.vl_despesa.astype(str).str.replace(".", "", regex=False).str.replace(",", "."), errors="coerce")
p1["m"] = p1.mun.map(slug)
j = d.merge(p1[["m", "cnpj", "empresa", "cadastro", "categoria", "inicio", "fim", "ini_d", "fim_d"]], left_on=["_mun", "cnpj"], right_on=["m", "cnpj"])
j["durante"] = (j.data >= j.ini_d) & (j.fim_d.isna() | (j.data <= j.fim_d))
r = j.groupby(["m", "cnpj", "empresa", "cadastro", "categoria", "inicio", "fim"]).apply(lambda g: pd.Series({"pago_total": g.v.sum(), "pago_durante": g[g.durante].v.sum(), "pagamentos_durante": int(g.durante.sum()), "primeiro_durante": g[g.durante].data.min(), "ultimo_durante": g[g.durante].data.max()})).reset_index()
r = r.sort_values("pago_durante", ascending=False)
r.to_csv("site_dados/p1_sp_datas.csv.gz", sep=";", index=False)
out = ["# Pergunta 1 — SP com data exata dos pagamentos\n", f"Casos de SP na lista: {len(p1)} · pagamentos achados: {len(d):,}",
       f"Casos com pagamento DURANTE a punição: {(r.pago_durante > 0).sum()} · R$ {r.pago_durante.sum():,.2f}",
       f"Casos em que todo pagamento foi ANTES ou DEPOIS da punição: {(r.pago_durante == 0).sum()} (saem da lista)\n",
       r[r.pago_durante > 0].head(25)[["m", "empresa", "cadastro", "categoria", "inicio", "fim", "pagamentos_durante", "pago_durante", "primeiro_durante", "ultimo_durante"]].to_markdown(index=False, floatfmt=",.2f")]
open("relatorios/p1_sp_datas.md", "w").write("\n".join(out) + "\n"); print("\n".join(out)[:3000])
