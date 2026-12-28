# Elotech (oxy): API pública "Web Services" documentada para uso externo (/api/liquidacoes/pagas).
# Pega pagamentos com fonte de recurso da emenda PIX (STN x706) e guarda SÓ CNPJ de 14 dígitos + valor. Nada de nome nem CPF.
import re, time, requests, urllib3, json
import pandas as pd
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)", "Accept": "application/json"}
D = pd.read_csv("site_dados/plataformas_prefeituras_sem_empresa.csv.gz", sep=";", dtype=str)
D = D[D.endereco.fillna("").str.contains(r"\.oxy\.elotech\.com\.br")].copy()
D["api"] = D.endereco.str.extract(r"(https?://[^/]+)")[0] + "/portaltransparencia-api"
print("prefeituras elotech:", len(D), flush=True)
FONTES = Counter()
def dig(s): return re.sub(r"\D", "", str(s or ""))
def doc_de(f):
    if isinstance(f, dict):
        for k in ("cnpjCpf", "cpfCnpj", "cnpj", "documento"):
            if f.get(k): return dig(f[k])
        txt = json.dumps(f)
    else:
        txt = str(f or "")
    m = re.search(r"\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}", txt)
    return dig(m[0]) if m else ""
def get(u, p, ent=None):
    h = dict(H)
    if ent is not None: h.update({"entidade": str(ent), "exercicio": str(p.get("exercicio", ""))})
    for t in (0, 5, 20):
        time.sleep(t)
        try:
            r = requests.get(u, params=p, headers=h, timeout=120, verify=False)
            if r.ok and r.text.strip().startswith("{"): return r.json()
        except Exception: pass
    return None
def cidade(r):
    out = []; achou_ent = False
    try:
        ents = [e["id"] for e in requests.get(r.api + "/api/entidades", headers=H, timeout=60, verify=False).json() if isinstance(e, dict) and e.get("id") is not None]
    except Exception:
        ents = [1, 2, 3]
    for ent in ents:
        for ano in (2023, 2024, 2025, 2026):
            pg = 0
            while pg < 400:
                j = get(r.api + "/api/liquidacoes/pagas", {"entidade": ent, "exercicio": ano, "page": pg, "size": 500}, ent)
                if not j or not j.get("content"): break
                achou_ent = True
                for x in j["content"]:
                    fr = str(x.get("fonteRecurso") or x.get("ordemFonteRecurso") or "")
                    FONTES[fr[:12]] += 1
                    if not re.search(r"706", fr): continue
                    d = doc_de(x.get("fornecedor"))
                    if len(d) != 14: continue
                    v = x.get("valor") or 0
                    try: v = float(v)
                    except Exception: v = 0.0
                    out.append({"uf": r.uf, "ano": ano, "mun": r.mun, "cnpj": d, "pago": v})
                if j.get("last", True): break
                pg += 1
    print("ok", r.uf, r.mun, "pares", len(out), "dados" if achou_ent else "sem resposta", flush=True)
    return out
with ThreadPoolExecutor(6) as ex:
    L = [l for ls in ex.map(cidade, D.itertuples()) for l in ls]
P = pd.DataFrame(L, columns=["uf", "ano", "mun", "cnpj", "pago"])
if len(P):
    P = P.groupby(["uf", "ano", "mun", "cnpj"]).pago.sum().reset_index(); P = P[P.pago > 0]
P.to_csv("site_dados/elotech_pix_pares.csv.gz", sep=";", index=False, compression="gzip")
rel = "# Elotech (API pública)\n\nPrefeituras: %d · com emenda PIX a empresas: %d · R$ %.0f\n\nFontes mais vistas (códigos): %s\n" % (
    len(D), P.mun.nunique() if len(P) else 0, P.pago.sum() if len(P) else 0, FONTES.most_common(25))
open("relatorios/elotech_pix.md", "w").write(rel); print(rel)
