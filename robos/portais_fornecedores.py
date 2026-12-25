# Lista oficial de portais de transparência (PNTP/Atricon, dados abertos) -> descobre qual fornecedor de sistema cada prefeitura usa
# nos 13 estados sem dados abertos do Tribunal de Contas. Só lê a página inicial pública de cada portal.
import requests, zipfile, io, os, re, json, collections
import subprocess, sys
try:
    import openpyxl  # noqa
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "--user", "-q", "openpyxl"], check=True); import site, importlib; importlib.reload(site)
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
UFS = ["AC", "AL", "BA", "GO", "MA", "MT", "PA", "PI", "RO", "RR", "SC", "SE", "TO"]
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
z = os.path.expanduser("~/pntp_2026.zip")
if not os.path.exists(z):
    with requests.get("https://cdn.atricon.org.br/2026/11/dados_pntp_2026.zip", headers=H, stream=True, timeout=900) as r:
        r.raise_for_status(); open(z, "wb").write(r.content)
Z = zipfile.ZipFile(z)
nome = next(n for n in Z.namelist() if re.search(r"avaliacoes_pntp_\d+\.xlsx$", n))
A = pd.read_excel(io.BytesIO(Z.read(nome)))
rel = [f"# Portais das prefeituras e seus fornecedores (PNTP 2026)\n", f"Arquivo: {nome} · {len(A):,} linhas · colunas: {', '.join(map(str, A.columns))}\n"]
low = {c: str(c).lower() for c in A.columns}
if not any(re.search(r"link|url|endere|site|portal", low[c]) for c in A.columns):
    rel.append("Sem coluna de link. Arquivos do pacote:\n" + "\n".join(Z.namelist()[:60]))
    rel.append("\nPrimeiras linhas:\n" + A.head(3).T.to_string()[:3000])
    open("relatorios/portais_fornecedores.md", "w").write("\n".join(rel)); raise SystemExit(0)
c_uf = next(c for c in A.columns if low[c] in ("uf", "sigla_uf", "estado") or "uf" == low[c][-2:])
c_url = next(c for c in A.columns if re.search(r"link|url|endere|site|portal", low[c]))
c_ent = next(c for c in A.columns if re.search(r"entidade|nome|orgao|órgão", low[c]))
cand = [c for c in A.columns if re.search(r"poder|esfera|tipo", low[c])]
B = A[A[c_uf].astype(str).str.upper().isin(UFS)].copy()
for c in cand: rel.append(f"Valores de {c}: {B[c].astype(str).value_counts().head(8).to_dict()}")
B = B[B[c_ent].astype(str).str.contains(r"prefeitura|munic[ií]pio de", case=False, regex=True)]
rel.append(f"\nPrefeituras nos 13 estados: {len(B):,} · com link: {B[c_url].notna().sum():,}")
SINAIS = {"Fiorilli": r"fiorilli|scpi|VersaoJson|siafic", "Betha": r"betha", "IPM": r"ipm\.com\.br|atende\.net", "Elotech": r"elotech|oxy\.elotech",
          "Assessor Público": r"assessorpublico|assessor p[uú]blico", "Portal Fácil": r"portalfacil", "Agili": r"agili", "Megasoft": r"megasoft",
          "Publicsoft": r"publicsoft", "Govbr/Ágil": r"agilblu|govbr", "Esportal": r"esportal", "ABASE": r"abase", "Sonner": r"sonner",
          "Thema": r"thema", "Equiplano": r"equiplano", "Tinus": r"tinus", "Prodata": r"prodata", "IGM": r"igm\b", "Aspec": r"aspec",
          "Link3": r"transparencia\.net\.br|link3", "Cr2": r"cr2\.com|portalcr2", "Futura": r"futurasistemas|futura", "Nucleo": r"nucleogov|núcleo",
          "Sistemas Siga": r"sigaweb", "Inovar": r"inovarsistemas", "Template": r"municipioonline|munic[ií]pio online", "Governa": r"governa"}
def olha(x):
    i, u = x
    u = str(u).strip()
    if not u.startswith("http"): u = "http://" + u
    try:
        r = requests.get(u, headers=H, timeout=40, allow_redirects=True)
        t = (r.url + " " + r.text[:400000]).lower()
        achou = [k for k, p in SINAIS.items() if re.search(p, t, re.I)]
        return i, r.url, r.status_code, ",".join(achou[:3])
    except Exception as e:
        return i, u, "ERRO", ""
with ThreadPoolExecutor(24) as ex:
    res = list(ex.map(olha, [(i, u) for i, u in B[c_url].items() if pd.notna(u)]))
R = pd.DataFrame(res, columns=["i", "url_final", "status", "fornecedor"]).set_index("i")
B = B.join(R)
B["forn1"] = B.fornecedor.fillna("").str.split(",").str[0].replace("", "não identificado")
B[[c_uf, c_ent, c_url, "url_final", "status", "fornecedor"]].rename(columns={c_uf: "uf", c_ent: "entidade", c_url: "url"}).to_csv(
    "site_dados/portais_prefeituras_13uf.csv.gz", sep=";", index=False, compression="gzip")
rel.append("\n## Fornecedor mais comum (todos os 13 estados)\n" + B.forn1.value_counts().head(25).to_string())
rel.append("\n## Por estado (3 mais comuns)\n" + "\n".join(f"- {uf}: " + ", ".join(f"{k} {v}" for k, v in g.forn1.value_counts().head(4).items()) for uf, g in B.groupby(c_uf)))
open("relatorios/portais_fornecedores.md", "w").write("\n".join(rel))
