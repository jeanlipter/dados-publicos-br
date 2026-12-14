"""Diárias pagas pelas Prefeituras de Macedônia e Fernandópolis (TCE-SP, elemento 3.3.90.14 Diárias)."""
import io, os, re, zipfile, requests, unicodedata
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
def n(s): return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
PREF = {"MACEDONIA": r"MARCOMINI", "FERNANDOPOLIS": r"CANTARELLA|PESSUTO"}
out = ["# Diárias — Macedônia e Fernandópolis (TCE-SP)\n", "Só despesas com elemento “Diárias”. Nomes aparecem só para o prefeito (agente político); os demais ficam agregados.\n"]
for ano in [int(os.environ.get('ANO', 0))] if os.environ.get('ANO') else [2023, 2024, 2025, 2026]:
    try:
        r = requests.get(f"https://transparencia.tce.sp.gov.br/sites/default/files/conjunto-dados/despesas-{ano}.zip", headers=UA, timeout=3600)
        if r.status_code != 200: out.append(f"\n## {ano}: arquivo não publicado (HTTP {r.status_code})"); continue
        z = zipfile.ZipFile(io.BytesIO(r.content)); nome = z.namelist()[0]
        partes = []
        for ch in pd.read_csv(z.open(nome), sep=";", encoding="latin-1", dtype=str, chunksize=500000):
            m = ch[ch.columns[[i for i, c in enumerate(ch.columns) if "municipio" in c.lower()][0]]].map(n)
            ch = ch[m.isin(PREF.keys())]
            if len(ch): partes.append(ch)
        d = pd.concat(partes)
        cols = list(d.columns)
        out.append(f"Colunas: {cols}")
        ce = next(c for c in cols if "elemento" in c.lower())
        d = d[d[ce].map(n).str.contains("DIARIA")]
        cm = next(c for c in cols if "municipio" in c.lower()); co = next(c for c in cols if "orgao" in c.lower())
        cc = next(c for c in cols if c.lower() in ("ds_despesa", "nm_fornecedor") or "fornecedor" in c.lower() or c.lower() == "ds_despesa")
        ct = next((c for c in cols if c.lower().startswith("tp_despesa")), None)
        cv = next(c for c in cols if c.lower().startswith("vl_"))
        ch_ = next((c for c in cols if "historico" in c.lower()), None)
        d["v"] = pd.to_numeric(d[cv].str.replace(".", "", regex=False).str.replace(",", "."), errors="coerce").fillna(0)
        if ct: d = d[d[ct].map(n).str.contains("PAG")]  # só pagamentos
        out.append(f"\n## {ano}")
        for mun, rx in PREF.items():
            x = d[d[cm].map(n) == mun]
            x = x[x[co].map(n).str.contains("PREFEITURA")]
            pf = x[x[cc].map(n).str.contains(rx)]
            out.append(f"\n### {mun.title()} {ano}: diárias pagas pela Prefeitura R$ {x.v.sum():,.2f} ({len(x)} lançamentos) · ao prefeito: R$ {pf.v.sum():,.2f} ({len(pf)} lançamentos)")
            if len(pf):
                pf2 = pf.assign(nome=pf[cc].map(lambda s: re.sub(r"\d", "", str(s)).strip()))
                out.append(pf2.groupby("nome").v.agg(["sum", "count"]).to_markdown(floatfmt=",.2f"))
                if ch_:
                    vals = pf[[c for c in [ "dt_emissao_despesa", cv, ch_] if c in pf.columns]].head(25)
                    out.append(vals.to_markdown(index=False))
    except Exception as e:
        out.append(f"\n## {ano}: erro {type(e).__name__} {e}"[:300])
open(f"relatorios/diarias_mac_fer_{os.environ.get('ANO','todos')}.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:6000])
