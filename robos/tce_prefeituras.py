"""Gastos de todas as prefeituras de um estado, a partir do arquivo anual do Tribunal de Contas.
Uso: UF=PB ANOS="2026 2025" python robos/tce_prefeituras.py
Detecta as colunas, resume por órgão x credor (pessoa física oculta) e confere a soma com o total do arquivo."""
import io, os, re, zipfile, requests
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
FONTES = {"PB": "https://download.tce.pb.gov.br/dados-abertos/dados-consolidados/despesas/despesas-{ano}.zip",
          "RS": "https://dados.tce.rs.gov.br/dados/municipal/empenhos/{ano}.csv.zip"}
UF = os.environ.get("UF", "PB"); ANOS = (os.environ.get("ANOS") or "2026 2025").split()
os.makedirs("dados", exist_ok=True); os.makedirs(f"site_dados/{UF.lower()}", exist_ok=True); os.makedirs("relatorios", exist_ok=True)
out = [f"# {UF} — gastos das prefeituras (Tribunal de Contas)\n", f"Fonte: {FONTES[UF]}\n"]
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
        p = f"dados/{UF}-{ano}.zip"
        with requests.get(FONTES[UF].format(ano=ano), headers=UA, timeout=3600, stream=True) as r:
            r.raise_for_status()
            with open(p, "wb") as f:
                for b in r.iter_content(1 << 22): f.write(b)
        z = zipfile.ZipFile(p)
        infos = [i for i in z.infolist() if i.filename.lower().endswith((".csv", ".txt"))]
        out.append(f"\n## {ano} — arquivos: " + "; ".join(f"{i.filename} ({i.file_size/1e9:.2f} GB)" for i in z.infolist()))
        info = max(infos, key=lambda i: i.file_size)
        raw = z.open(info).read(6000)
        enc = "utf-8"
        try: raw.decode("utf-8")
        except UnicodeDecodeError: enc = "latin-1"
        head = raw.decode(enc, "replace")
        sep = max([";", ",", "|", "\t"], key=head.splitlines()[0].count)
        cols = pd.read_csv(z.open(info), sep=sep, nrows=0, encoding=enc).columns.tolist()
        out.append(f"Arquivo usado: {info.filename} · separador '{sep}' · colunas: {', '.join(cols)}")
        out.append("Primeira linha:\n```\n" + head.splitlines()[1][:500] + "\n```")
        c_mun = col(cols, r"^cd_orgao$", r"munic.pio$|^municipio|^de_ugestora|^no_municipio|cd_ibge|ibge")
        c_org = col(cols, r"^nome_orgao$", r"ugestora|unidade_gestora|^de_ug|orgao|entidade")
        c_cred = col(cols, r"^cnpj_cpf$", r"cpf_cnpj|cd_credor|nu_cpfcnpj|cpfcnpj|cnpj|documento")
        c_nome = col(cols, r"^nm_credor$", r"no_credor|nome_credor|credor$|favorecido")
        c_pago = col(cols, r"^vl_pagamento$", r"vl_pago|valor_pago|pagamento")
        c_emp = col(cols, r"^vl_empenho$", r"vl_empenho|valor_empenh|empenho$")
        out.append(f"Colunas usadas: cidade/órgão={c_mun} · nome do órgão={c_org} · credor={c_cred} · nome={c_nome} · pago={c_pago} · empenhado={c_emp}")
        if not (c_cred and (c_pago or c_emp)): continue
        usar = [c for c in dict.fromkeys([c_mun, c_org, c_cred, c_nome, c_pago, c_emp]) if c]
        keys = [c for c in dict.fromkeys([c_mun, c_org, c_cred, c_nome]) if c]
        partes, n, tot = [], 0, {"pago": 0.0, "empenhado": 0.0}
        for ch in pd.read_csv(z.open(info), sep=sep, dtype=str, usecols=usar, encoding=enc, encoding_errors="replace", chunksize=1_000_000, on_bad_lines="skip"):
            n += len(ch)
            ch["pago"] = num(ch[c_pago]) if c_pago else 0.0
            ch["empenhado"] = num(ch[c_emp]) if c_emp else 0.0
            tot["pago"] += ch.pago.sum(); tot["empenhado"] += ch.empenhado.sum()
            pf = ch[c_cred].astype(str).str.replace(r"\D", "", regex=True).str.len() == 11
            ch.loc[pf, c_cred] = "CPF oculto"
            if c_nome: ch.loc[pf, c_nome] = "Pessoa física"
            partes.append(ch.groupby(keys, dropna=False)[["empenhado", "pago"]].sum())
        g = pd.concat(partes).groupby(level=list(range(len(keys)))).sum().reset_index()
        g.to_csv(f"site_dados/{UF.lower()}/pagamentos_{ano}.csv.gz", index=False, sep=";", compression="gzip")
        out.append(f"Linhas: {n:,} · órgãos/cidades: {g[keys[0]].nunique():,} · credores: {g[c_cred].nunique():,} · empenhado R$ {tot['empenhado']:,.2f} · pago R$ {tot['pago']:,.2f}")
        out.append(f"Conferência — resumo = total do arquivo: diferença R$ {abs(g.pago.sum() - tot['pago']) + abs(g.empenhado.sum() - tot['empenhado']):,.2f}")
        top = g[g[c_cred] != "CPF oculto"].groupby([c_cred, c_nome] if c_nome else [c_cred])[["pago"]].sum().sort_values("pago", ascending=False).head(10)
        out.append("\nQuem mais recebeu:\n\n" + top.to_markdown(floatfmt=",.2f"))
        os.remove(p)
    except Exception as e:
        out.append(f"\n## {ano}: erro {type(e).__name__}: {e}")
open(f"relatorios/{UF.lower()}_prefeituras.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
