# Sonda (só estrutura): consultas públicas do TCE-AL e TCE-RR — formulário, captcha, se mostram despesas com CNPJ.
import re, requests, urllib3
from urllib.parse import urljoin
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
for u in ("https://consulta.tceal.tc.br/", "http://portal.sicap.tce.al.gov.br/", "https://consultatce.tceal.tc.br/contas/governo",
          "https://sagreslicitacoes.tcerr.tc.br/sagreslicitacoes", "https://www.tcepi.tc.br/fiscalizado/sistemas/sagres/"):
    try:
        r = requests.get(u, headers=H, timeout=45, verify=False); t = r.text
        print("==", u, "->", r.url, "st", r.status_code, "len", len(t), "captcha", bool(re.search(r"recaptcha|hcaptcha|captcha", t, re.I)))
        print("  campos:", [(n) for _, n in re.findall(r'<(input|select)[^>]*name="([^"]+)"', t)][:25])
        print("  links:", sorted(set(urljoin(r.url, h) for h in re.findall(r'href="([^"#]+)"', t) if re.search(r"despes|credor|pagament|empenh|dados|api|download|csv|json", h, re.I)))[:20])
    except Exception as e:
        print("==", u, "erro", type(e).__name__)
