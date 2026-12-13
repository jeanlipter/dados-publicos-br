"""DF e GO: emendas estaduais/distritais em dados abertos (primeira leitura: estrutura e totais)."""
import io, os, re, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
os.makedirs("site_dados/estados", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
out = ["# DF e GO — emendas em dados abertos\n"]
def ler(c):
    for enc in ("utf-8-sig", "latin-1"):
        for sep in (";", ","):
            try:
                d = pd.read_csv(io.BytesIO(c), sep=sep, dtype=str, encoding=enc, engine="python", on_bad_lines="skip")
                if d.shape[1] > 4: return d
            except Exception: pass
    return pd.DataFrame()
def num(s):
    t = s.astype(str).str.replace(r"[R$\s]", "", regex=True)
    t = t.where(~t.str.contains(","), t.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    return pd.to_numeric(t, errors="coerce")
for uf, base, q in [("DF", "https://dados.cl.df.gov.br", "Emendas Parlamentares"), ("GO", "https://dadosabertos.go.gov.br", "emenda")]:
    try:
        res = requests.get(base + "/api/3/action/package_search", params={"q": q, "rows": 20}, headers=UA, timeout=60).json()["result"]["results"]
        pks = [p for p in res if "emenda" in p["title"].lower()]
        out.append(f"\n## {uf} — conjuntos: " + "; ".join(p["title"] for p in pks))
        partes = []
        for p in pks:
            for r in p["resources"]:
                if (r.get("format") or "").upper() != "CSV" and not r["url"].lower().endswith(".csv"): continue
                d = ler(requests.get(r["url"], headers=UA, timeout=300).content)
                if d.empty: continue
                out.append(f"\n### {p['title']} / {r.get('name')} — {len(d):,} linhas\nColunas: {', '.join(d.columns)[:900]}")
                for c in d.columns:
                    if re.search(r"valor|vl_|empenh|pago|liquid|dota", c, re.I):
                        v = num(d[c])
                        if v.notna().mean() > .5: out.append(f"- soma {c}: R$ {v.sum():,.2f}")
                partes.append(d.assign(_arquivo=r.get("name") or r["url"].split("/")[-1], _conjunto=p["title"]))
        if partes:
            pd.concat(partes).to_csv(f"site_dados/estados/{uf}_bruto.csv.gz", index=False, sep=";", compression="gzip")
    except Exception as e:
        out.append(f"\n## {uf}: erro {type(e).__name__}: {e}")
open("relatorios/estados_df_go.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:9000])
