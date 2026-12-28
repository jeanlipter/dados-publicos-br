# Segunda leva Fiorilli: prefeituras que o mapa de plataformas marcou como Fiorilli mas ainda sem JSON coletado.
# Testa a base de transparência a partir do endereço do mapa (mesmo servidor, portas comuns, links da página).
# Guarda SÓ CNPJ de 14 dígitos e valor (nenhum nome, nenhum CPF).
import re, time, requests, urllib3, os
SUF = "4" if os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted" else "3"
import pandas as pd
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
D = pd.read_csv("site_dados/plataformas_prefeituras_sem_empresa.csv.gz", sep=";")
D = D[D.plataforma == "fiorilli"]
try:
    J = pd.read_csv("site_dados/fiorilli_bases_descobertas.csv.gz", sep=";")
    D = D[~D.set_index(["uf", "mun"]).index.isin(J.set_index(["uf", "mun"]).index)]
except Exception:
    pass
print("a testar:", len(D), flush=True)


def url_desp(base, ano, emp, mes_fim):
    return (base + "/VersaoJson/Despesas/?ConectarExercicio=%s&Listagem=DespesasGerais&DiaInicioPeriodo=01&MesInicialPeriodo=01"
            "&DiaFinalPeriodo=31&MesFinalPeriodo=%s&Ano=%s&Empresa=%s&MostrarFornecedor=True&MostraDadosConsolidado=True"
            "&UFParaFiltroCOVID=&MostrarCNPJFornecedor=True&ApenasIDEmpenho=False") % (ano, mes_fim, ano, emp)


def json_ok(base):
    for emp in ("1", "2", "3", "4", "5"):
        for ano in (2025, 2024):
            try:
                r = requests.get(url_desp(base, ano, emp, "02"), headers=H, timeout=60, verify=False)
                if r.ok and r.text.strip()[:1] == "[" and len(r.json()) > 0:
                    return emp
            except Exception:
                pass
    return None


def bases_de(url):
    p = urlparse(url)
    host = p.hostname or ""
    out = []
    if "/transparencia" in p.path.lower():
        seg = p.path.lower().split("/transparencia")[0]
        out.append("%s://%s%s/transparencia" % (p.scheme, p.netloc, seg))
    if re.match(r"^\d+\.\d+\.\d+\.\d+$", host) or "fiorilli" in host or "siafic" in host or "scpiweb" in host:
        for sc, port in (("http", 8079), ("http", 8080), ("http", 8081), ("http", 8076), ("http", 8078), ("https", 8443),
                         ("https", 8447), ("https", 8445), ("http", 5661), ("http", 5662), ("http", 80), ("https", 443)):
            out.append("%s://%s:%s/transparencia" % (sc, host, port))
    return out


def links(url):
    try:
        t = requests.get(url, headers=H, timeout=25, verify=False).text
    except Exception:
        return []
    o = []
    for h in re.findall(r'href="(https?://[^"]+)"', t):
        if re.search(r"versaojson|/transparencia|siafic|fiorilli|:80[0-9]{2}", h, re.I):
            o += bases_de(h)
    return o


def descobre(r):
    vistas = []
    for b in bases_de(r.endereco) + links(r.endereco):
        if b in vistas:
            continue
        vistas.append(b)
        e = json_ok(b)
        if e:
            print("achou", r.uf, r.mun, b, flush=True)
            return {"uf": r.uf, "mun": r.mun, "base": b, "emp": e}
    return None


with ThreadPoolExecutor(16) as ex:
    achados = [x for x in ex.map(descobre, D.itertuples()) if x]
B = pd.DataFrame(achados, columns=["uf", "mun", "base", "emp"])
print("Fiorilli achados (2a leva):", len(B), flush=True)
B.to_csv("site_dados/fiorilli%s_bases_descobertas.csv.gz" % SUF, sep=";", index=False, compression="gzip")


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
                continue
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
P.to_csv("site_dados/fiorilli%s_pix_pares.csv.gz" % SUF, sep=";", index=False, compression="gzip")
tot = P.pago.sum() if len(P) else 0
open("relatorios/fiorilli_mapa%s.md" % SUF, "w").write("# Fiorilli 2a leva\n\nPrefeituras com JSON aberto: %d · emenda PIX paga a empresas: R$ %.0f\n" % (len(B), tot))
print("fim", len(B), tot)
