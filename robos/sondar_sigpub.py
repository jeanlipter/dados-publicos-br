# Sonda (só estrutura): diariomunicipal.com.br (SIGPub) — página de atos e de pesquisa: parâmetros, se os atos têm texto com CNPJ, captcha.
import re, requests, urllib3
from urllib.parse import urljoin
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
for u in ("https://www.diariomunicipal.com.br/ama/atos", "https://www.diariomunicipal.com.br/ama/pesquisar", "https://www.diariomunicipal.com.br/bahia/pesquisar"):
    try:
        r = requests.get(u, headers=H, timeout=40, verify=False); t = r.text
        print("==", u, "st", r.status_code, "len", len(t), "captcha", bool(re.search(r"captcha", t, re.I)))
        print("   forms:", re.findall(r"<form[^>]*>", t)[:4])
        print("   campos:", [(n) for _, n in re.findall(r'<(input|select)[^>]*name="([^"]+)"', t)][:30])
        print("   selects:", {n: len(re.findall(r"<option", b)) for n, b in re.findall(r'<select[^>]*name="([^"]+)"[^>]*>(.*?)</select>', t, re.S)})
        print("   opcoes categoria:", [o for o in re.findall(r"<option[^>]*>([^<]{3,60})</option>", t) if re.search(r"contrat|extrato|homolog|licita", o, re.I)][:15])
        ats = sorted(set(urljoin(r.url, h) for h in re.findall(r'href="([^"#]+)"', t) if re.search(r"/ato/|materia|publicacao", h, re.I)))[:8]
        print("   atos:", ats)
        for a in ats[:2]:
            x = requests.get(a, headers=H, timeout=40, verify=False).text
            print("     ato", a, "len", len(x), "cnpjs", len(re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", x)), "titulo", re.sub(r"\s+", " ", (re.search(r"<title>(.*?)</title>", x, re.S) or [None, ""])[1])[:100])
    except Exception as e:
        print("==", u, "erro", type(e).__name__)
