"""Página de cada cidade: quem recebeu dinheiro de emenda (prefeitura, estado, entidade, empresa), de qual parlamentar e de que tipo.
Fonte: EmendasParlamentares_PorFavorecido (Portal da Transparência). O ano é o do pagamento.
Saída: site_dados/cidades_AAAA.csv.gz (uma linha por cidade x favorecido x autor x tipo) e relatorios/cidades.md.
Regra: a soma por cidade, por categoria e por autor tem que dar o total do arquivo, até o centavo."""
import os, re, sys, unicodedata
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import chave  # mesma regra de ligação por cidade (já trata nomes antigos)

os.makedirs("site_dados", exist_ok=True)
F = "dados/EmendasParlamentares_PorFavorecido.csv.gz"
if not os.path.exists(F):
    open("relatorios/cidades.md", "w").write("# Cidades\n\nFalta o arquivo PorFavorecido nesta rodada.\n")
    raise SystemExit(0)

def num(s):
    t = s.astype(str).str.strip().str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(t, errors="coerce").fillna(0)

def sem_acento(x):
    return unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode().upper()

def categoria(natureza, nome):
    n, f = sem_acento(natureza), sem_acento(nome)
    if re.search(r"MUNIC", n) or re.search(r"^(PREFEITURA|MUNICIPIO|FUNDO MUNICIPAL|CAMARA MUNICIPAL)", f):
        return "Prefeitura e órgãos da cidade"
    if re.search(r"ESTAD|DISTRITO FEDERAL", n) or re.search(r"^(ESTADO|GOVERNO DO ESTADO|SECRETARIA DE ESTADO|FUNDO ESTADUAL)", f):
        return "Governo do estado"
    if re.search(r"EMPRESA PUBLICA|ECONOMIA MISTA", n):
        return "Banco ou empresa pública (ex.: Caixa, que opera contratos)"
    if re.search(r"CONSORCIO PUBLICO", n):
        return "Consórcio de cidades"
    if re.search(r"FEDERAL|UNIAO", n):
        return "Órgão federal"
    if re.search(r"ASSOCIA|FUNDACAO PRIVADA|ORGANIZACAO|SERVICO SOCIAL|ENTIDADE|SINDICAL|RELIGIOS|COOPERATIVA", n):
        return "Entidade sem fins lucrativos"
    if re.search(r"SOCIEDADE|EMPRES|LIMITADA|LTDA|EIRELI|INDIVIDUAL", n):
        return "Empresa"
    if re.search(r"PUBLIC|AUTARQ|CONSORCIO", n):
        return "Outro órgão público"
    return "Outro"

fv = pd.read_csv(F, sep=";", dtype=str)
col = lambda p: next(c for c in fv.columns if re.search(p, c, re.I))
c_am, c_cod, c_fav, c_nat = col(r"^ano/m"), col(r"^c.digo do favorecido"), col(r"^favorecido$"), col(r"^natureza jur")
c_uf, c_mun, c_val = col(r"^uf favorecido"), col(r"^munic.pio favorecido"), col(r"^valor recebido")
c_aut, c_tipo = col(r"^nome do autor"), col(r"^tipo de emenda")
fv["valor"] = num(fv[c_val])
fv["ano"] = fv[c_am].astype(str).str[:4]

out = ["# Emenda por cidade: quem recebeu e de quem veio\n",
       "Fonte: arquivo PorFavorecido do Portal da Transparência. Ano = ano do pagamento.\n"]
for ano in sorted(set(fv.ano) & {"2023", "2024", "2025", "2026"}):
    d = fv[fv.ano == ano].copy()
    d["categoria"] = [categoria(n, f) for n, f in zip(d[c_nat].fillna(""), d[c_fav].fillna(""))]
    d["cidade"] = [chave(u, m) for u, m in zip(d[c_uf], d[c_mun])]
    tot = d.valor.sum()
    g = d.groupby(["cidade", "categoria", c_cod, c_fav, c_aut, c_tipo], dropna=False).valor.sum().reset_index()
    g.columns = ["cidade", "categoria", "codigo_favorecido", "favorecido", "autor", "tipo_emenda", "valor"]
    g.to_csv(f"site_dados/cidades_{ano}.csv.gz", index=False, sep=";", compression="gzip")
    dif = max(abs(g.valor.sum() - tot), abs(d.groupby("categoria").valor.sum().sum() - tot), abs(d.groupby(c_aut).valor.sum().sum() - tot))
    out.append(f"\n## {ano}\n\nTotal recebido: **R$ {tot:,.2f}** · cidades: {d.cidade.nunique():,} · favorecidos: {d[c_cod].nunique():,} · autores: {d[c_aut].nunique():,}")
    out.append(f"Conferência (cidades, categorias e autores somam o total): diferença R$ {dif:,.2f}\n")
    out.append("Para quem foi:\n\n" + d.groupby("categoria").valor.sum().sort_values(ascending=False).to_frame("R$").to_markdown(floatfmt=",.2f"))
    nat = d.groupby([c_nat, "categoria"], dropna=False).valor.sum().sort_values(ascending=False).head(40)
    out.append("\nNatureza jurídica de quem recebeu, e em que categoria o robô colocou (40 maiores — conferir):\n\n" + nat.to_frame("R$").to_markdown(floatfmt=",.2f"))
    out.append("\nParlamentares e comissões que mais mandaram dinheiro (30 maiores):\n\n" +
               d.groupby(c_aut).agg(valor=("valor", "sum"), cidades=("cidade", "nunique")).sort_values("valor", ascending=False).head(30).to_markdown(floatfmt=",.2f"))
    out.append("\nMaiores favorecidos (30):\n\n" +
               d.groupby([c_fav, "categoria", "cidade"]).valor.sum().sort_values(ascending=False).head(30).to_frame("R$").to_markdown(floatfmt=",.2f"))
    mac = g[g.cidade == "SP|MACEDONIA"]
    out.append(f"\nConferência com o protótipo — Macedônia (SP): R$ {mac.valor.sum():,.2f}\n\n" +
               (mac.sort_values("valor", ascending=False).drop(columns="cidade").to_markdown(index=False, floatfmt=",.2f") if len(mac) else "nada recebido neste ano"))

open("relatorios/cidades.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:20000])
