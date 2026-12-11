"""Camada 2 (ministérios): quanto cada ministério reservou (empenhou), confirmou (liquidou) e pagou.
Fonte: Portal da Transparência, despesas-execucao, um arquivo por mês.
Também separa por "modalidade de aplicação", que diz para quem o dinheiro foi:
estados (30/31), cidades (40/41), entidades sem fins lucrativos (50) ou gasto direto (90).
Regra: nenhum número é descartado. Mês que falhar fica listado no relatório."""
import io, os, re, sys, time, zipfile, datetime, tempfile, requests
import pandas as pd

UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
os.makedirs("relatorios", exist_ok=True)
os.makedirs("dados", exist_ok=True)

ANOS = [int(a) for a in (sys.argv[1:] or ["2025", "2026"])]
hoje = datetime.date.today()

def num(s: pd.Series) -> pd.Series:
    t = s.astype(str).str.strip().str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(t, errors="coerce")

def achar(cols, padrao):
    return next((c for c in cols if re.search(padrao, c, re.I)), None)

rel, falhas, partes = [], [], []

for ano in ANOS:
    ultimo = 12 if ano < hoje.year else hoje.month
    for mes in range(1, ultimo + 1):
        url = f"https://portaldatransparencia.gov.br/download-de-dados/despesas-execucao/{ano}{mes:02d}"
        try:
            with tempfile.TemporaryFile() as tmp:
                ok = False
                for espera in (0, 30, 90, 240):  # o Portal recusa (405/429) quando baixamos muitos arquivos seguidos
                    time.sleep(espera)
                    with requests.get(url, headers=UA, timeout=900, stream=True) as r:
                        if r.ok:
                            tmp.seek(0); tmp.truncate()
                            for bloco in r.iter_content(1 << 20):
                                tmp.write(bloco)
                            ok = True
                            break
                        ultimo_status = r.status_code
                if not ok:
                    falhas.append(f"{ano}-{mes:02d}: status {ultimo_status} depois de 4 tentativas")
                    continue
                time.sleep(5)
                tmp.seek(0)
                z = zipfile.ZipFile(tmp)
                csvs = [i for i in z.infolist() if i.filename.lower().endswith(".csv")]
                for info in csvs:
                    cab = pd.read_csv(z.open(info), sep=";", encoding="latin-1", nrows=0).columns
                    c_org = achar(cab, r"^nome .rg.o superior")
                    c_mod = achar(cab, r"^nome modalidade")
                    c_cmod = achar(cab, r"^c.digo modalidade")
                    c_emp = achar(cab, r"valor empenhado")
                    c_liq = achar(cab, r"valor liquidado")
                    c_pag = achar(cab, r"^valor pago")
                    c_rap = achar(cab, r"restos a pagar pagos")
                    usar = [c for c in (c_org, c_cmod, c_mod, c_emp, c_liq, c_pag, c_rap) if c]
                    linhas = 0
                    for ch in pd.read_csv(z.open(info), sep=";", encoding="latin-1", dtype=str,
                                          usecols=usar, chunksize=200_000):
                        linhas += len(ch)
                        vals = {}
                        for nome, c in (("empenhado", c_emp), ("liquidado", c_liq),
                                        ("pago", c_pag), ("restos_pagos", c_rap)):
                            if c:
                                v = num(ch[c])
                                vals[nome] = v.fillna(0)
                                vals[nome + "_sem_numero"] = v.isna().astype(int)
                                vals[nome + "_negativos"] = (v < 0).astype(int)
                        g = pd.DataFrame({
                            "ano": ano, "mes": mes,
                            "orgao": ch[c_org].fillna("(sem órgão)") if c_org else "(sem coluna)",
                            "modalidade": ((ch[c_cmod].fillna("") + " " + ch[c_mod].fillna("")).str.strip()
                                           if c_mod and c_cmod else "(sem coluna)"),
                            **vals,
                        }).groupby(["ano", "mes", "orgao", "modalidade"], as_index=False).sum()
                        partes.append(g)
                    rel.append(f"- {ano}-{mes:02d} `{info.filename}`: {linhas:,} linhas · colunas usadas: {', '.join(usar)}")
        except Exception as e:
            falhas.append(f"{ano}-{mes:02d}: {type(e).__name__}: {e}")

if not partes:
    open("relatorios/ministerios.md", "w").write("# Ministérios\n\nNenhum mês baixado.\n\n" + "\n".join(falhas) + "\n")
    sys.exit(0)

df = pd.concat(partes).groupby(["ano", "mes", "orgao", "modalidade"], as_index=False).sum()
df.to_csv("dados/ministerios_mes_modalidade.csv.gz", index=False, compression="gzip", sep=";")

out = ["# Camada 2 — ministérios\n",
       "Fonte: Portal da Transparência, despesas-execucao (um arquivo por mês).\n",
       "## Meses lidos\n", *rel, "\n## Meses que falharam\n", *(falhas or ["nenhum"])]
cols = [c for c in ("empenhado", "liquidado", "pago", "restos_pagos") if c in df.columns]
semn = [c for c in df.columns if c.endswith(("_sem_numero", "_negativos"))]
for ano in ANOS:
    d = df[df.ano == ano]
    if d.empty:
        continue
    out.append(f"\n## {ano}\n")
    out.append("Total do governo (soma de todos os órgãos):\n\n" + d[cols].sum().to_frame("R$").to_markdown(floatfmt=",.2f"))
    if semn:
        out.append("\nLinhas sem número e linhas negativas, que são estornos (contadas, não apagadas):\n\n" + d[semn].sum().to_frame("linhas").to_markdown())
    org = d.groupby("orgao")[cols].sum().sort_values(cols[-2] if "pago" in cols else cols[0], ascending=False)
    out.append("\nPor ministério (órgão superior):\n\n" + org.to_markdown(floatfmt=",.2f"))
    mod = d.groupby("modalidade")[cols].sum().sort_values(cols[0], ascending=False)
    out.append("\nPara quem foi (modalidade de aplicação):\n\n" + mod.to_markdown(floatfmt=",.2f"))
    # conferência: soma por órgão = soma por modalidade = total
    t = d[cols].sum()
    dif = (org[cols].sum() - t).abs().max(), (mod[cols].sum() - t).abs().max()
    out.append(f"\nConferência interna: diferença órgãos x total = R$ {dif[0]:,.2f}; modalidades x total = R$ {dif[1]:,.2f}")

open("relatorios/ministerios.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:20000])
