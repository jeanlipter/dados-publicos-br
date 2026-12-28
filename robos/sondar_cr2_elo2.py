# Sonda 2 (só estrutura): documentação pública da API Elotech (swagger) e página de dados abertos do Cr2.
import re, requests, urllib3, json
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
out = []
b = "https://guaratuba.oxy.elotech.com.br/portaltransparencia-api"
for p in ("/swagger-resources", "/v3/api-docs", "/v2/api-docs?group=api", "/api-docs", "/swagger-resources/configuration/ui"):
    try:
        x = requests.get(b + p, headers=H, timeout=40, verify=False); t = x.text
        out.append("%s st=%d len=%d ini=%s" % (p, x.status_code, len(t), t[:200].replace("\n", " ")))
        if x.ok and t.strip().startswith("{") and "paths" in t:
            ps = [k for k in json.loads(t)["paths"] if re.search(r"despes|credor|fornec|pagament|empenh", k, re.I)]
            out.append("PATHS: " + " | ".join(ps[:60]))
    except Exception as e:
        out.append("%s erro %s" % (p, type(e).__name__))
for u in ("https://www.portalcr2.com.br/dados-abertos", "https://www.portalcr2.com.br/pagamentos"):
    t = requests.get(u, headers=H, timeout=40, verify=False).text
    out.append(u + " scripts=" + str(sorted(set(re.findall(r'src="([^"]+)"', t)))[:10]))
    out.append(u + " palavras=" + str(sorted(set(re.findall(r"(?i)\b(csv|json|xml|xlsx|exportar|download|entidade|munic[ií]pio)\b", t)))))
    out.append(u + " ajax=" + str(sorted(set(re.findall(r'["\'](/[a-z0-9_\-/]*(?:ajax|json|api|data|dados)[a-z0-9_\-/]*)["\']', t, re.I)))[:15]))
open("relatorios/sondar_cr2_elo2.md", "w").write("\n".join(out)); print("\n".join(out))
