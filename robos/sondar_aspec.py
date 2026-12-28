# Sonda: portal Aspec "administracaotransparente" (Campo Maior-PI e outros) — páginas de despesa/credor e exportações públicas (só estrutura).
import requests, re, urllib3
urllib3.disable_warnings()
s = requests.Session(); s.headers.update({"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"})
out = []
for u in ["https://administracaotransparente.com.br/portaltransparencia/", "https://www.altoalegre.rr.gov.br/transparencia", "https://trombas.go.gov.br/"]:
    try:
        r = s.get(u, timeout=60, verify=False); t = r.text
        lk = sorted(set(h.split("?")[0] for h in re.findall(r'href="([^"]+)"', t) if re.search(r"despes|credor|fornecedor|pagament|empenh|aspec|administracaotransparente|dados.?abertos|api|csv|json", h, re.I)))[:30]
        out.append("## %s → %s %s %d bytes\n%s" % (u, r.url.split("?")[0], r.status_code, len(t), "\n".join(x[:150] for x in lk)))
    except Exception as e:
        out.append("## %s erro %s" % (u, e))
open("relatorios/sondar_aspec.md", "w").write("\n".join(out)); print("\n".join(out))
