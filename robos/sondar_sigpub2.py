# Sonda 2 (só estrutura): resultado da busca pública do SIGPub (AMA/AL): links dos atos e se o texto traz CNPJ.
import re, requests, urllib3
from urllib.parse import urljoin
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
b = "https://www.diariomunicipal.com.br/ama/pesquisar"
t = requests.get(b, headers=H, timeout=40, verify=False).text
ents = re.findall(r'<option value="(\d+)"[^>]*>([^<]+)</option>', re.search(r'name="busca_avancada\[entidade\]".*?</select>', t, re.S)[0])
print("entidades exemplo:", ents[:5], len(ents))
e = next((v for v, n in ents if "JUNDI" in n.upper()), next(v for v, n in ents if "Prefeitura" in n))
print("entidade usada", e)
p = {"busca_avancada[texto]": "extrato de contrato CNPJ", "busca_avancada[titulo]": "", "busca_avancada[entidade]": e, "busca_avancada[dataInicio]": "01/01/2023",
     "busca_avancada[dataFim]": "31/12/2026", "busca_avancada[pagina]": 1}
r = requests.get(b, params=p, headers=H, timeout=60, verify=False); x = r.text
print("st", r.status_code, "len", len(x), "cnpjs na lista", len(re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", x)))
lk = sorted(set(urljoin(r.url, h) for h in re.findall(r'href="([^"#]+)"', x) if re.search(r"materia|/ato|visualizar|publicacao|pdf|codigo", h, re.I)))
print("links atos:", lk[:10], len(lk))
print("paginacao:", re.findall(r"pagina[^\"'&]{0,5}=?(\d+)", x)[:10], "total:", re.findall(r"(\d+)\s+(?:resultado|registro|publica)", x, re.I)[:3])
for a in lk[:3]:
    y = requests.get(a, headers=H, timeout=60, verify=False)
    print(" ato", a[:150], "st", y.status_code, "tipo", y.headers.get("content-type"), "len", len(y.text), "cnpjs", len(re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", y.text)))
