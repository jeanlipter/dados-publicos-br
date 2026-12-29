# Sonda (só estrutura): "Consulta de despesas" do TCM-BA — formulário, parâmetros, se a resposta traz CNPJ do credor.
import re, requests, urllib3
from urllib.parse import urljoin
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
u = "https://www.tcm.ba.gov.br/consulta-de-despesas"
r = requests.get(u, headers=H, timeout=60, verify=False); t = r.text
print("st", r.status_code, "len", len(t))
print("forms:", [(a, m) for a, m in re.findall(r'<form[^>]*action="([^"]*)"[^>]*method="([^"]*)"', t, re.I)][:5])
print("forms2:", re.findall(r"<form[^>]*>", t, re.I)[:5])
print("campos:", [(n, ty) for ty, n in re.findall(r'<(input|select)[^>]*name="([^"]+)"', t)][:40])
print("selects:", {n: len(re.findall(r"<option", b)) for n, b in re.findall(r'<select[^>]*name="([^"]+)"[^>]*>(.*?)</select>', t, re.S)})
print("iframes:", re.findall(r'<iframe[^>]*src="([^"]+)"', t)[:5])
print("links:", sorted(set(urljoin(r.url, h) for h in re.findall(r'(?:href|src|action)="([^"#]+)"', t) if re.search(r"despes|credor|api|json|csv|download|dados", h, re.I)))[:30])
print("scripts:", [s for s in re.findall(r'<script[^>]*src="([^"]+)"', t)][:15])
print("ajax:", sorted(set(re.findall(r'(?:url|action)\s*[:=]\s*["\']([^"\']+)["\']', t)))[:20])
