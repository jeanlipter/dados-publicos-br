"""Para cada estado com gastos das prefeituras já baixados, procura o dinheiro de emenda PIX (fonte 706 / transferência especial)
nos pagamentos e compara, cidade por cidade, com o que a cidade recebeu (Portal da Transparência)."""
import pandas as pd, glob, re, unicodedata, os
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()).strip()
out = ["# Ligação emenda PIX → pagamento das prefeituras, por estado\n"]
rec = []
for ano in (2023, 2024, 2025, 2026):
    d = pd.read_csv(f"site_dados/cidades_{ano}.csv.gz", sep=None, engine="python")
    d = d[d.tipo_emenda.astype(str).str.contains("Especiais") & (d.categoria == "Prefeitura e órgãos da cidade")]
    g = d.groupby("cidade").valor.sum().reset_index(); g["ano"] = ano; rec.append(g)
rec = pd.concat(rec); rec["uf"] = rec.cidade.str[:2]; rec["mun"] = rec.cidade.str.split("|").str[1].map(norm)
PADRAO = re.compile(r"706|TRANSFER[EÊ]NCIA ESPECIAL|EMENDA", re.I)
for pasta in sorted(glob.glob("dl/*")):
    uf = pasta.split("-")[-1].upper()
    arqs = sorted(glob.glob(f"{pasta}/*.csv.gz"))
    out.append(f"\n## {uf} — {len(arqs)} arquivos")
    for f in arqs[:12]:
        try:
            d = pd.read_csv(f, sep=";", dtype=str, nrows=200000)
        except Exception as e:
            out.append(f"- {os.path.basename(f)}: erro {e}"); continue
        fcols = [c for c in d.columns if re.search(r"fonte", c, re.I)]
        out.append(f"- {os.path.basename(f)} · colunas: {list(d.columns)} · fonte: {fcols}")
        for c in fcols:
            vals = d[c].dropna().astype(str)
            hit = vals[vals.str.contains(PADRAO)].value_counts().head(8)
            out.append(f"  - {c}: {d[c].nunique()} valores; exemplos {list(vals.value_counts().head(5).index)}; com emenda/706: {dict(hit)}")
        break
open("relatorios/ligacao_estados.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
