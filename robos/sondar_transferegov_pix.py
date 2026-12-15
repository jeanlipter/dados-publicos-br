import requests, json
UA = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
B = "https://api.transferegov.gestao.gov.br/transferenciasespeciais"
out = ["# Transferegov — Transferências Especiais (emenda PIX): API pública\n"]
r = requests.get(B + "/", headers=UA, timeout=90)
out.append(f"raiz → {r.status_code}\n```\n{r.text[:3000]}\n```")
try:
    spec = r.json(); paths = list((spec.get("paths") or {}).keys()); out.append("Tabelas: " + ", ".join(paths))
except Exception: paths = []
for t in [p.strip("/") for p in paths if p.strip("/")][:40]:
    try:
        x = requests.get(f"{B}/{t}", params={"limit": 2}, headers=UA, timeout=90)
        out.append(f"\n## {t} → {x.status_code}\n```\n{x.text[:1500]}\n```")
    except Exception as e: out.append(f"\n## {t} ERRO {e}")
open("relatorios/transferegov_pix_sonda.md", "w").write("\n".join(out))
