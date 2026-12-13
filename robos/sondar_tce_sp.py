"""SP: abre o arquivo de despesas de todas as prefeituras paulistas (TCE-SP) e mostra a estrutura (sem dados pessoais)."""
import os, re, zipfile, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
ano = os.environ.get("ANO", "2025")
url = f"https://transparencia.tce.sp.gov.br/sites/default/files/conjunto-dados/despesas-{ano}.zip"
p = f"dados/despesas-{ano}.zip"; os.makedirs("dados", exist_ok=True)
with requests.get(url, headers=UA, timeout=3600, stream=True) as r:
    r.raise_for_status()
    with open(p, "wb") as f:
        for b in r.iter_content(1 << 22): f.write(b)
z = zipfile.ZipFile(p)
out = [f"# TCE-SP despesas {ano}\n", f"Arquivo: {os.path.getsize(p)/1e9:.2f} GB · conteúdo: " + "; ".join(f"{i.filename} ({i.file_size/1e9:.2f} GB)" for i in z.infolist())]
info = next(i for i in z.infolist() if i.filename.lower().endswith(".csv"))
head = z.open(info).read(3000).decode("latin-1", "replace")
out.append("\nPrimeiras linhas (bruto):\n```\n" + "\n".join(head.splitlines()[:2]) + "\n```")
sep = ";" if head.count(";") > head.count(",") else ","
n, mun, ev, soma, mac, cols = 0, set(), {}, {}, [], None
for ch in pd.read_csv(z.open(info), sep=sep, dtype=str, encoding="latin-1", chunksize=500_000, on_bad_lines="skip"):
    cols = list(ch.columns); n += len(ch)
    cm = next((c for c in cols if re.search(r"munic", c, re.I) and not re.search(r"cod|id", c, re.I)), None)
    ce = next((c for c in cols if re.search(r"tp_despesa|tipo.*despesa|evento|fase", c, re.I)), None)
    cv = next((c for c in cols if re.search(r"vl_despesa|valor", c, re.I)), None)
    if cm: mun |= set(ch[cm].dropna().unique())
    if ce and cv:
        v = pd.to_numeric(ch[cv].astype(str).str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")
        for k, x in v.groupby(ch[ce]).sum().items(): soma[k] = soma.get(k, 0) + x
        for k, x in ch[ce].value_counts().items(): ev[k] = ev.get(k, 0) + x
    if cm and len(mac) < 1:
        m = ch[ch[cm].astype(str).str.upper().str.contains("MACED")]
        if len(m): mac.append(m)
out.append(f"\nLinhas: {n:,} · municípios: {len(mun):,} · colunas: {', '.join(cols)}")
out.append("\nPor tipo de lançamento:\n\n" + "\n".join(f"- {k}: {ev[k]:,} linhas · R$ {soma.get(k,0):,.2f}" for k in sorted(ev, key=lambda x: -ev[x])[:15]))
if mac:
    m = pd.concat(mac)
    keep = [c for c in m.columns if not re.search(r"cpf|nm_credor|credor", c, re.I)] 
    out.append(f"\nMacedônia — {len(m):,} linhas no primeiro bloco. Exemplo (sem nome de credor):\n\n" + m[keep].head(5).to_markdown(index=False))
    k = m[m.apply(lambda r: "KAIROS" in " ".join(map(str, r.values)).upper(), axis=1)]
    out.append(f"\nLinhas da Kairos em Macedônia neste bloco: {len(k)}")
open("relatorios/tce_sp_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:6000])
