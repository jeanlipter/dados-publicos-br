"""SICONFI (Tesouro): receitas de emendas declaradas pelas prefeituras (DCA Anexo I-C) — totais por município, sem pessoas."""
import requests, pandas as pd, os, time
from concurrent.futures import ThreadPoolExecutor
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
B = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt"
os.makedirs("site_dados/siconfi", exist_ok=True)
entes = pd.DataFrame(requests.get(f"{B}/entes", headers=UA, timeout=120).json()["items"])
mun = entes[entes.esfera == "M"]
def um(a):
    cod, ano = a
    for k in range(4):
        try:
            r = requests.get(f"{B}/dca", params={"an_exercicio": ano, "no_anexo": "DCA-Anexo I-C", "id_ente": cod}, headers=UA, timeout=120)
            if r.status_code == 200:
                return [x for x in r.json().get("items", []) if "menda" in str(x.get("conta", "")) or "specia" in str(x.get("conta", ""))]
        except Exception: time.sleep(3 * (k + 1))
    return []
with ThreadPoolExecutor(12) as ex: lin = [x for l in ex.map(um, [(c, a) for c in mun.cod_ibge for a in [2023, 2024, 2025]]) for x in l]
d = pd.DataFrame(lin); d.to_csv("site_dados/siconfi/dca_receitas_emendas.csv.gz", sep=";", index=False)
out = ["# SICONFI — receitas de emendas declaradas pelas prefeituras\n", f"Municípios: {len(mun):,} × 3 anos · linhas: {len(d):,}"]
if len(d):
    out.append(d.groupby("conta").valor.agg(["count", "sum"]).sort_values("sum", ascending=False).head(25).to_markdown(floatfmt=",.2f"))
    out.append(d.groupby("exercicio").valor.sum().to_markdown(floatfmt=",.2f"))
open("relatorios/siconfi_emendas.md", "w").write("\n".join(out) + "\n")
