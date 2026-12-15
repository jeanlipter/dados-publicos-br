"""Autores das emendas: deputados federais (Câmara) e senadores (Senado) — nome parlamentar, partido, UF, legislatura (dados públicos de agentes políticos)."""
import requests, pandas as pd, os
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)", "Accept": "application/json"}
os.makedirs("site_dados/parlamentares", exist_ok=True); out = ["# Parlamentares (autores de emendas)\n"]
dep = []
for leg in [56, 57]:
    url = f"https://dadosabertos.camara.leg.br/api/v2/deputados?idLegislatura={leg}&itens=1000&ordem=ASC&ordenarPor=nome"
    while url:
        r = requests.get(url, headers=UA, timeout=120).json(); dep += [dict(x, legislatura=leg) for x in r["dados"]]
        url = next((l["href"] for l in r.get("links", []) if l["rel"] == "next"), None)
d = pd.DataFrame(dep)[["id", "nome", "siglaPartido", "siglaUf", "legislatura"]].drop_duplicates()
d.to_csv("site_dados/parlamentares/deputados_federais.csv.gz", sep=";", index=False)
out.append(f"Deputados federais (legislaturas 56 e 57): {d.id.nunique():,}")
sen = []
for leg in [56, 57]:
    try:
        js = requests.get(f"https://legis.senado.leg.br/dadosabertos/senador/lista/legislatura/{leg}.json", headers=UA, timeout=120).json()
        for p in js["ListaParlamentarLegislatura"]["Parlamentares"]["Parlamentar"]:
            i = p["IdentificacaoParlamentar"]; sen.append({"id": i.get("CodigoParlamentar"), "nome": i.get("NomeParlamentar"), "partido": i.get("SiglaPartidoParlamentar"), "uf": i.get("UfParlamentar"), "legislatura": leg})
    except Exception as e: out.append(f"Senado {leg} erro {e}")
s = pd.DataFrame(sen).drop_duplicates(); s.to_csv("site_dados/parlamentares/senadores.csv.gz", sep=";", index=False)
out.append(f"Senadores: {s.id.nunique() if len(s) else 0:,}")
try:
    em = pd.read_csv("dl/dados-pix/emendas_pix_brasil.csv.gz", sep=";", dtype=str)
    aut = em.nome_parlamentar_emenda_plano_acao.dropna().str.upper().str.strip().unique()
    nomes = set(d.nome.str.upper().str.strip()) | (set(s.nome.str.upper().str.strip()) if len(s) else set())
    out.append(f"Autores de emenda PIX: {len(aut):,} · casados com Câmara/Senado pelo nome: {sum(a in nomes for a in aut):,}")
except Exception as e: out.append(f"casamento: {e}")
open("relatorios/parlamentares.md", "w").write("\n".join(out) + "\n")
