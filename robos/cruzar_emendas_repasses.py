"""Cruza emendas (camada 3) com repasses (camada 4), cidade por cidade.
Pergunta: de tudo que cada cidade recebeu de repasses não obrigatórios, quanto veio de emenda, e de quem?
Primeira aproximação, dita no relatório: compara o que foi pago no próprio ano da emenda
com o que entrou na cidade naquele ano. Restos a pagar de anos anteriores ficam numa coluna à parte.
Ligação por UF + nome da cidade (sem acento e em maiúsculas); o que não ligar é listado."""
import os, re, unicodedata
import pandas as pd

os.makedirs("relatorios", exist_ok=True)
E = "dados/EmendasParlamentares.csv.gz"
T = "dados/transferencias_mes.csv.gz"
if not (os.path.exists(E) and os.path.exists(T)):
    open("relatorios/cruzamento.md", "w").write("# Cruzamento\n\nFaltam os arquivos de emendas ou de repasses desta rodada.\n")
    raise SystemExit(0)

# mesma cidade escrita de jeitos diferentes nas bases (nome antigo ou grafia) -> nome usado nos repasses
APELIDOS = {"SP|EMBU": "SP|EMBU DAS ARTES", "RJ|PARATY": "RJ|PARATI", "TO|COUTO MAGALHAES": "TO|COUTO DE MAGALHAES",
            "TO|SAO VALERIO": "TO|SAO VALERIO DA NATIVIDADE", "PE|LAGOA DE ITAENGA": "PE|LAGOA DO ITAENGA",
            "PE|BELEM DO SAO FRANCISCO": "PE|BELEM DE SAO FRANCISCO", "RN|AUGUSTO SEVERO": "RN|CAMPO GRANDE",
            "PB|SAO DOMINGOS": "PB|SAO DOMINGOS DE POMBAL", "RN|PRESIDENTE JUSCELINO": "RN|SERRA CAIADA"}

def chave(uf, nome):
    n = unicodedata.normalize("NFKD", str(nome)).encode("ascii", "ignore").decode().upper()
    n = re.sub(r"[^A-Z ]", " ", n)
    k = f"{sigla(uf)}|{' '.join(n.split())}"
    return APELIDOS.get(k, k)

UFS = {"ACRE":"AC","ALAGOAS":"AL","AMAPA":"AP","AMAZONAS":"AM","BAHIA":"BA","CEARA":"CE","DISTRITO FEDERAL":"DF",
       "ESPIRITO SANTO":"ES","GOIAS":"GO","MARANHAO":"MA","MATO GROSSO":"MT","MATO GROSSO DO SUL":"MS","MINAS GERAIS":"MG",
       "PARA":"PA","PARAIBA":"PB","PARANA":"PR","PERNAMBUCO":"PE","PIAUI":"PI","RIO DE JANEIRO":"RJ","RIO GRANDE DO NORTE":"RN",
       "RIO GRANDE DO SUL":"RS","RONDONIA":"RO","RORAIMA":"RR","SANTA CATARINA":"SC","SAO PAULO":"SP","SERGIPE":"SE","TOCANTINS":"TO"}

def sem_acento(x):
    return " ".join(unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode().upper().split())

def sigla(uf):
    u = sem_acento(uf)
    return u if len(u) == 2 else UFS.get(u, u)

def num(s):
    t = s.astype(str).str.strip().str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(t, errors="coerce").fillna(0)

em = pd.read_csv(E, sep=";", dtype=str)
col = lambda p: next(c for c in em.columns if re.search(p, c, re.I))
c_ano, c_uf, c_mun, c_tipo = col(r"^ano da emenda"), col(r"^uf$"), col(r"^munic.pio$"), col(r"^tipo de emenda")
c_aut, c_pag, c_rap = col(r"^nome do autor"), col(r"^valor pago"), col(r"restos a pagar pagos")
c_loc = col(r"^localidade de aplica")
# cidade: coluna Município; se vazia, tenta "NOME - UF" da localidade
loc = em[c_loc].fillna("").astype(str).str.extract(r"^(.*\S)\s+-\s+([A-Z]{2})$")
vazio = em[c_mun].isna() | em[c_mun].astype(str).str.contains("sem informa|^-$|M.ltiplo", case=False, regex=True)
em["cid_nome"] = em[c_mun].where(~vazio, loc[0])
em["cid_uf"] = em[c_uf].where(~vazio, loc[1])
em["pago"], em["rap_pago"] = num(em[c_pag]), num(em[c_rap])
em = em[em[c_ano].isin(["2025", "2026"])]
tem_cidade = em.cid_nome.notna() & (em.cid_nome.astype(str).str.len() > 0)
out = ["# Cruzamento emendas x repasses, cidade por cidade\n",
       "Primeira aproximação: emenda paga no próprio ano x repasses não obrigatórios que a cidade recebeu no ano. "
       "Emendas para entidades ou com gasto direto do ministério na cidade também contam como emenda da cidade, "
       "então uma cidade pode aparecer com mais emenda do que repasse. Isso não é erro: vira item para explicar.\n"]

