"""Camada 1 (imposto) e camada 3 (emendas): baixa os arquivos oficiais completos e soma tudo.
Regra: nenhum número é descartado. Linhas sem valor ou com valor estranho são contadas e listadas."""
import io, os, re, zipfile, json, requests
import pandas as pd

UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
os.makedirs("relatorios", exist_ok=True)
os.makedirs("dados", exist_ok=True)
rel = []

def num(s):
    if pd.isna(s): return None
    t = str(s).strip().replace(".", "").replace(",", ".")
    try: return float(t)
    except: return None

def ler_csv(raw):
    for enc in ("utf-8-sig", "latin-1"):
        try:
            return pd.read_csv(io.BytesIO(raw), sep=";", dtype=str, encoding=enc)
        except Exception:
            continue
    raise RuntimeError("não consegui ler o CSV")

# ---------- Emendas (Portal da Transparência, arquivo único) ----------
r = requests.get("https://portaldatransparencia.gov.br/download-de-dados/emendas-parlamentares/UNICO", headers=UA, timeout=600)
rel.append(f"## Emendas — arquivo único do Portal da Transparência\n\nBaixado: {len(r.content):,} bytes de {r.url}\n")
z = zipfile.ZipFile(io.BytesIO(r.content))
for info in z.infolist():
    rel.append(f"- arquivo no zip: `{info.filename}` ({info.file_size:,} bytes)")
for info in z.infolist():
    if not info.filename.lower().endswith(".csv"): continue
    df = ler_csv(z.read(info))
    df.to_csv(f"dados/{os.path.basename(info.filename)}.gz", index=False, compression="gzip", sep=";")
    rel.append(f"\n### `{info.filename}`\n\nLinhas: **{len(df):,}** · Colunas: {', '.join(df.columns)}\n")
    valcols = [c for c in df.columns if re.search(r"valor", c, re.I)]
    anocol = next((c for c in df.columns if re.fullmatch(r"ano.*", c, re.I)), None)
    tipocol = next((c for c in df.columns if re.search(r"tipo de emenda|tipo emenda", c, re.I)), None)
    for c in valcols:
        v = df[c].map(num)
        rel.append(f"- **{c}**: soma R$ {v.sum():,.2f} · linhas sem número: {v.isna().sum():,} · negativos: {(v<0).sum():,}")
    if anocol and valcols:
        t = df.assign(**{c: df[c].map(num) for c in valcols}).groupby(anocol)[valcols].sum()
        rel.append("\nPor ano:\n\n" + t.to_markdown())
    if anocol and tipocol and valcols:
        t = df.assign(**{c: df[c].map(num) for c in valcols}).groupby([anocol, tipocol])[valcols].sum()
        t = t[t.index.get_level_values(0).astype(str) >= "2023"]
        rel.append("\nPor ano e tipo (2023 em diante):\n\n" + t.to_markdown())
    rel.append("\nPrimeiras 3 linhas (para conferir o formato):\n\n" + df.head(3).to_markdown())

# ---------- Arrecadação (Receita Federal) ----------
try:
    r = requests.get("https://www.gov.br/receitafederal/dados/arrecadacao-estado.csv", headers=UA, timeout=300)
    rel.append(f"\n## Arrecadação — Receita Federal\n\nStatus {r.status_code}, {len(r.content):,} bytes de {r.url}\n")
    if r.ok:
        df = ler_csv(r.content)
        df.to_csv("dados/arrecadacao_estado.csv.gz", index=False, compression="gzip", sep=";")
        rel.append(f"Linhas: **{len(df):,}** · Colunas: {', '.join(df.columns)}\n")
        rel.append("Primeiras 3 linhas:\n\n" + df.head(3).to_markdown())
        rel.append("\nÚltimas 3 linhas:\n\n" + df.tail(3).to_markdown())
except Exception as e:
    rel.append(f"\n## Arrecadação — erro: {e}")

open("relatorios/coleta.md", "w").write("# Relatório de coleta federal\n\n" + "\n".join(rel) + "\n")
print("\n".join(rel)[:20000])
