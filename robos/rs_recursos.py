"""RS: lista os recursos (fontes) usados pelas prefeituras gauchas em 2024, para achar o codigo da emenda PIX."""
import os, zipfile
import pandas as pd
p = os.path.expanduser("~/rs_cache/rs-2024.zip")
z = zipfile.ZipFile(p); info = next(i for i in z.infolist() if i.filename.lower().endswith(".csv"))
parts = []
for ch in pd.read_csv(z.open(info), sep=",", dtype=str, usecols=["cd_fonte_recurso", "cd_recurso", "nm_recurso", "vl_pagamento", "cd_orgao"], chunksize=2_000_000, on_bad_lines="skip", encoding_errors="replace"):
    ch["v"] = pd.to_numeric(ch.vl_pagamento, errors="coerce").fillna(0)
    parts.append(ch.groupby(["cd_fonte_recurso", "cd_recurso", "nm_recurso"]).agg(v=("v", "sum"), orgaos=("cd_orgao", "nunique")).reset_index())
f = pd.concat(parts).groupby(["cd_fonte_recurso", "cd_recurso", "nm_recurso"]).agg(v=("v", "sum"), orgaos=("orgaos", "max")).reset_index()
uniao = f[f.nm_recurso.fillna("").str.contains(r"UNI[AÃ]O|ESPECIA|EMENDA|PARLAM|TRANSF", case=False, regex=True)].sort_values("v", ascending=False)
out = ["# RS — recursos 2024 (para achar a emenda PIX)\n", f"Total de recursos distintos: {len(f)}\n",
       "## Recursos com União / especial / emenda / transferência no nome\n", uniao.head(60).to_markdown(index=False, floatfmt=",.2f"),
       "\n## Recursos com código 706 ou 4xxx perto\n", f[f.cd_recurso.fillna("").str.contains(r"706|^4\d\d\d$")].sort_values("v", ascending=False).head(30).to_markdown(index=False, floatfmt=",.2f")]
open("relatorios/rs_recursos.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
