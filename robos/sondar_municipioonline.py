# Sonda (só estrutura): portais "municipioonline.com.br" (muitos na BA/AL/SE) — página de despesas/pagamentos mostra CNPJ? há exportação?
import re, requests, urllib3
from urllib.parse import urljoin
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
for m in ("satirodias", "antas", "lajedinho", "maruim", "moitabonita", "matrizdecamaragibe"):
    for base in ("https://www.municipioonline.com.br/ba/prefeitura/%s" % m, "https://www.municipioonline.com.br/al/prefeitura/%s" % m,
                 "https://www.municipioonline.com.br/se/prefeitura/%s" % m):
        for p in ("", "/cidadao/despesa", "/cidadao/despesa/pagamento", "/cidadao/despesa/empenho"):
            u = base + p
            try:
                r = requests.get(u, headers=H, timeout=30, verify=False); t = r.text
                if r.status_code == 404 or len(t) < 2000: continue
                lk = sorted(set(urljoin(r.url, h) for h in re.findall(r'(?:href|action|src)="([^"#]+)"', t) if re.search(r"despes|pagam|empenh|credor|fornec|export|xls|csv|json|ajax|api", h, re.I)))[:20]
                print("%s st=%d len=%d cnpjs=%d forms=%d links=%s" % (u, r.status_code, len(t), len(re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", t)), t.lower().count("<form"), lk))
            except Exception as e:
                print(u, "erro", type(e).__name__)
