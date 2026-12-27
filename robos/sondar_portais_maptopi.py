# Sonda: nos portais de transparência de prefeituras de MA, PI e TO, por fornecedor de sistema, procura
# endereços de despesa/pagamento por credor e de API/JSON/CSV abertos. Só registra endereços e nomes de campos, nunca valores.
import requests, re, pandas as pd, json, urllib3
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
P = pd.read_csv("site_dados/portais_prefeituras_13uf.csv.gz", sep=";", dtype=str)
P = P[P.uf.isin(["MA", "PI", "TO", "AP", "RR"]) & P.fornecedor.notna()]
out = []
for forn in ["Futura", "Agili", "ABASE", "Governa", "Nucleo", "Cr2", "Aspec", "Megasoft"]:
    amostra = P[P.fornecedor.str.contains(forn)].head(3)
    out.append(f"\n## {forn} ({P.fornecedor.str.contains(forn).sum()} prefeituras)")
    for _, r in amostra.iterrows():
        u = r.url_final if isinstance(r.url_final, str) and r.url_final.startswith("http") else r.url
        try:
            x = requests.get(u, headers=H, timeout=40, verify=False)
            links = set(re.findall(r'(?:href|src|action)=["\']([^"\']+)', x.text))
            ach = sorted(l for l in links if re.search(r"despes|pagament|credor|fornecedor|api|json|csv|dados.?abertos|empenh", l, re.I))[:25]
            out.append(f"- {r.uf} {r.entidade[:40]} · {x.url[:90]} · {x.status_code}\n  " + "\n  ".join(a[:140] for a in ach))
        except Exception as e:
            out.append(f"- {r.uf} {r.entidade[:40]} · erro {type(e).__name__}")
open("relatorios/sondar_portais_maptopi.md", "w").write("\n".join(out)); print("\n".join(out))
