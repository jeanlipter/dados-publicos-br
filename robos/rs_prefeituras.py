"""RS: gastos de todas as prefeituras gaúchas (TCE-RS, despesa por empenhos, um arquivo por ano).
Primeira rodada: mostra as colunas e monta o resumo por cidade x credor (sem pessoa física)."""
import io, os, re, zipfile, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
ANOS = (os.environ.get("ANOS") or "2026 2025 2024 2023").split()
os.makedirs("dados", exist_ok=True); os.makedirs("site_dados/rs", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
out = ["# Rio Grande do Sul — gastos das prefeituras (TCE-RS)\n"]
def num(s):
    t = s.astype(str).str.strip()
    t = t.where(~t.str.contains(","), t.str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
    return pd.to_numeric(t, errors="coerce").fillna(0)
def col(cols, *p):
    for x in p:
        c = next((c for c in cols if re.search(x, c, re.I)), None)
        if c: return c
for ano in ANOS:
    try:
        p = f"dados/rs-{ano}.zip"
        if not os.path.exists(p):
            with requests.get(f"https://dados.tce.rs.gov.br/dados/municipal/empenhos/{ano}.csv.zip", headers=UA, timeout=3600, stream=True) as r:
                r.raise_for_status()
                with open(p, "wb") as f:
                    for b in r.iter_content(1 << 22): f.write(b)
        z = zipfile.ZipFile(p)
        info = next(i for i in z.infolist() if i.filename.lower().endswith(".csv"))
        head = z.open(info).read(4000).decode("utf-8", "replace")
        sep = ";" if head.count(";") > head.count(",") else ","
        enc = "utf-8"
        try: head.encode("utf-8")
        except Exception: enc = "latin-1"
        cols = pd.read_csv(z.open(info), sep=sep, nrows=0, encoding=enc, encoding_errors="replace").columns.tolist()
        out.append(f"\n## {ano} — {os.path.getsize(p)/1e6:,.0f} MB · {info.file_size/1e9:.2f} GB descompactado\nColunas: {', '.join(cols)}")
        out.append("Primeira linha:\n```\n" + head.splitlines()[1][:600] + "\n```")
        c_mun = col(cols, r"^cd_orgao$")          # órgão do TCE-RS (prefeitura, câmara, autarquia) — o nome vem em nome_orgao
        c_org = col(cols, r"^nome_orgao$")
        c_cred = col(cols, r"^cnpj_cpf$")
        c_nome = col(cols, r"^nm_credor$")
        c_pago = col(cols, r"^vl_pago|valor_pago|vl_pagamento|pago$")
        c_emp = col(cols, r"^vl_empenho|valor_empenhado|vl_empenhado|empenhado$")
        c_fonte = next((c for c in cols if re.search(r"fonte|recurso", c, re.I) and not re.search(r"^vl|valor", c, re.I)), None)
        out.append(f"Coluna de fonte do recurso: {c_fonte}")
        out.append(f"Colunas usadas: cidade={c_mun} órgão={c_org} credor={c_cred} nome={c_nome} pago={c_pago} empenhado={c_emp}")
        if not (c_mun and c_cred and (c_pago or c_emp)): continue
        usar = [c for c in dict.fromkeys([c_mun, c_org, c_cred, c_nome, c_fonte, c_pago, c_emp]) if c]
        partes, n, tot = [], 0, {"pago": 0.0, "empenhado": 0.0}
        for ch in pd.read_csv(z.open(info), sep=sep, dtype=str, usecols=usar, encoding=enc, encoding_errors="replace", chunksize=1_000_000, on_bad_lines="skip"):
            n += len(ch)
            ch["pago"] = num(ch[c_pago]) if c_pago else 0.0
            ch["empenhado"] = num(ch[c_emp]) if c_emp else 0.0
            tot["pago"] += ch.pago.sum(); tot["empenhado"] += ch.empenhado.sum()
            idc = ch[c_cred].astype(str).str.replace(r"\D", "", regex=True)
            pf = idc.str.len() == 11
            ch.loc[pf, c_cred] = "CPF oculto"
            if c_nome: ch.loc[pf, c_nome] = "Pessoa física"
            keys = [c for c in [c_mun, c_org, c_cred, c_nome, c_fonte] if c]
            ch[keys] = ch[keys].fillna("(não informado)")  # chave vazia não pode sumir no agrupamento
            partes.append(ch.groupby(keys)[["empenhado", "pago"]].sum())
        g = pd.concat(partes).groupby(level=list(range(len(keys)))).sum().reset_index()
        g.to_csv(f"site_dados/rs/pagamentos_{ano}.csv.gz", index=False, sep=";", compression="gzip")
        out.append(f"Linhas: {n:,} · órgãos municipais (prefeituras, câmaras, fundos): {g[c_mun].nunique():,} · credores: {g[c_cred].nunique():,} · empenhado R$ {tot['empenhado']:,.2f} · pago R$ {tot['pago']:,.2f}")
        out.append(f"Conferência — resumo = total: diferença R$ {abs(g.pago.sum() - tot['pago']):,.2f}")
    except Exception as e:
        out.append(f"\n## {ano}: erro {type(e).__name__}: {e}")
open("relatorios/rs.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
