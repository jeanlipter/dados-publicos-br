# Descobre portais Fiorilli (dados abertos "VersaoJson") ligados nos sites das prefeituras que ainda têm pagamento de emenda PIX
# sem empresa identificada, em qualquer estado, e coleta a emenda PIX (FONTE_STN 1.706) paga a EMPRESAS.
# Guarda SÓ o CNPJ de 14 dígitos e o valor: nenhum nome (empresário individual usa nome de pessoa) e nenhum CPF.
import re, time, requests, unicodedata, urllib3, zipfile, os
import pandas as pd
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}


def slug(n):
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", str(n)).encode("ascii", "ignore").decode().lower())


def norm(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()).strip()


G = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";")
G = G[~G.mun.str.startswith("ESTADO")]
SITES = {}
try:
    z = zipfile.ZipFile(os.path.expanduser("~/pntp_2026.zip"))
    nm = [n for n in z.namelist() if "avalia" in n.lower() and n.lower().endswith((".xlsx", ".csv"))][0]
    A = pd.read_excel(z.open(nm)) if nm.endswith("xlsx") else pd.read_csv(z.open(nm), sep=None, engine="python")
    A.columns = [c.lower() for c in A.columns]
    A = A[A.esfera.astype(str).str.contains("unic", case=False) & A.poder.astype(str).str.contains("xecut", case=False)]
    for u, n, s in zip(A.uf, A.nome, A.site):
        SITES.setdefault((u, norm(re.sub(r"^(Prefeitura Municipal|Município) d[eoa]s? ", "", str(n), flags=re.I))), str(s))
except Exception as e:
    print("sem PNTP", e)


def url_desp(base, ano, emp, mes_fim):
    return (f"{base}/VersaoJson/Despesas/?ConectarExercicio={ano}&Listagem=DespesasGerais&DiaInicioPeriodo=01&MesInicialPeriodo=01"
            f"&DiaFinalPeriodo=31&MesFinalPeriodo={mes_fim}&Ano={ano}&Empresa={emp}&MostrarFornecedor=True&MostraDadosConsolidado=True"
            f"&UFParaFiltroCOVID=&MostrarCNPJFornecedor=True&ApenasIDEmpenho=False")


def json_ok(base):
    for emp in ("2", "1", "3"):
        try:
            r = requests.get(url_desp(base, 2025, emp, "01"), headers=H, timeout=120, verify=False)
            if r.ok and r.text.strip()[:1] == "[" and len(r.json()) > 0:
                return emp
        except Exception:
            pass
    return None


def descobre(r):
    uf, mun = r.uf, r.mun
    cands = [SITES.get((uf, mun)), f"https://www.{slug(mun)}.{uf.lower()}.gov.br/", f"https://{slug(mun)}.{uf.lower()}.gov.br/"]
    bases = set()
    for c in [c for c in cands if c and c != "nan"]:
        try:
            t = requests.get(c if c.startswith("http") else "https://" + c, headers=H, timeout=25, verify=False).text
        except Exception:
            continue
        for h in re.findall(r'href="(https?://[^"]+)"', t):
            if re.search(r"versaojson|/transparencia/?$|:80[0-9]{2}/transparencia|siafic|fiorilli", h, re.I):
                p = urlparse(h)
                seg = p.path.lower().split("/transparencia")[0] if "/transparencia" in p.path.lower() else ""
                bases.add(f"{p.scheme}://{p.netloc}{seg}/transparencia")
        if bases:
            break
    for b in bases:
        e = json_ok(b)
        if e:
            return {"uf": uf, "mun": mun, "base": b, "emp": e}
    return None


with ThreadPoolExecutor(16) as ex:
    achados = [x for x in ex.map(descobre, [r for _, r in G.iterrows()]) if x]
B = pd.DataFrame(achados, columns=["uf", "mun", "base", "emp"])
print("Fiorilli achados:", len(B), flush=True)
B.to_csv("site_dados/fiorilli_bases_descobertas.csv.gz", sep=";", index=False, compression="gzip")


def dig(s):
    return re.sub(r"\D", "", str(s or ""))


def num(s):
    s = str(s or "0").strip()
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return 0.0


def pega(base, ano, emp):
    for t in (0, 15, 45):
        time.sleep(t)
        try:
            r = requests.get(url_desp(base, ano, emp, "12"), headers=H, timeout=1200, verify=False)
            if r.ok and r.text.strip()[:1] == "[":
                return r.json()
        except Exception:
            pass
    return None


def cidade(row):
    out = []
    for ano in (2023, 2024, 2025, 2026):
        for x in pega(row.base, ano, row.emp) or []:
            doc = dig(x.get("CNPJFORNECEDOR") or x.get("CNPJ") or x.get("CPFFORMATADO") or "")
            if len(doc) != 14:
                continue  # pessoa física: nada é guardado
            if not str(x.get("FONTE_STN", "")).replace(".", "").startswith("1706"):
                continue
            out.append({"uf": row.uf, "ano": ano, "mun": row.mun, "cnpj": doc, "pago": num(x.get("PAGO") or x.get("VALORPAGO") or 0)})
    print("ok", row.uf, row.mun, len(out), flush=True)
    return out


L = []
if len(B):
    with ThreadPoolExecutor(8) as ex:
        L = [l for ls in ex.map(cidade, B.itertuples()) for l in ls]
P = pd.DataFrame(L, columns=["uf", "ano", "mun", "cnpj", "pago"])
if len(P):
    P = P.groupby(["uf", "ano", "mun", "cnpj"]).pago.sum().reset_index()
    P = P[P.pago > 0]
P.to_csv("site_dados/fiorilli2_pix_pares.csv.gz", sep=";", index=False, compression="gzip")
rel = ["# Portais Fiorilli descobertos nos sites das prefeituras com emenda PIX ainda sem empresa\n",
       f"Prefeituras com JSON aberto: {len(B)} · emenda PIX paga a empresas: R$ {P.pago.sum() if len(P) else 0:,.0f}",
       B.groupby("uf").size().to_string() if len(B) else ""]
open("relatorios/fiorilli_descobre.md", "w").write("\n".join(rel))
print("\n".join(rel))
