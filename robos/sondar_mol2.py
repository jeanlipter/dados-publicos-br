# Sonda 2 (só estrutura): página de despesa do Município Online — cabeçalhos da tabela, campos do formulário, chamadas Ajax do Despesa.js.
import re, requests, urllib3
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia publica)"}
u = "https://www.municipioonline.com.br/ba/prefeitura/satirodias/cidadao/despesa"
t = requests.get(u, headers=H, timeout=60, verify=False).text
print("th:", [re.sub(r"<[^>]+>|\s+", " ", x).strip() for x in re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)][:40])
print("inputs:", [(n, ty) for ty, n in re.findall(r'<(input|select)[^>]*name="([^"]+)"', t)][:40])
print("selects:", {n: len(re.findall(r"<option", b)) for n, b in re.findall(r'<select[^>]*name="([^"]+)"[^>]*>(.*?)</select>', t, re.S)})
print("tr:", t.count("<tr"), "digitos14:", len(re.findall(r"(?<!\d)\d{14}(?!\d)", t)), "cnpj_mascara:", len(re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", t)), "cnpj8:", len(re.findall(r"\d{2}\.\d{3}\.\d{3}", t)))
js = requests.get("https://www.municipioonline.com.br/jsScript/servicos/Despesa.js?v=40", headers=H, timeout=60, verify=False).text
print("ajax urls:", sorted(set(re.findall(r'["\']([^"\']*(?:/[A-Za-z]+){1,4}(?:\.aspx|\.ashx|/[A-Z][A-Za-z]+))["\']', js)))[:30])
print("funcs:", sorted(set(re.findall(r"function\s+(\w+)", js)))[:40])