tr = pd.read_csv(T, sep=";", dtype={"municipio": str, "nome_municipio": str, "uf": str})
tr = tr[tr.municipio.astype(str).str.len() > 0]

for ano in ["2025", "2026"]:
    e = em[(em[c_ano] == ano)]
    e_cid = e[tem_cidade.loc[e.index]]
    out.append(f"\n## {ano}\n")
    out.append(f"Emendas pagas no ano: R$ {e.pago.sum():,.2f} · com cidade definida: R$ {e_cid.pago.sum():,.2f} · "
               f"sem cidade (estado, nacional ou várias): R$ {e.pago.sum() - e_cid.pago.sum():,.2f}")
    e_cid = e_cid.assign(k=[chave(u, m) for u, m in zip(e_cid.cid_uf, e_cid.cid_nome)])
    sem_c = e[~tem_cidade.loc[e.index]].groupby(c_loc).pago.sum().sort_values(ascending=False).head(15)
    out.append("\nPara onde vai a emenda sem cidade definida (15 maiores):\n\n" + sem_c.to_frame("R$").to_markdown(floatfmt=",.2f"))
    t = tr[tr.ano == int(ano)]
    t = t.assign(k=[chave(u, m) for u, m in zip(t.uf, t.nome_municipio)],
                 obrig=t.tipo.str.contains("Constitucion", case=False, na=False))
    rep = t.groupby("k").agg(nome=("nome_municipio", "first"), uf=("uf", "first"),
                             repasse_total=("valor", "sum"),
                             obrigatorio=("valor", lambda v: v[t.loc[v.index, "obrig"]].sum()))
    rep["nao_obrigatorio"] = rep.repasse_total - rep.obrigatorio
    emc = e_cid.groupby("k").agg(emenda_paga=("pago", "sum"), restos_pagos=("rap_pago", "sum"),
                                 autores=(c_aut, lambda a: a.nunique()))
    j = rep.join(emc, how="outer")
    sem_rep = j[j.repasse_total.isna()]
    sem_em = j[j.emenda_paga.isna()]
    j = j.dropna(subset=["repasse_total"]).fillna({"emenda_paga": 0, "restos_pagos": 0, "autores": 0})
    j["parte_emenda"] = (j.emenda_paga / j.nao_obrigatorio).where(j.nao_obrigatorio > 0)
    out.append(f"\nCidades ligadas: {len(j):,} · cidades com repasse e sem nenhuma emenda paga: {len(sem_em):,} · "
               f"cidades de emenda que não acharam repasse pelo nome: {len(sem_rep):,}")
    out.append(f"\nSoma de conferência: emenda com cidade ligada R$ {j.emenda_paga.sum():,.2f} + não ligada R$ {sem_rep.emenda_paga.sum():,.2f} "
               f"= R$ {j.emenda_paga.sum() + sem_rep.emenda_paga.sum():,.2f} (tem que dar R$ {e_cid.pago.sum():,.2f})")
    if len(sem_rep):
        out.append("\nNomes de cidade da base de emendas que não ligaram (para corrigir):\n\n" +
                   sem_rep.emenda_paga.sort_values(ascending=False).head(30).to_frame("emenda paga R$").to_markdown(floatfmt=",.2f"))
    cols = ["nome", "uf", "repasse_total", "nao_obrigatorio", "emenda_paga", "parte_emenda", "autores"]
    out.append("\nCidades que mais receberam emenda:\n\n" + j.sort_values("emenda_paga", ascending=False)[cols].head(25).to_markdown(floatfmt=",.2f"))
    maior = j[j.emenda_paga > j.nao_obrigatorio * 1.0001].sort_values("emenda_paga", ascending=False)
    out.append(f"\nCidades com mais emenda paga do que repasse não obrigatório ({len(maior):,}) — ponto para explicar, não acusação:\n\n" +
               (maior[cols].head(25).to_markdown(floatfmt=",.2f") if len(maior) else "nenhuma"))
    j[cols + ["restos_pagos"]].to_csv(f"dados/cruzamento_{ano}.csv.gz", compression="gzip", sep=";")

