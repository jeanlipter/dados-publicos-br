# Sonda PB a partir do Brasil: dados abertos do TCE-PB (Sagres) — lista arquivos de empenho/pagamento municipais
import requests, re
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"
out = ["# Sonda PB (TCE-PB)\n"]
for u in ["https://dados.tce.pb.gov.br/", "https://dados.tce.pb.gov.br/TCE-PB-SAGRES-Municipal/", "https://tce.pb.gov.br/servicos/dados-abertos-do-sagres-tce-pb",
          "https://sagres.tce.pb.gov.br/", "https://dados.tce.pb.gov.br/TCE-PB-SAGRES-Municipal/empenhos/"]:
    try:
        r = S.get(u, timeout=90)
        links = sorted(set(re.findall(r'href="([^"#]{2,250})"', r.text)))
        out.append(f"## {u} → {r.status_code} {len(r.text):,} final={r.url}\n" + "\n".join("- " + l for l in links if re.search(r"empenh|pagament|despes|zip|csv|munic|sagres|dados", l, re.I))[:4000])
    except Exception as e:
        out.append(f"## {u} → ERRO {str(e)[:200]}")
open("relatorios/sondar_pb.md", "w").write("\n".join(out))
