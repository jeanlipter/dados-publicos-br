# Fornecedores pagos por prefeituras que usam o portal SCPI (<cidade>.scpiweb.com.br), página pública "Despesas por Fornecedor".
# Para não publicar nome de pessoa física, guarda só a IMPRESSÃO (sha1) do nome normalizado, que a identificação compara com a razão social das empresas candidatas.
import requests, re, io, hashlib, unicodedata, urllib3, time
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
def norm(s): return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper())).strip()
def chave(s): return hashlib.sha1(re.sub(r"\b(LTDA|ME|EPP|EIRELI|S A|SA|MEI)\b", "", norm(s)).replace(" ", "").encode()).hexdigest()[:16]
E = pd.read_csv("site_dados/pix_extratos_empresas.csv.gz", sep=";", dtype=str, usecols=["uf", "mun"]).drop_duplicates()
E = E[E.uf.isin(["AP", "RR", "TO", "MA", "PI", "AM", "PA", "AC", "RO", "BA", "AL", "CE"])]
def campos(t): return dict(re.findall(r'<input[^>]*name="(__[A-Z]+)"[^>]*value="([^"]*)"', t))
DBG, L = [], []
def um(r):
    slug = norm(r.mun).lower().replace(" ", "")
    b = f"https://{slug}.scpiweb.com.br/transparencia"
    s = requests.Session(); s.headers.update(H)
    try:
        x = s.get(f"{b}/", timeout=30, verify=False)
        if x.status_code != 200 or "SCPI" not in x.text: return []
    except Exception: return []
    out = []
    for ano in range(2020, 2027):
        try:
            f = campos(x.text)
            x = s.post(f"{b}/", data={**f, "__EVENTTARGET": "btnCallBackTrocaEntExercicio", "cmbExercicio": str(ano), "cmbExercicio_VI": str(ano)}, timeout=60, verify=False)
            p = s.get(f"{b}/DespesasPorEntidade.aspx", timeout=90, verify=False)
            f2 = campos(p.text)
            c = s.post(f"{b}/DespesasPorEntidade.aspx", data={**f2, "__EVENTTARGET": "", "btnExportarCSV": "CSV"}, timeout=180, verify=False)
            txt = c.content.decode("utf-8", "replace") if c.content[:3] != b"\xef\xbb\xbf" else c.content[3:].decode("utf-8", "replace")
            if "<html" in txt[:500].lower(): DBG.append(f"{slug} {ano}: export não veio CSV"); continue
            d = pd.read_csv(io.StringIO(txt), sep=None, engine="python", dtype=str)
            col = next((k for k in d.columns if re.search(r"descri|fornec|nome|credor", k, re.I)), d.columns[1])
            for nome in d[col].dropna(): out.append({"uf": r.uf, "mun": r.mun, "ano": ano, "chave": chave(nome)})
            DBG.append(f"{slug} {ano}: {len(d)} fornecedores · colunas {list(d.columns)[:6]}")
        except Exception as e:
            DBG.append(f"{slug} {ano}: erro {type(e).__name__}")
    print("ok", r.uf, r.mun, len(out), flush=True)
    return out
with ThreadPoolExecutor(6) as ex:
    for res in ex.map(um, [r for _, r in E.iterrows()]): L += res
D = pd.DataFrame(L).drop_duplicates() if L else pd.DataFrame(columns=["uf", "mun", "ano", "chave"])
D.to_csv("site_dados/fornecedores_scpi.csv.gz", sep=";", index=False, compression="gzip")
rel = ["# Fornecedores das prefeituras com portal SCPI (só impressão do nome)\n", f"Prefeituras: {D.groupby(['uf','mun']).ngroups if len(D) else 0} · registros {len(D)}", D.groupby("uf").mun.nunique().to_string() if len(D) else "", "\n## Diagnóstico\n" + "\n".join(DBG[:60])]
open("relatorios/fornecedores_scpi.md", "w").write("\n".join(rel)); print("\n".join(rel))
