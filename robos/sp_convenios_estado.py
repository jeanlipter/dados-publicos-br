"""SP: convênios do Governo do Estado com municípios (Secretaria de Governo e Relações Institucionais — a mesma que executa as emendas estaduais)."""
import io, os, re, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
os.makedirs("site_dados", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
pk = requests.get("https://dadosabertos.sp.gov.br/api/3/action/package_show", params={"id": "convenios-com-municipios"}, headers=UA, timeout=60).json()["result"]
out = [f"# SP — {pk['title']}\n", f"Descrição: {(pk.get('notes') or '')[:600]}"]
for r in pk["resources"]:
    c = requests.get(r["url"], headers=UA, timeout=300).content
    df = None
    for enc in ("utf-8-sig", "latin-1"):
        for sep in (";", ","):
            try:
                d = pd.read_csv(io.BytesIO(c), sep=sep, dtype=str, encoding=enc)
                if d.shape[1] > 3: df = d; break
            except Exception: pass
        if df is not None: break
    if df is None: out.append(f"- {r['name']}: não abriu"); continue
    out.append(f"\n## {r['name']} — {len(df):,} linhas\nColunas: {', '.join(df.columns)}")
    for col in df.columns:
        if re.search(r"valor|vl", col, re.I):
            v = pd.to_numeric(df[col].astype(str).str.replace(r"[R$\s]", "", regex=True).str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")
            out.append(f"- soma {col}: R$ {v.sum():,.2f} ({v.notna().sum():,} preenchidos)")
    for col in df.columns:
        if df[col].nunique() < 30:
            out.append(f"- {col}: " + "; ".join(f"{k} ({n:,})" for k, n in df[col].value_counts().head(12).items()))
    m = df[df.apply(lambda x: "MACED" in " ".join(map(str, x.values)).upper(), axis=1)]
    out.append(f"\nMacedônia: {len(m)} linhas\n\n" + (m.head(10).to_markdown(index=False) if len(m) else ""))
    df.to_csv("site_dados/sp_convenios_estado_municipios.csv.gz", index=False, sep=";", compression="gzip")
open("relatorios/sp_convenios_estado.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
