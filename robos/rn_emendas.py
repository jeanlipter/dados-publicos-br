# Rio Grande do Norte — empenhos das prefeituras com dinheiro de emenda (API do TCE-RN).
# A API não traz a fonte do recurso: a emenda é achada pelo texto do empenho (justificativa). Valor = empenhado.
import requests, re, json, os, time, gzip
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
B = "https://apidadosabertos.tce.rn.gov.br/api"
C = os.path.expanduser("~/rn_cache"); os.makedirs(C, exist_ok=True)
J = requests.get(f"{B}/InformacoesBasicasApi/JurisdicionadosTCE/json", timeout=300).json()
pref = [j for j in J if re.match(r"PREFEITURA MUNICIPAL D[EOA]S? ", j["nomeOrgao"] or "") and not j.get("dataTerminoAtividade")]
def mun(n): return re.sub(r"^PREFEITURA MUNICIPAL D[EOA]S? ", "", n).strip()
def baixa(j, ano):
    f = f"{C}/{j['identificadorUnidade']}_{ano}.json.gz"
    if not os.path.exists(f):
        for t in range(4):
            try:
                r = requests.get(f"{B}/EmpenhosLiquidacoesPagamentosApi/Empenhos/json/{ano}/{j['identificadorUnidade']}", timeout=600)
                d = r.json() if r.ok else []; d = d if isinstance(d, list) else []; break
            except Exception:
                time.sleep(10)
        else:
            return []
        json.dump(d, gzip.open(f, "wt"))
    d = json.load(gzip.open(f, "rt"))
    return [dict(x, mun=mun(j["nomeOrgao"]), ano=ano) for x in d]
with ThreadPoolExecutor(6) as ex:
    partes = list(ex.map(lambda a: baixa(*a), [(j, a) for j in pref for a in (2023, 2024, 2025, 2026)]))
D = pd.DataFrame([x for p in partes for x in p])
EM = re.compile(r"EMENDA|TRANSFER[EÊ]NCIA ESPECIAL|TRANSF\.? ESPECIAL", re.I)
FORA = re.compile(r"EMENDA (COMPLEMENTAR|CONSTITUCIONAL|IMPOSITIVA)|EMENDA \d+/\d+ ?(DA|À) CONSTITUI|EMENDAS? (À|A) LEI|CONTA EMENDA|VEREADOR", re.I)  # fora: leis e emendas da Câmara
D["just"] = D.justificativa.fillna("")
E = D[D.just.str.contains(EM) & ~D.just.str.contains(FORA)].copy()
E["doc"] = E.documentoCredor.fillna("").str.replace(r"\D", "", regex=True)
pj = E[E.doc.str.len() == 14]
rel = [f"# Rio Grande do Norte — empenhos das prefeituras com emenda (TCE-RN)\n",
       f"Prefeituras: {len(pref)} · empenhos baixados {len(D):,} · com emenda no texto {len(E):,} · R$ {E.valorEmpenhado.sum():,.2f} (a empresas R$ {pj.valorEmpenhado.sum():,.2f}) · cidades {E.mun.nunique()}",
       "\nAtenção: o TCE-RN não informa a fonte do recurso; a emenda foi achada pelo texto do empenho, então o valor é um piso (empenhado, não pago).",
       "\nPor ano: " + ", ".join(f"{k}: R$ {v/1e6:,.1f} mi" for k, v in E.groupby('ano').valorEmpenhado.sum().items()),
       "\n## Cidades\n" + E.groupby("mun").valorEmpenhado.sum().sort_values(ascending=False).head(15).map(lambda x: f"R$ {x:,.0f}").to_string(),
       "\n## Exemplos de texto (só empenhos a empresas; números de documento apagados)\n" + "\n".join("- " + re.sub(r"\d[\d.\-/]{6,}\d", "[nº]", s)[:160] for s in E[E.documentoCredor.fillna("").str.replace(r"\D", "", regex=True).str.len() == 14].just.sample(min(15, len(E)), random_state=1))]
pd.DataFrame({"ano": pj.ano, "mun": pj.mun, "cnpj": pj.doc, "empresa": "", "pago": pj.valorEmpenhado}).groupby(["ano", "mun", "cnpj", "empresa"]).pago.sum().reset_index() \
    .to_csv("site_dados/rn_emendas_empenhado_pares.csv.gz", sep=";", index=False, compression="gzip")
open("relatorios/rn_emendas.md", "w").write("\n".join(rel))
