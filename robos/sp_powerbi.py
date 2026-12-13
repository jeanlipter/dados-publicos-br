"""SP: lê os painéis públicos (Power BI) de emendas impositivas estaduais do Governo de SP.
Passo 1 (MODO=esquema): descobre tabelas e colunas de cada painel.
Passo 2 (MODO=dados): baixa as linhas das tabelas com deputado, beneficiário, município e valores.
Só lê o que o painel já mostra ao público."""
import os, re, json, base64, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
PAG = {"2026": "https://www.governo.sp.gov.br/sec_governo_relacoes/painel/impositivas_2026",
       "2025": "https://www.governo.sp.gov.br/sec_governo_relacoes/painel/impositivas_2025",
       "2024": "https://www.governo.sp.gov.br/sec_governo_relacoes/painel/impositivas2024",
       "2023": "https://www.governo.sp.gov.br/sec_governo_relacoes/painel/impositivas2023"}
MODO = os.environ.get("MODO", "esquema")
os.makedirs("relatorios", exist_ok=True); os.makedirs("site_dados", exist_ok=True)
out = [f"# SP — painéis de emendas impositivas estaduais (modo {MODO})\n"]

CONHECIDOS = {"2025": "eyJrIjoiYzUzYTU0ZTctOWM2My00ZDg0LWJlMWEtNTExMWJmMjc1NmQ4IiwidCI6IjNhNzhiMGNkLTdjOGUtNDkyOS04M2Q1LTE5MGE2Y2MwMTM2NSJ9"}
def painel(url, ano=None):
    h = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}, timeout=60)
    txt = h.text
    m = re.search(r"powerbi\.com/view\?r=([A-Za-z0-9_\-=%]+)", txt)
    if not m and ano in CONHECIDOS:
        m = re.match(r"(.*)", CONHECIDOS[ano])
    if not m:
        out.append(f"\n## {ano}: página {h.status_code}, {len(txt)} caracteres, sem link do painel; trechos: " + "; ".join(sorted(set(re.findall(r"https?://[^\"' <>]+", txt)))[:5]))
        return None
    r = m.group(1).replace("%3D", "=")
    js = json.loads(base64.b64decode(r + "=" * (-len(r) % 4)))
    return js["k"], js["t"]

def cluster(tenant):
    j = requests.get(f"https://api.powerbi.com/public/routing/cluster/{tenant}", headers=UA, timeout=60).json()
    return j["FixedClusterUri"].rstrip("/").replace("-redirect", "").replace("global-", "") + "-api.analysis.windows.net".replace("-api.analysis.windows.net", "") if False else j["FixedClusterUri"].rstrip("/")

def api_base(fixed):
    # ex.: https://wabi-brazil-south-redirect.analysis.windows.net -> https://wabi-brazil-south-api.analysis.windows.net
    return fixed.replace("-redirect", "-api").replace("global-", "")

def esquema(base, k):
    H = {**UA, "X-PowerBI-ResourceKey": k}
    me = requests.get(f"{base}/public/reports/{k}/modelsAndExploration?preferReadOnlySession=true", headers=H, timeout=60).json()
    mid = me["models"][0]["id"]
    cs = requests.post(f"{base}/public/reports/conceptualschema", headers={**H, "Content-Type": "application/json"},
                       json={"ModelIds": [mid], "UserPreferredLocale": "pt-BR"}, timeout=60).json()
    ents = cs["schemas"][0]["schema"]["Entities"]
    return me, mid, ents

def decode_dsr(resp):
    """Decodifica o formato compacto de resposta do Power BI (DSR) em linhas."""
    res = resp["results"][0]["result"]["data"]
    desc = res["descriptor"]["Select"]
    nomes = [d["Name"] for d in desc]
    dsr = res["dsr"]["DS"][0]
    dicts = dsr.get("ValueDicts", {})
    linhas, prev = [], None
    ph = dsr["PH"][0]
    dm = next(v for k, v in ph.items() if k.startswith("DM"))
    schema = None
    for row in dm:
        if "S" in row: schema = row["S"]
        vals = list(row.get("C", []))
        rep = row.get("R", 0); nul = row.get("Ø", 0)
        cur, it = [], iter(vals)
        for i, s in enumerate(schema):
            if rep >> i & 1: cur.append(prev[i])
            elif nul >> i & 1: cur.append(None)
            else:
                v = next(it, None)
                if s.get("DN") and isinstance(v, int): v = dicts[s["DN"]][v]
                cur.append(v)
        prev = cur; linhas.append(cur)
    cols = [nomes[int(s["N"][1:])] if s["N"].startswith("G") else s["N"] for s in schema] if schema else nomes
    return pd.DataFrame(linhas, columns=cols[:len(linhas[0])] if linhas else cols), dsr.get("RT")

def query(base, k, mid, ent, colunas, top=30000):
    H = {**UA, "X-PowerBI-ResourceKey": k, "Content-Type": "application/json"}
    sel = [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": c}, "Name": f"t.{c}"} for c in colunas]
    q = {"version": "1.0.0", "queries": [{"Query": {"Commands": [{"SemanticQueryDataShapeCommand": {
        "Query": {"Version": 2, "From": [{"Name": "t", "Entity": ent, "Type": 0}], "Select": sel},
        "Binding": {"Primary": {"Groupings": [{"Projections": list(range(len(sel)))}]}, "DataReduction": {"DataVolume": 4, "Primary": {"Window": {"Count": top}}}, "Version": 1}}}]}}],
        "modelId": mid}
    return requests.post(f"{base}/public/reports/querydata?synchronous=true", headers=H, json=q, timeout=300).json()

for ano, url in PAG.items():
    try:
        pk_ = painel(url, ano)
        if not pk_: continue
        k, t = pk_
        rr = requests.get(f"https://api.powerbi.com/public/routing/cluster/{t}", headers={**UA, "X-PowerBI-ResourceKey": k}, timeout=60)
        out.append(f"\n- roteamento {ano}: {rr.status_code} {rr.text[:300]!r}")
        try:
            base = api_base(rr.json()["FixedClusterUri"].rstrip("/"))
        except Exception:
            base = "https://wabi-brazil-south-api.analysis.windows.net"
        t2 = requests.get(f"{base}/public/reports/{k}/modelsAndExploration?preferReadOnlySession=true", headers={**UA, "X-PowerBI-ResourceKey": k}, timeout=60)
        out.append(f"- modelos {ano} em {base}: {t2.status_code} {t2.text[:300]!r}")
        me, mid, ents = esquema(base, k)
        out.append(f"\n## {ano} — modelo {mid} · servidor {base}")
        for e in ents:
            props = [p["Name"] for p in e.get("Properties", []) if not p.get("Hidden")]
            out.append(f"- **{e['Name']}** ({len(props)}): {', '.join(props)[:700]}")
        if MODO == "dados":
            alvo = json.loads(os.environ.get("ALVO", "{}")).get(ano)
            for ent, cols in (alvo or {}).items():
                df, rt = decode_dsr(query(base, k, mid, ent, cols))
                df.to_csv(f"site_dados/sp_emendas_estaduais_{ano}_{re.sub(r'\\W', '_', ent)}.csv.gz", index=False, sep=";", compression="gzip")
                out.append(f"  - baixado {ent}: {len(df):,} linhas · colunas {', '.join(map(str, df.columns))}")
    except Exception as e:
        out.append(f"\n## {ano}: erro {type(e).__name__}: {e}")
open(f"relatorios/sp_powerbi_{MODO}.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
