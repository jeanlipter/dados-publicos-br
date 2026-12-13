"""Procura downloads em massa de despesas municipais nos Tribunais de Contas (PB, PE, CE, RS, PR)."""
import re, requests
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36"}
out = ["# Tribunais de Contas — dados das prefeituras\n"]
for nome, u in [("TCE-PB", "https://dados-abertos.tce.pb.gov.br/"), ("TCE-PE", "https://www.tcepe.tc.br/internet/index.php/dados-abertos"),
                ("TCE-PE 2", "https://sistemas.tce.pe.gov.br/DadosAbertos/"), ("TCM-CE", "https://api.tcm.ce.gov.br/"),
                ("TCE-RS", "https://dados.tce.rs.gov.br/"), ("TCE-PR", "https://www1.tce.pr.gov.br/conteudo/dados-abertos/")]:
    try:
        r = requests.get(u, headers=UA, timeout=60)
        links = sorted(set(re.findall(r'href="([^"]+)"', r.text)))
        bons = [l for l in links if re.search(r"despes|empenh|pagament|\.zip|\.csv|download|dataset|municip|sagres", l, re.I)]
        out.append(f"\n## {nome} — {u} → {r.status_code}, {len(r.text):,}")
        out += [f"- {l}" for l in bons[:40]]
    except Exception as e:
        out.append(f"\n## {nome}: {type(e).__name__}: {str(e)[:150]}")
open("relatorios/tces_sonda.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:8000])
