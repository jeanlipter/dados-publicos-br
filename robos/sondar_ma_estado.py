# Sonda: páginas públicas do Portal da Transparência do Maranhão sobre emendas federais e despesas por fornecedor (só estrutura).
import requests, re, urllib3
urllib3.disable_warnings()
H = {"User-Agent": "Mozilla/5.0 (pesquisa transparencia)"}
out = []
for u in ["https://www.transparencia.ma.gov.br/app/v2/emendasfederais", "https://www.transparencia.ma.gov.br/app/despesas/por-fornecedor", "https://www.transparencia.ma.gov.br/app/despesas/busca-avancada"]:
    try:
        r = requests.get(u, headers=H, timeout=60, verify=False)
        t = r.text
        out.append(f"## {u} {r.status_code} {len(t)} bytes")
        out.append("forms: " + str(re.findall(r'<form[^>]*action="([^"]*)"[^>]*>', t)[:5]))
        out.append("campos: " + str(sorted(set(re.findall(r'name="([^"]+)"', t)))[:40]))
        out.append("links/ajax: " + str(sorted(set(x for x in re.findall(r'["\'](/app/[^"\']+|https?://[^"\']*api[^"\']*)["\']', t)))[:40]))
        out.append("exporta: " + str(sorted(set(re.findall(r'(csv|xls|xlsx|json|exportar|download)', t, re.I)))[:10]))
        th = re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)
        out.append("colunas: " + " | ".join(re.sub(r"<[^>]+>|\s+", " ", x).strip() for x in th[:20]))
    except Exception as e:
        out.append(f"## {u} erro {e}")
open("relatorios/sondar_ma_estado.md", "w").write("\n".join(out)); print("\n".join(out))
