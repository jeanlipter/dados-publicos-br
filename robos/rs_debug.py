import os, zipfile, pandas as pd
p = os.path.expanduser("~/rs_cache/rs-2025.zip")
z = zipfile.ZipFile(p); info = next(i for i in z.infolist() if i.filename.lower().endswith(".csv"))
ch = next(pd.read_csv(z.open(info), sep=",", dtype=str, usecols=["tipo_operacao","cd_fonte_recurso","vl_pagamento","vl_empenho","vl_liquidacao"], chunksize=300000, on_bad_lines="skip", encoding_errors="replace"))
out = ["# debug RS", str(ch.tipo_operacao.value_counts().to_dict()), str(ch.cd_fonte_recurso.value_counts().head(15).to_dict()),
       str(ch[ch.tipo_operacao=="P"].head(5).to_dict("records")), str(ch.vl_pagamento.value_counts().head(5).to_dict())]
open("relatorios/rs_debug.md","w").write("\n\n".join(out)); print("\n".join(out))
