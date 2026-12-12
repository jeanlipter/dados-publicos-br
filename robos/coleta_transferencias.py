"""Camada 4 (repasses): tudo que o governo federal transferiu para estados, cidades e entidades, mês a mês.
Fonte: Portal da Transparência, download-de-dados/transferencias/AAAAMM.
Separa por tipo (constitucional como FPM/FPE, legal, voluntária, fundo a fundo etc.), por UF e por linguagem de cidade.
Regra: nenhum número é descartado; mês que falhar fica listado."""
import os, re, sys, time, zipfile, datetime, tempfile, requests
import pandas as pd

UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
os.makedirs("relatorios", exist_ok=True)
os.makedirs("dados", exist_ok=True)
ANOS = [int(a) for a in (sys.argv[1:] or ["2025", "2026"])]
hoje = datetime.date.today()

def num(s):
    t = s.astype(str).str.strip().str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(t, errors="coerce")

def achar(cols, *padroes):
    for p in padroes:
        c = next((c for c in cols if re.search(p, c, re.I)), None)
        if c:
            return c
    return None

rel, falhas, partes, cabecalhos = [], [], [], set()
CHAVES = ["ano", "mes", "tipo", "linguagem_cidada", "acao", "favorecido", "uf", "municipio", "nome_municipio", "orgao"]
for ano in ANOS:
    ultimo = 12 if ano < hoje.year else hoje.month
    for mes in range(1, ultimo + 1):
        url = f"https://portaldatransparencia.gov.br/download-de-dados/transferencias/{ano}{mes:02d}"
        try:
            with tempfile.TemporaryFile() as tmp:
                ok, status = False, None
                for espera in (0, 30, 90, 240):
                    time.sleep(espera)
                    with requests.get(url, headers=UA, timeout=900, stream=True) as r:
                        status = r.status_code
                        if r.ok:
                            tmp.seek(0); tmp.truncate()
                            for b in r.iter_content(1 << 20):
                                tmp.write(b)
                            ok = True
                            break
                if not ok:
                    falhas.append(f"{ano}-{mes:02d}: status {status} depois de 4 tentativas")
                    continue
                time.sleep(5)
                tmp.seek(0)
                z = zipfile.ZipFile(tmp)
                for info in [i for i in z.infolist() if i.filename.lower().endswith(".csv")]:
                    cab = list(pd.read_csv(z.open(info), sep=";", encoding="latin-1", nrows=0).columns)
                    cabecalhos.add(" | ".join(cab))
                    c_tipo = achar(cab, r"^tipo transfer", r"^linguagem cidad", r"tipo")
                    c_ling = achar(cab, r"linguagem cidad")
                    c_uf = achar(cab, r"^uf$", r"sigla uf", r"\buf\b")
                    c_mun = achar(cab, r"c.digo ibge", r"c.digo siafi munic", r"c.digo munic")
                    c_org = achar(cab, r"nome .rg.o superior", r"^nome .rg.o$")
                    c_acao = achar(cab, r"^nome a..o$")
                    c_nmun = achar(cab, r"^nome munic")
                    c_fav = achar(cab, r"tipo favorecido")
                    c_val = achar(cab, r"^valor transferido", r"^valor")
                    usar = [c for c in dict.fromkeys([c_tipo, c_ling, c_acao, c_fav, c_uf, c_mun, c_nmun, c_org, c_val]) if c]
                    linhas = 0
                    for ch in pd.read_csv(z.open(info), sep=";", encoding="latin-1", dtype=str, usecols=usar, chunksize=200_000):
                        linhas += len(ch)
                        v = num(ch[c_val]) if c_val else pd.Series(0.0, index=ch.index)
                        g = pd.DataFrame({
                            "ano": ano, "mes": mes,
                            "tipo": ch[c_tipo].fillna("(sem tipo)") if c_tipo else "(sem coluna)",
                            "linguagem_cidada": ch[c_ling].fillna("(sem)") if c_ling and c_ling != c_tipo else "",
                            "uf": ch[c_uf].fillna("(sem UF)") if c_uf else "(sem coluna)",
                            "municipio": ch[c_mun].fillna("") if c_mun else "",
                            "nome_municipio": ch[c_nmun].fillna("") if c_nmun else "",
                            "acao": ch[c_acao].fillna("(sem ação)") if c_acao else "(sem coluna)",
                            "favorecido": ch[c_fav].fillna("(sem tipo)") if c_fav else "(sem coluna)",
                            "orgao": ch[c_org].fillna("(sem órgão)") if c_org else "(sem coluna)",
                            "valor": v.fillna(0),
                            "sem_numero": v.isna().astype(int),
                            "negativos": (v < 0).astype(int),
                            "linhas": 1,
                        }).groupby(CHAVES, as_index=False).sum()
                        partes.append(g)
                    rel.append(f"- {ano}-{mes:02d} `{info.filename}`: {linhas:,} linhas · colunas usadas: {', '.join(usar)}")
        except Exception as e:
            falhas.append(f"{ano}-{mes:02d}: {type(e).__name__}: {e}")

