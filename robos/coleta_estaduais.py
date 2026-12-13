"""Parte 1.10: emendas dos deputados estaduais. Primeiro passo: os estados que publicam em dados abertos (catálogo CKAN).
Baixa todos os arquivos CSV/JSON dos conjuntos de emendas estaduais, mostra colunas, linhas e somas de valores.
Saída: dados/estaduais/<UF>/... e relatorios/estaduais.md"""
import io, os, re, json, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
CONJ = {"ES": ("https://dados.es.gov.br", "portal-da-transparencia-emendas-parlamentares-do-estado"),
        "MS": ("https://www.dados.ms.gov.br", "emendas-parlamentares"),
        "MG": ("https://dados.mg.gov.br", "portal_emendas_estaduais"),
        "PE": ("https://dados.pe.gov.br", "emendasparlamentaresestaduais"),
        "RJ": ("https://dadosabertos.rj.gov.br", "emendas-parlamentares"),
        "SP": ("https://dadosabertos.sp.gov.br", "emendas-parlamentares-estaduais-impositivas"),
        "SP2": ("https://dadosabertos.sp.gov.br", "emendas-parlamentares-impositivas-e-transferencias-voluntarias")}
out = ["# Parte 1.10 — emendas estaduais (estados com dados abertos)\n"]
def ler(conteudo, fmt):
    if fmt == "JSON":
        js = json.loads(conteudo.decode("utf-8", "replace"))
        if isinstance(js, dict):
            js = next((v for v in js.values() if isinstance(v, list)), [js])
        return pd.json_normalize(js)
    for enc in ("utf-8-sig", "latin-1"):
        for sep in (";", ","):
            try:
                df = pd.read_csv(io.BytesIO(conteudo), sep=sep, dtype=str, encoding=enc)
                if df.shape[1] > 3: return df
            except Exception:
                pass
    return pd.DataFrame()
def num(s):
    t = s.astype(str).str.replace(r"[R$\s]", "", regex=True)
    t = t.where(~t.str.contains(",") , t.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    return pd.to_numeric(t, errors="coerce")
for uf, (base, nome) in CONJ.items():
    try:
        pk = requests.get(base + "/api/3/action/package_show", params={"id": nome}, headers=UA, timeout=60).json()["result"]
    except Exception as e:
        out.append(f"\n## {uf}: não abriu o conjunto ({e})"); continue
    out.append(f"\n## {uf} — {pk.get('title')} ({len(pk['resources'])} arquivos)")
    os.makedirs(f"dados/estaduais/{uf}", exist_ok=True)
    for r in pk["resources"]:
        fmt = (r.get("format") or "").upper().strip(".")
        url = r.get("url", "")
        if fmt not in ("CSV", "JSON") and not url.lower().endswith((".csv", ".json")): continue
        if fmt == "JSON" and any((x.get("format") or "").upper().strip(".") == "CSV" and x.get("name", "")[:20] == r.get("name", "")[:20] for x in pk["resources"] if x is not r):
            continue
        try:
            c = requests.get(url, headers=UA, timeout=300).content
            df = ler(c, "JSON" if fmt == "JSON" or url.lower().endswith(".json") else "CSV")
            arq = re.sub(r"[^\w.-]", "_", r.get("name") or os.path.basename(url))[:80]
            df.to_csv(f"dados/estaduais/{uf}/{arq}.csv.gz", index=False, sep=";", compression="gzip")
            out.append(f"\n### {r.get('name')} — {len(df):,} linhas\nColunas: {', '.join(map(str, df.columns))[:900]}")
            for col in df.columns:
                if re.search(r"valor|vl_|empenh|pago|liquid", str(col), re.I):
                    v = num(df[col])
                    if v.notna().mean() > 0.5:
                        out.append(f"- soma {col}: R$ {v.sum():,.2f}")
        except Exception as e:
            out.append(f"\n### {r.get('name')}: erro {type(e).__name__}: {e}")
open("relatorios/estaduais.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:10000])
