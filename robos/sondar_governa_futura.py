# Sonda (só estrutura): portais Governa (Iracema-RR), Futura (Tartarugalzinho-AP, Alta Floresta-MT), Agili (Iturama-MG), Prodata (Porto Nacional-TO).
import requests, re, urllib3
urllib3.disable_warnings()
s = requests.Session(); s.headers.update({"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"})
out = []
for nome, u in [("Governa Iracema", "https://portal.iracema.rr.gov.br/"), ("Futura Tartarugalzinho", "https://www.tartarugalzinho.ap.gov.br/"),
                ("Futura Alta Floresta", "https://www.altafloresta.mt.gov.br/"), ("Agili Iturama", "https://www.iturama.mg.gov.br/"), ("Prodata Porto Nacional", "https://portonacional.to.gov.br/")]:
    try:
        r = s.get(u, timeout=40, verify=False); t = r.text
        lk = sorted(set(h.split("?")[0] for h in re.findall(r'href="([^"]+)"', t) if re.search(r"transpar|despes|credor|fornecedor|pagament|empenh|dados.?abertos|api|csv|json|governa|futura|agili|prodata", h, re.I)))[:25]
        out.append("## %s → %s %s\n%s" % (nome, r.url.split("?")[0], r.status_code, "\n".join(x[:150] for x in lk)))
    except Exception as e:
        out.append("## %s erro %s" % (nome, type(e).__name__))
open("relatorios/sondar_governa_futura.md", "w").write("\n".join(out)); print("\n".join(out))
