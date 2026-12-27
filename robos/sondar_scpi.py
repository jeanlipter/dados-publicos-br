# Sonda: estrutura da página pública "Despesas por Fornecedor" do SCPI (nomes de campos e botões, sem valores).
import requests, re, urllib3
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = []
for host in ["altoalegre.scpiweb.com.br"]:
    s = requests.Session(); s.headers.update(H)
    for pg in ["transparencia/", "transparencia/DespesasPorEntidade.aspx", "transparencia/DespesasPorFornecedor.aspx"]:
        try:
            r = s.get(f"https://{host}/{pg}", timeout=60, verify=False)
            nomes = sorted(set(re.findall(r'name="([^"]+)"', r.text)))[:80]
            hrefs = sorted(set(h for h in re.findall(r'href="([^"]+\.aspx[^"]*)"', r.text) if "Fornec" in h or "Entidade" in h or "Credor" in h))[:30]
            exp = sorted(set(re.findall(r"(Export\w*|btn\w*(?:Json|Csv|Xml|Xls)\w*)", r.text)))[:30]
            out.append(f"## {pg} {r.status_code} tamanho {len(r.text)}\ncampos: {nomes}\nlinks: {hrefs}\nexport: {exp}\ntem 'Fornecedor': {'Fornecedor' in r.text}")
        except Exception as e:
            out.append(f"## {pg} erro {e}")
# quantas prefeituras usam SCPI no levantamento PNTP
import pandas as pd
P = pd.read_csv("site_dados/portais_prefeituras_13uf.csv.gz", sep=";", dtype=str)
m = P.url_final.fillna("").str.contains("scpi", case=False) | P.url.fillna("").str.contains("scpi", case=False)
out.append(f"\nPNTP com scpi no endereço: {m.sum()} · por UF: {P[m].uf.value_counts().to_dict()}")
open("relatorios/sondar_scpi.md", "w").write("\n\n".join(out)); print("\n\n".join(out))
