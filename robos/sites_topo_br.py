# Repete, da maquina em Sao Paulo, as cidades cujo site nao respondeu nos computadores do GitHub (mesmas regras de robots).
import sys, glob, re, time
sys.path.insert(0, "robos")
import pandas as pd
from sites_topo_comum import cidade
g = pd.read_csv("site_dados/pix_sem_empresa_por_cidade.csv.gz", sep=";")
v = dict(zip(zip(g.uf, g.mun), g.valor_sem_empresa))
z = {(l[:2], l[3:].split(":")[0]) for f in glob.glob("relatorios/sites_topo_[0-9]*.md") for l in open(f) if ": paginas 0 " in l}
linhas, rel, T0 = set(), [], time.time()
for uf, mun in sorted(z, key=lambda k: -v.get(k, 0)):
    if time.time() - T0 > 100 * 60: break
    cs, n, p = cidade(uf, mun, minutos=5)
    linhas.update((uf, mun, c, "") for c in cs if len(c) == 14)
    rel.append(f"{uf} {mun}: paginas {n} · pdfs {p} · cnpjs {len(cs)}"); print(rel[-1], flush=True)
    pd.DataFrame(sorted(linhas), columns=["uf", "mun", "cnpj", "ano"]).to_csv("site_dados/pncp_vencedores_sites2_br.csv.gz", sep=";", index=False, compression="gzip")
    open("relatorios/sites_br.md", "w").write("\n".join(rel) + f"\npares={len(linhas)}\n")