open("relatorios/cruzamento.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:20000])

# ---------- Versão 2: quem de fato recebeu (arquivo PorFavorecido) ----------
F = "dados/EmendasParlamentares_PorFavorecido.csv.gz"
if os.path.exists(F):
    fv = pd.read_csv(F, sep=";", dtype=str)
    colf = lambda p: next(c for c in fv.columns if re.search(p, c, re.I))
    c_am, c_tf, c_uff, c_mf = colf(r"^ano/m"), colf(r"^tipo favorecido"), colf(r"^uf favorecido"), colf(r"^munic.pio favorecido")
    c_vr, c_aut2, c_tipo2 = colf(r"^valor recebido"), colf(r"^nome do autor"), colf(r"^tipo de emenda")
    fv["valor"] = num(fv[c_vr])
    fv["ano"] = fv[c_am].astype(str).str[:4]
    o2 = ["\n\n# Versão 2 — quem de fato recebeu o dinheiro da emenda (arquivo PorFavorecido)\n",
          "Aqui o ano é o do pagamento, não o da emenda. Por isso inclui restos a pagar de emendas antigas pagos no ano.\n"]
    for ano in ["2025", "2026"]:
        d = fv[fv.ano == ano]
        o2.append(f"\n## {ano}\n\nRecebido por favorecidos: **R$ {d.valor.sum():,.2f}** · linhas: {len(d):,} · negativas: {(d.valor < 0).sum():,}\n")
        o2.append("Por tipo de quem recebeu:\n\n" + d.groupby(c_tf).valor.sum().sort_values(ascending=False).to_frame("R$").to_markdown(floatfmt=",.2f"))
        o2.append("\nPor tipo de emenda:\n\n" + d.groupby(c_tipo2).valor.sum().sort_values(ascending=False).to_frame("R$").to_markdown(floatfmt=",.2f"))
        d = d.assign(k=[chave(u, m) for u, m in zip(d[c_uff], d[c_mf])])
        cid = d.groupby("k").agg(emenda_recebida=("valor", "sum"), autores=(c_aut2, "nunique"), favorecidos=("valor", "size"))
        t = tr[tr.ano == int(ano)]
        t = t.assign(k=[chave(u, m) for u, m in zip(t.uf, t.nome_municipio)],
                     obrig=t.tipo.str.contains("Constitucion", case=False, na=False))
        rep = t.groupby("k").agg(nome=("nome_municipio", "first"), uf=("uf", "first"), repasse_total=("valor", "sum"),
                                 obrigatorio=("valor", lambda v: v[t.loc[v.index, "obrig"]].sum()))
        rep["nao_obrigatorio"] = rep.repasse_total - rep.obrigatorio
        j = rep.join(cid, how="outer")
        nao = j[j.repasse_total.isna()]
        j = j.dropna(subset=["repasse_total"]).fillna({"emenda_recebida": 0, "autores": 0})
        j["parte_emenda"] = (j.emenda_recebida / j.nao_obrigatorio).where(j.nao_obrigatorio > 0)
        o2.append(f"\nCidades com alguma emenda recebida: {(j.emenda_recebida != 0).sum():,} de {len(j):,} · "
                  f"locais de emenda que não ligaram com cidade: {len(nao):,} (R$ {nao.emenda_recebida.sum():,.2f})")
        o2.append(f"Conferência: ligadas R$ {j.emenda_recebida.sum():,.2f} + não ligadas R$ {nao.emenda_recebida.sum():,.2f} = R$ {j.emenda_recebida.sum() + nao.emenda_recebida.sum():,.2f} (tem que dar R$ {d.valor.sum():,.2f})")
        if len(nao):
            o2.append("\nLocais que não ligaram (maiores):\n\n" + nao.emenda_recebida.sort_values(ascending=False).head(20).to_frame("R$").to_markdown(floatfmt=",.2f"))
        cols = ["nome", "uf", "repasse_total", "nao_obrigatorio", "emenda_recebida", "parte_emenda", "autores"]
        o2.append("\nCidades que mais receberam emenda:\n\n" + j.sort_values("emenda_recebida", ascending=False)[cols].head(30).to_markdown(floatfmt=",.2f"))
        j[cols].to_csv(f"dados/cruzamento_v2_{ano}.csv.gz", compression="gzip", sep=";")
    open("relatorios/cruzamento.md", "a").write("\n".join(o2) + "\n")
    print("\n".join(o2)[:15000])