out = ["# Camada 4 — repasses para estados, cidades e entidades\n",
       "Fonte: Portal da Transparência, transferencias (um arquivo por mês).\n",
       "## Colunas encontradas nos arquivos\n", *[f"- {c}" for c in sorted(cabecalhos)],
       "\n## Meses lidos\n", *rel, "\n## Meses que falharam\n", *(falhas or ["nenhum"])]
if partes:
    df = pd.concat(partes).groupby(CHAVES, as_index=False).sum()
    df.to_csv("dados/transferencias_mes.csv.gz", index=False, compression="gzip", sep=";")
    for ano in ANOS:
        d = df[df.ano == ano]
        if d.empty:
            continue
        tot = d.valor.sum()
        out.append(f"\n## {ano}\n\nTotal transferido: **R$ {tot:,.2f}** · linhas: {d.linhas.sum():,} · sem número: {d.sem_numero.sum():,} · negativas (estornos): {d.negativos.sum():,}\n")
        t = d.groupby("tipo").valor.sum().sort_values(ascending=False)
        out.append("Por tipo de transferência:\n\n" + t.to_frame("R$").to_markdown(floatfmt=",.2f"))
        if d.linguagem_cidada.astype(str).str.len().gt(0).any():
            t = d.groupby("linguagem_cidada").valor.sum().sort_values(ascending=False).head(40)
            out.append("\nPor ação, em linguagem cidadã (40 maiores):\n\n" + t.to_frame("R$").to_markdown(floatfmt=",.2f"))
        u = d.groupby("uf").valor.sum().sort_values(ascending=False)
        out.append("\nPor UF:\n\n" + u.to_frame("R$").to_markdown(floatfmt=",.2f"))
        sem = d[d.linguagem_cidada.astype(str).str.strip().str.lower().isin(["sem informação", "sem informacao", "(sem)"])]
        if not sem.empty:
            a = sem.groupby("acao").valor.sum().sort_values(ascending=False).head(40)
            out.append(f"\nO que está em \"Sem informação\" (R$ {sem.valor.sum():,.2f}), pelo nome oficial da ação (40 maiores):\n\n" + a.to_frame("R$").to_markdown(floatfmt=",.2f"))
        f = d.groupby("favorecido").agg(valor=("valor", "sum"), cidades=("municipio", "nunique")).sort_values("valor", ascending=False)
        out.append("\nPor tipo de quem recebeu:\n\n" + f.to_markdown(floatfmt=",.2f"))
        m = d[d.municipio.astype(str).str.len() > 0].groupby(["municipio"]).agg(nome=("nome_municipio", "first"), uf=("uf", "first"), valor=("valor", "sum"))
        estranhos = m[~m.nome.astype(str).str.contains(r"[A-Za-zÀ-ú]", regex=True) | m.nome.astype(str).str.contains(r"sem informa|n.o informad|exterior", case=False, regex=True)]
        out.append(f"\nCódigos de cidade sem nome válido ({len(estranhos)}):\n\n" + (estranhos.to_markdown(floatfmt=",.2f") if len(estranhos) else "nenhum"))
        repet = m.groupby(["uf", "nome"]).size()
        repet = repet[repet > 1]
        out.append(f"\nMesma cidade com mais de um código ({len(repet)}):\n\n" + (repet.to_frame("códigos").to_markdown() if len(repet) else "nenhuma"))
        o = d.groupby("orgao").valor.sum().sort_values(ascending=False)
        out.append("\nPor ministério que repassou:\n\n" + o.to_frame("R$").to_markdown(floatfmt=",.2f"))
        dif = max(abs(t.sum() - tot) if False else 0, abs(u.sum() - tot), abs(o.sum() - tot))
        out.append(f"\nConferência interna (UF e ministério somam o total): diferença R$ {dif:,.2f}")
        out.append(f"Cidades diferentes que receberam: {d.loc[d.municipio.astype(str).str.len() > 0, 'municipio'].nunique():,} (o Brasil tem 5.570)")
open("relatorios/transferencias.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:20000])
